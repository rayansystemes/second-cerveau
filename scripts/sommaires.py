#!/usr/bin/env python3
"""Met à jour la liste des notes de chaque dossier du second cerveau, dans son CLAUDE.md, entre deux balises.

Usage, depuis le cerveau : python3 .claude/scripts/sommaires.py
       ou d'ailleurs       : python3 sommaires.py "<dossier du cerveau>"
Options : --silence n'affiche rien (pour les réglages automatiques) ; --sauver fait ensuite une sauvegarde dans
l'historique local, s'il existe (dossier .git à la racine du cerveau).
Le texte écrit à la main hors des balises n'est jamais touché ; un fichier qui ne change pas n'est pas réécrit.
"""
import os
import re
import subprocess
import sys

DOSSIERS = ["01-BOITE", "02-PROJETS", "03-DOMAINES", "04-RESSOURCES"]
DEBUT = "<!-- sommaire:debut (mis à jour tout seul : ne rien écrire entre ces deux balises) -->"
FIN = "<!-- sommaire:fin -->"
MOTIF = re.compile(r"<!-- sommaire:debut.*?<!-- sommaire:fin -->", re.S)
MAX_NOTES = 150
CODE = (".git", "package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod", "Gemfile",
        "composer.json", "pubspec.yaml")
IGNORES = {"node_modules", "__pycache__", "venv", ".venv"}


def racine_du_cerveau(args):
    for a in args:
        if not a.startswith("--"):
            return os.path.abspath(os.path.expanduser(a))
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def est_code(dossier):
    return any(os.path.exists(os.path.join(dossier, c)) for c in CODE)


def court(texte, n=90):
    texte = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", texte)
    texte = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", texte)
    texte = re.sub(r"[*_`]", "", texte).strip(" ->|")
    if len(texte) <= n:
        return texte
    return texte[:n].rsplit(" ", 1)[0] + "…"


def tete(chemin):
    """Le titre (# …) et la première phrase d'une note."""
    try:
        with open(chemin, encoding="utf-8", errors="ignore") as f:
            lignes = f.read(20000).splitlines()
    except OSError:
        return None, None
    titre = phrase = None
    debut = 0
    if lignes and lignes[0].strip() == "---":
        for j in range(1, len(lignes)):
            if lignes[j].strip() == "---":
                for l in lignes[1:j]:
                    if l.lower().startswith(("description:", "titre:", "title:")):
                        cle, val = l.split(":", 1)
                        val = val.strip().strip("\"'")
                        if cle.lower() == "description":
                            phrase = val
                        elif not titre:
                            titre = val
                debut = j + 1
                break
    commentaire = False
    for l in lignes[debut:]:
        s = l.strip()
        if not s:
            continue
        if commentaire:
            commentaire = "-->" not in s
            continue
        if s.startswith("<!--"):
            commentaire = "-->" not in s
            continue
        if s.startswith("# ") and not titre:
            titre = s[2:].strip()
            continue
        if s.startswith(("#", "|", "@", "```", "---")):
            continue
        if not phrase:
            phrase = s
        if titre and phrase:
            break
    return titre, (court(phrase) if phrase else None)


def lien(rel):
    rel = rel.replace(os.sep, "/")
    return f"<{rel}>" if re.search(r"[ ()]", rel) else rel


def collecter(base):
    notes, autres, codes = {}, {}, []
    for dp, dn, fn in os.walk(base):
        dn[:] = sorted(d for d in dn if not d.startswith(".") and d not in IGNORES)
        rel_dp = os.path.relpath(dp, base)
        if rel_dp != "." and est_code(dp):
            codes.append(rel_dp)
            dn[:] = []
            continue
        sous = "" if rel_dp == "." else rel_dp.split(os.sep)[0]
        for f in sorted(fn):
            if f.startswith("."):
                continue
            rel = os.path.normpath(os.path.join(rel_dp, f))
            if rel == "CLAUDE.md":
                continue
            if f.lower().endswith(".md"):
                notes.setdefault(sous, []).append(rel)
            else:
                autres.setdefault(sous, []).append(rel)
    return notes, autres, codes


