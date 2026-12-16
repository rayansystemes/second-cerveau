#!/usr/bin/env python3
"""Déplace des fichiers et des dossiers selon un plan, sans rien supprimer ni écraser, répare les liens entre notes et
garde un journal pour tout annuler.

Usage : python3 .claude/scripts/deplacer.py plan.json [--essai]
        python3 .claude/scripts/deplacer.py --annuler 05-ARCHIVES/rangements/rangement-….json

Le plan (chemins relatifs au dossier du cerveau) :
  {"racine": "/chemin/du/cerveau",            (facultatif : sinon, le cerveau où ce script est installé)
   "deplacements": [
     {"de": "Formation v2", "vers": "02-PROJETS/formation-v2/"},          vers qui finit par / : dans ce dossier
     {"de": "Devis Dupont.pdf", "vers": "03-DOMAINES/clients/dupont/"},
     {"de": "idée podcast.md", "vers": "04-RESSOURCES/idees/idee-podcast.md"}   sinon : le nouveau chemin complet
   ]}
Chaque « de » doit exister et n'apparaître qu'une fois ; jamais un dossier et quelque chose qui est dedans.
Si l'arrivée est déjà prise : « nom (2) ». --essai : montre tout ce qui se passerait, sans rien toucher.
"""
import datetime
import json
import os
import re
import shutil
import sys
from urllib.parse import unquote

PROTEGES = {".claude", "CLAUDE.md", "00-NOYAU", "01-BOITE", "02-PROJETS", "03-DOMAINES", "04-RESSOURCES", "05-ARCHIVES"}
CODE = (".git", "package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod", "Gemfile",
        "composer.json", "pubspec.yaml")
LIEN = re.compile(r"(!?\[[^\]]*\]\()(<[^>]+>|[^)\s]+)((?:\s+\"[^\"]*\")?\))")


def racine_par_defaut():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def dedans(p, dossier):
    return p == dossier or p.startswith(dossier + os.sep)


def instantane(racine):
    """Tous les chemins (fichiers et dossiers) du cerveau, hors éléments cachés ; et les notes à surveiller."""
    chemins, notes = set(), []
    for dp, dn, fn in os.walk(racine):
        dans_code = dp != racine and any(os.path.exists(os.path.join(dp, c)) for c in CODE)
        dn[:] = [d for d in dn if not d.startswith(".") and d != "node_modules"]
        for d in dn:
            chemins.add(os.path.join(dp, d))
        for f in fn:
            if f.startswith("."):
                continue
            p = os.path.join(dp, f)
            chemins.add(p)
            if f.lower().endswith(".md") and not dans_code and not code_au_dessus(racine, dp):
                notes.append(p)
    return chemins, notes


_cache_code = {}


def code_au_dessus(racine, dp):
    while dedans(dp, racine) and dp != racine:
        if dp not in _cache_code:
            _cache_code[dp] = any(os.path.exists(os.path.join(dp, c)) for c in CODE)
        if _cache_code[dp]:
            return True
        dp = os.path.dirname(dp)
    return False


def libre(cible, occupes, est_dossier):
    if cible not in occupes:
        return cible
    base, ext = os.path.splitext(cible)
    if est_dossier or not ext:
        base, ext = cible, ""
    n = 2
    while f"{base} ({n}){ext}" in occupes:
        n += 1
    return f"{base} ({n}){ext}"


def preparer(racine, plan):
    """Vérifie le plan et calcule chaque arrivée, sans rien toucher. Renvoie (étapes, erreurs)."""
    erreurs, etapes, sources = [], [], []
    occupes, _ = instantane(racine)
    for i, d in enumerate(plan.get("deplacements", []), 1):
        de, vers = d.get("de", ""), d.get("vers", "")
        src = os.path.normpath(os.path.join(racine, de))
        if not de or not vers:
            erreurs.append(f"ligne {i} : il manque « de » ou « vers »")
            continue
        if not dedans(src, racine) or src == racine:
            erreurs.append(f"« {de} » : hors du cerveau")
            continue
        parties = os.path.relpath(src, racine).split(os.sep)
        if any(p.startswith(".") for p in parties) or (len(parties) == 1 and parties[0] in PROTEGES):
            erreurs.append(f"« {de} » : élément caché ou dossier du cerveau, on n'y touche pas")
            continue
        if not os.path.exists(src):
            erreurs.append(f"« {de} » : introuvable")
            continue
        if code_au_dessus(racine, os.path.dirname(src)):
            erreurs.append(f"« {de} » : il est à l'intérieur d'un projet de code (déplacer le projet entier)")
            continue
        for s in sources:
            if dedans(src, s) or dedans(s, src):
                erreurs.append(f"« {de} » et « {os.path.relpath(s, racine)} » : l'un est dans l'autre")
        sources.append(src)
        if vers.endswith(("/", os.sep)) or os.path.isdir(os.path.join(racine, vers)):
            dst = os.path.join(racine, vers, os.path.basename(src))
        else:
            dst = os.path.join(racine, vers)
        dst = os.path.normpath(dst)
        if not dedans(dst, racine) or any(p.startswith(".") for p in os.path.relpath(dst, racine).split(os.sep)):
            erreurs.append(f"« {vers} » : arrivée hors du cerveau ou cachée")
            continue
        if dedans(dst, src):
            erreurs.append(f"« {de} » ne peut pas aller dans lui-même")
            continue
        if dst == src:
            continue
        dst = libre(dst, occupes, os.path.isdir(src))
        # le monde virtuel suit le déplacement
        sous = {p for p in occupes if dedans(p, src)}
        occupes -= sous
        occupes |= {dst + p[len(src):] for p in sous}
        parent = os.path.dirname(dst)
        while dedans(parent, racine) and parent != racine:
            occupes.add(parent)
            parent = os.path.dirname(parent)
        etapes.append((src, dst))
    return etapes, erreurs


def suivre(chemins, etapes):
    """Pour chaque chemin d'avant, son chemin après toutes les étapes."""
    final = {p: p for p in chemins}
    for src, dst in etapes:
        for k, v in final.items():
            if dedans(v, src):
                final[k] = dst + v[len(src):]
    return final