def bloc_boite(base):
    notes_md, autres, codes = collecter(base)
    fichiers = [r for v in autres.values() for r in v] + codes
    fichiers += [r for v in notes_md.values() for r in v if r != "notes.md"]
    rapides = 0
    chemin_notes = os.path.join(base, "notes.md")
    if os.path.exists(chemin_notes):
        texte = re.sub(r"<!--.*?-->", "", open(chemin_notes, encoding="utf-8", errors="ignore").read(), flags=re.S)
        rapides = sum(1 for l in texte.splitlines() if l.strip() and not l.strip().startswith("#"))
    lignes = [DEBUT, f"## À ranger : {len(fichiers)} fichier(s), {rapides} note(s) rapide(s) dans `notes.md`", ""]
    lignes += [f"- [{os.path.basename(r)}]({lien(r)})" for r in sorted(fichiers)[:MAX_NOTES]]
    if not fichiers and not rapides:
        lignes.append("Rien à ranger.")
    lignes += ["", FIN]
    return "\n".join(lignes)


def bloc(base):
    notes, autres, codes = collecter(base)
    n_notes = sum(len(v) for v in notes.values())
    n_autres = sum(len(v) for v in autres.values())
    lignes = [DEBUT, f"## Dans ce dossier : {n_notes} note(s), {n_autres} autre(s) fichier(s)", ""]
    montrees = 0
    for sous in sorted(set(notes) | set(autres), key=lambda s: (s != "", s.lower())):
        if sous:
            lignes += ["", f"**{sous}/**", ""]
        for rel in notes.get(sous, []):
            if montrees >= MAX_NOTES:
                break
            titre, phrase = tete(os.path.join(base, rel))
            texte = f"- [{titre or os.path.basename(rel)[:-3]}]({lien(rel)})"
            if phrase and phrase != titre:
                texte += f" — {phrase}"
            lignes.append(texte)
            montrees += 1
        types = {}
        for rel in autres.get(sous, []):
            ext = os.path.splitext(rel)[1].lower().lstrip(".") or "sans extension"
            types[ext] = types.get(ext, 0) + 1
        if types:
            detail = ", ".join(f"{n} {e}" for e, n in sorted(types.items(), key=lambda x: -x[1]))
            lignes.append(f"- et {sum(types.values())} autre(s) fichier(s) : {detail}")
    if montrees < n_notes:
        lignes += ["", f"… et {n_notes - montrees} autres notes : cherche-les par mot-clé."]
    if codes:
        lignes += ["", "**Projets de code (on n'y range rien)** : " + ", ".join(f"`{c}/`" for c in codes)]
    if not n_notes and not n_autres and not codes:
        lignes.append("Vide pour l'instant.")
    lignes += ["", FIN]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lignes))


def ecrire(racine, dossier):
    base = os.path.join(racine, dossier)
    if not os.path.isdir(base):
        return None
    chemin = os.path.join(base, "CLAUDE.md")
    nouveau = bloc_boite(base) if dossier == "01-BOITE" else bloc(base)
    if os.path.exists(chemin):
        ancien = open(chemin, encoding="utf-8").read()
        texte = MOTIF.sub(lambda m: nouveau, ancien) if MOTIF.search(ancien) else ancien.rstrip("\n") + "\n\n" + nouveau + "\n"
    else:
        ancien, texte = None, f"# {dossier}\n\n{nouveau}\n"
    if texte != ancien:
        with open(chemin, "w", encoding="utf-8") as s:
            s.write(texte)
    return nouveau.count("\n- ")


def main():
    args = sys.argv[1:]
    racine = racine_du_cerveau(args)
    if not os.path.isdir(os.path.join(racine, "00-NOYAU")):
        if "--silence" not in args:
            print(f"Pas de second cerveau dans {racine} (il manque 00-NOYAU/). Donne le dossier du cerveau.")
        sys.exit(0 if "--silence" in args else 1)
    for d in DOSSIERS:
        n = ecrire(racine, d)
        if "--silence" not in args and n is not None:
            print(f"{d}/CLAUDE.md : sommaire à jour ({n} ligne(s))")
    if "--sauver" in args and os.path.isdir(os.path.join(racine, ".git")):
        ident = ["-c", "user.name=second-cerveau", "-c", "user.email=second-cerveau@local"]
        try:
            subprocess.run(["git", "add", "-A"], cwd=racine, capture_output=True, timeout=60)
            r = subprocess.run(["git", *ident, "commit", "-q", "-m", "Sauvegarde automatique"], cwd=racine,
                               capture_output=True, text=True, timeout=60)
            if "--silence" not in args:
                print("Sauvegarde faite." if r.returncode == 0 else "Rien de neuf à sauvegarder.")
        except Exception:
            pass


if __name__ == "__main__":
    main()