def reparer_liens(racine, notes, final, essai):
    modifiees, n_liens = [], 0
    for ancien in notes:
        actuel = ancien if essai else final.get(ancien, ancien)
        apres = final.get(ancien, ancien)
        try:
            texte = open(actuel, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        compte = [0]

        def remplacer(m):
            brut = m.group(2)
            cible = brut[1:-1] if brut.startswith("<") else brut
            if re.match(r"^[a-z][a-z0-9+.\-]*:", cible, re.I) or cible.startswith(("#", "/")):
                return m.group(0)
            chemin, _, ancre = cible.partition("#")
            chemin = unquote(chemin.split("?")[0])
            if not chemin:
                return m.group(0)
            vise = os.path.normpath(os.path.join(os.path.dirname(ancien), chemin))
            if vise not in final:
                return m.group(0)
            nouveau = os.path.relpath(final[vise], os.path.dirname(apres)).replace(os.sep, "/")
            if os.path.normpath(nouveau) == os.path.normpath(chemin):
                return m.group(0)
            compte[0] += 1
            nouveau += ("#" + ancre) if ancre else ""
            if re.search(r"[ ()<>]", nouveau) or brut.startswith("<"):
                nouveau = f"<{nouveau}>"
            return m.group(1) + nouveau + m.group(3)

        neuf = LIEN.sub(remplacer, texte)
        if compte[0]:
            n_liens += compte[0]
            modifiees.append({"chemin": os.path.relpath(apres, racine), "avant": texte})
            if not essai:
                with open(actuel, "w", encoding="utf-8") as s:
                    s.write(neuf)
    return modifiees, n_liens


def compter(racine):
    n = 0
    for dp, dn, fn in os.walk(racine):
        dn[:] = [d for d in dn if not d.startswith(".")]
        n += sum(1 for f in fn if not f.startswith("."))
    return n


def retirer_vides(racine, etapes):
    """Retire les dossiers que le rangement a laissés vides (rien d'autre). Renvoie leur liste, pour l'annulation."""
    retires = []
    for src, _ in etapes:
        d = os.path.dirname(src)
        while dedans(d, racine) and d != racine and os.path.isdir(d):
            reste = [e for e in os.listdir(d) if e != ".DS_Store"]
            if reste:
                break
            if os.path.exists(os.path.join(d, ".DS_Store")):
                os.remove(os.path.join(d, ".DS_Store"))
            os.rmdir(d)
            retires.append(os.path.relpath(d, racine))
            d = os.path.dirname(d)
    return retires


def ranger(plan_chemin, essai):
    plan = json.load(open(plan_chemin, encoding="utf-8"))
    racine = os.path.abspath(os.path.expanduser(plan.get("racine") or racine_par_defaut()))
    etapes, erreurs = preparer(racine, plan)
    if erreurs:
        print("Le plan a des erreurs, rien n'a été déplacé :")
        print("\n".join("- " + e for e in erreurs))
        sys.exit(1)
    chemins, notes = instantane(racine)
    final = suivre(chemins, etapes)
    avant = compter(racine)
    titre = "ESSAI (rien n'est touché)" if essai else "Rangement"
    print(f"# {titre} : {len(etapes)} déplacement(s) dans {racine}")
    for src, dst in etapes:
        print(f"- {os.path.relpath(src, racine)} → {os.path.relpath(dst, racine)}")
    if not essai:
        for src, dst in etapes:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.exists(dst):
                print(f"ARRÊT : « {os.path.relpath(dst, racine)} » est apparu entre-temps ; rien d'autre n'est déplacé.")
                sys.exit(1)
            shutil.move(src, dst)
    modifiees, n_liens = reparer_liens(racine, notes, final, essai)
    print(f"Liens réparés : {n_liens} dans {len(modifiees)} note(s).")
    if essai:
        return
    vides = retirer_vides(racine, etapes)
    if vides:
        print("Dossiers restés vides, retirés : " + ", ".join(vides))
    apres = compter(racine)
    date = datetime.datetime.now()
    dossier = os.path.join(racine, "05-ARCHIVES", "rangements")
    os.makedirs(dossier, exist_ok=True)
    nom = os.path.join(dossier, "rangement-" + date.strftime("%Y-%m-%d-%H%M%S"))
    n = 2
    while os.path.exists(nom + ".json"):
        nom = os.path.join(dossier, "rangement-" + date.strftime("%Y-%m-%d-%H%M%S") + f"-{n}")
        n += 1
    journal = {"racine": racine, "date": date.isoformat(timespec="seconds"),
               "deplacements": [{"de": os.path.relpath(s, racine), "vers": os.path.relpath(d, racine)} for s, d in etapes],
               "notes_modifiees": modifiees, "dossiers_vides_retires": vides}
    json.dump(journal, open(nom + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(nom + ".md", "w", encoding="utf-8") as s:
        s.write(f"# Rangement du {date.strftime('%d/%m/%Y à %H:%M')}\n\n")
        s.write(f"{len(etapes)} déplacements, {n_liens} liens réparés. Fichiers avant : {avant} ; après : {apres} "
                "(sans compter ce journal). Rien n'est supprimé.\n")
        s.write(f"Pour tout annuler : « annule le rangement » (journal : `{os.path.basename(nom)}.json`).\n\n")
        s.write("\n".join(f"- {j['de']} → {j['vers']}" for j in journal["deplacements"]) + "\n")
    print(f"Fichiers avant : {avant} ; après : {apres} (sans compter le journal). Rien n'est supprimé.")
    print(f"Journal : {os.path.relpath(nom, racine)}.json (pour annuler)")


def annuler(journal_chemin):
    journal = json.load(open(journal_chemin, encoding="utf-8"))
    racine = journal["racine"]
    if journal.get("annule"):
        print(f"Ce rangement a déjà été annulé le {journal['annule']}.")
        sys.exit(1)
    for n in journal.get("notes_modifiees", []):
        p = os.path.join(racine, n["chemin"])
        if os.path.exists(p):
            with open(p, "w", encoding="utf-8") as s:
                s.write(n["avant"])
    refuses = []
    for d in reversed(journal["deplacements"]):
        src, dst = os.path.join(racine, d["vers"]), os.path.join(racine, d["de"])
        if not os.path.exists(src):
            refuses.append(f"{d['vers']} n'existe plus")
            continue
        if os.path.exists(dst):
            refuses.append(f"{d['de']} est déjà pris")
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.move(src, dst)
    journal["annule"] = datetime.datetime.now().isoformat(timespec="seconds")
    json.dump(journal, open(journal_chemin, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Rangement annulé : {len(journal['deplacements']) - len(refuses)} élément(s) remis à leur place.")
    if refuses:
        print("Pas remis (à voir à la main) :\n" + "\n".join("- " + r for r in refuses))


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    if args[0] == "--annuler" and len(args) > 1:
        annuler(args[1])
    else:
        ranger(args[0], "--essai" in args)


if __name__ == "__main__":
    main()
