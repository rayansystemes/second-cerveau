#!/usr/bin/env python3
"""Contrôle de santé du second cerveau. Ne modifie rien : affiche un rapport court.

Usage, depuis le cerveau : python3 .claude/scripts/verifier.py   (--arbre : seulement l'arbre des dossiers)
       ou d'ailleurs       : python3 verifier.py "<dossier du cerveau>"

« À corriger » : du mécanique, à réparer tout de suite (lien cassé, fichier à la racine…).
« À regarder » : à juger avec la personne (priorités anciennes, projets endormis, doublons…).
« À régler par toi » : un secret écrit dans un fichier ; Claude n'y touche pas, la personne s'en occupe.
Un secret trouvé est signalé par son fichier et sa ligne, jamais par sa valeur.
"""
import datetime
import hashlib
import os
import re
import sys
import time
from urllib.parse import unquote

NOYAU = "00-NOYAU"
DOSSIERS = ["00-NOYAU", "01-BOITE", "02-PROJETS", "03-DOMAINES", "04-RESSOURCES", "05-ARCHIVES"]
PERMIS_RACINE = {"CLAUDE.md", "README.md", ".gitignore", "CLAUDE.local.md"}
CODE = (".git", "package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod", "Gemfile",
        "composer.json", "pubspec.yaml")
IGNORES = {"node_modules", "__pycache__", "venv", ".venv"}
SECRETS = [
    ("une clé d'API", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,}")),
    ("un jeton GitHub", re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}")),
    ("une clé AWS", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("un jeton Slack", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    ("un jeton Meta", re.compile(r"\bEAA[A-Za-z0-9]{60,}")),
    ("une clé Stripe", re.compile(r"\b[rs]k_(?:live|test)_[A-Za-z0-9]{16,}")),
    ("une clé privée", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("un mot de passe ou une clé", re.compile(
        r"(?i)\b(mot de passe|password|passwd|mdp|api[ _-]?key|cl[ée] d'api|token|secret)\b\s*[:=]\s*[\"']?[^\s\"'`]{6,}")),
]
LIEN_MD = re.compile(r"!?\[[^\]]*\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
LIEN_WIKI = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
CHEMIN_CODE = re.compile(r"`((?:0[0-5]-[A-Z]+)/[^`\s]*\.md)`")

a_corriger, a_regarder, a_regler = [], [], []


def racine_du_cerveau(args):
    for a in args:
        if not a.startswith("--"):
            return os.path.abspath(os.path.expanduser(a))
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def est_code(dossier):
    return any(os.path.exists(os.path.join(dossier, c)) for c in CODE)


def fichiers(racine, avec_archives=False, seulement_md=False):
    for dp, dn, fn in os.walk(racine):
        rel_dp = os.path.relpath(dp, racine)
        dn[:] = sorted(d for d in dn if not d.startswith(".") and d not in IGNORES
                       and (avec_archives or not (rel_dp == "." and d == "05-ARCHIVES")))
        if rel_dp != "." and est_code(dp):
            dn[:] = []
            continue
        for f in sorted(fn):
            if f.startswith(".") or (seulement_md and not f.lower().endswith(".md")):
                continue
            yield os.path.join(dp, f)


def rel(racine, p):
    return os.path.relpath(p, racine).replace(os.sep, "/")


def lire(p):
    try:
        return open(p, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


def sans_code(texte):
    """Retire les blocs de code (``` … ```) : leurs exemples ne sont pas de vrais liens."""
    return re.sub(r"```.*?```", "", texte, flags=re.S)


def taille_chargee(racine):
    chemin = os.path.join(racine, "CLAUDE.md")
    if not os.path.exists(chemin):
        a_corriger.append("il manque le CLAUDE.md à la racine : Claude ne lit rien au démarrage.")
        return
    total, detail = 0, []
    for p in [chemin] + [os.path.normpath(os.path.join(racine, l.strip()[1:]))
                         for l in lire(chemin).splitlines() if re.match(r"^@[^\s]+\.md\s*$", l.strip())]:
        if not os.path.exists(p):
            a_corriger.append(f"`CLAUDE.md` charge `{rel(racine, p)}`, qui n'existe pas.")
            continue
        n = len(lire(p).splitlines())
        total += n
        detail.append(f"{rel(racine, p)} {n}")
        if n > 200:
            a_corriger.append(f"`{rel(racine, p)}` fait {n} lignes (200 au plus) : déplacer le détail dans un fichier lu à la demande.")
    limites = {"00-NOYAU/identite.md": 40, "00-NOYAU/maintenant.md": 30}
    for f, lim in limites.items():
        p = os.path.join(racine, f)
        if os.path.exists(p):
            n = len(lire(p).splitlines())
            if n > lim + 10:
                a_regarder.append(f"`{f}` fait {n} lignes (environ {lim} visées) : le resserrer.")
    if total > 250:
        a_corriger.append(f"Claude lit {total} lignes à chaque session (250 au plus) : {', '.join(detail)}.")
    return total


def racine_propre(racine):
    for e in sorted(os.listdir(racine)):
        if e.startswith(".") or e in PERMIS_RACINE or e in DOSSIERS:
            continue
        if e not in secrets_vus:
            a_corriger.append(f"« {e} » est à la racine : le ranger (ou le mettre dans 01-BOITE/).")
    for d in DOSSIERS:
        if not os.path.isdir(os.path.join(racine, d)):
            a_corriger.append(f"il manque le dossier `{d}/`.")


def liens(racine):
    noms = {}
    for p in fichiers(racine, avec_archives=True):
        b = os.path.basename(p)
        noms.setdefault(b.lower(), p)
        noms.setdefault(os.path.splitext(b)[0].lower(), p)
    casses = []
    for p in fichiers(racine, seulement_md=True):
        texte = sans_code(lire(p))
        texte_sans_ligne_code = re.sub(r"`[^`\n]*`", "", texte)
        for m in LIEN_MD.finditer(texte_sans_ligne_code):
            cible = m.group(1).strip("<>")
            if re.match(r"^[a-z][a-z0-9+.\-]*:", cible, re.I) or cible.startswith(("#", "/")):
                continue
            cible = unquote(cible.split("#")[0].split("?")[0])
            if not cible:
                continue
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), cible))):
                casses.append(f"`{rel(racine, p)}` → `{cible}`")
        for m in LIEN_WIKI.finditer(texte_sans_ligne_code):
            nom = m.group(1).strip()
            base = os.path.basename(nom).lower()
            if base not in noms and base + ".md" not in noms and not os.path.exists(os.path.join(racine, nom + ".md")):
                casses.append(f"`{rel(racine, p)}` → [[{nom}]]")
        for m in CHEMIN_CODE.finditer(texte):
            cible = m.group(1)
            if "<" in cible or "*" in cible:
                continue
            if not os.path.exists(os.path.join(racine, cible)):
                casses.append(f"`{rel(racine, p)}` cite `{cible}`")
    for c in casses[:25]:
        a_corriger.append("lien cassé : " + c)
    if len(casses) > 25:
        a_corriger.append(f"… et {len(casses) - 25} autres liens cassés.")


def titres_et_noms(racine):
    sans_titre, noms = [], []
    for p in fichiers(racine, seulement_md=True):
        r = rel(racine, p)
        texte = re.sub(r"^---\n.*?\n---\n", "", lire(p), flags=re.S)
        premieres = [l for l in texte.splitlines() if l.strip()][:3]
        if not any(l.startswith("# ") for l in premieres) and not re.search(r"(?m)^(titre|title):", lire(p)[:500]):
            sans_titre.append(r)
        b = os.path.basename(p)
        if b != "CLAUDE.md" and re.search(r"[A-Z ÀÂÄÇÉÈÊËÎÏÔÖÙÛÜàâäçéèêëîïôöùûü]", b) and r.startswith(("02-", "03-", "04-")):
            noms.append(r)
    if sans_titre:
        a_regarder.append(f"{len(sans_titre)} note(s) sans titre `# …` en première ligne (ex. `{sans_titre[0]}`) : "
                          "Claude peut leur en ajouter un, sans toucher au reste.")
    if noms:
        a_regarder.append(f"{len(noms)} note(s) avec des majuscules, des espaces ou des accents dans le nom (ex. `{noms[0]}`) : "
                          "les renommer seulement si rien ne pointe vers elles par leur nom.")


secrets_vus = set()


def secrets(racine):
    for p in fichiers(racine, avec_archives=True):
        if os.path.getsize(p) > 2_000_000 or not p.lower().endswith((".md", ".txt", ".json", ".csv", ".yml", ".yaml")):
            continue
        for i, ligne in enumerate(lire(p).splitlines(), 1):
            for nom, motif in SECRETS:
                if motif.search(ligne) and "À compléter" not in ligne and "jamais" not in ligne.lower():
                    a_regler.append(f"on dirait qu'il y a {nom} dans `{rel(racine, p)}`, ligne {i} : le mettre dans ton "
                                    "gestionnaire de mots de passe, puis supprimer cette ligne ou ce fichier toi-même ; "
                                    "`00-NOYAU/outils.md` dira seulement où il est rangé.")
                    secrets_vus.add(os.path.basename(p))
                    break


def boite(racine):
    base = os.path.join(racine, "01-BOITE")
    if not os.path.isdir(base):
        return
    elements = [p for p in fichiers(base) if os.path.basename(p) not in ("CLAUDE.md", "notes.md")]
    texte = re.sub(r"<!--.*?-->", "", lire(os.path.join(base, "notes.md")), flags=re.S)
    rapides = [l for l in texte.splitlines() if l.strip() and not l.strip().startswith("#")]
    if elements or rapides:
        vieux = max([(time.time() - os.path.getmtime(p)) / 86400 for p in elements] or [0])
        a_regarder.append(f"la boîte attend d'être rangée : {len(elements)} fichier(s), {len(rapides)} note(s) rapide(s)"
                          + (f", la plus ancienne depuis {int(vieux)} jours" if vieux >= 1 else "") + " (« range ma boîte »).")


def priorites(racine):
    p = os.path.join(racine, NOYAU, "maintenant.md")
    m = re.search(r"mis à jour le (\d{1,2})/(\d{1,2})/(\d{4})", lire(p))
    if not m:
        a_regarder.append("`00-NOYAU/maintenant.md` ne dit pas sa date (« mis à jour le JJ/MM/AAAA »).")
        return
    try:
        jour = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return
    age = (datetime.date.today() - jour).days
    if age > 14:
        a_regarder.append(f"tes priorités (`maintenant.md`) datent de {age} jours : sont-elles toujours vraies ?")
    manque = []
    for p in fichiers(racine, seulement_md=True):
        r = rel(racine, p)
        if r.startswith(NOYAU + "/modeles/"):
            continue
        if r.startswith(NOYAU + "/") or os.path.basename(p) == "suivi.md":
            n = lire(p).count("À compléter")
            if n:
                manque.append(f"`{r}` ({n})")
    if manque:
        a_regarder.append("encore « À compléter » : " + ", ".join(manque) + ".")


def projets_endormis(racine):
    base = os.path.join(racine, "02-PROJETS")
    if not os.path.isdir(base):
        return
    for d in sorted(os.listdir(base)):
        p = os.path.join(base, d)
        if d.startswith(".") or not os.path.isdir(p):
            continue
        dates = [os.path.getmtime(f) for f in fichiers(p)]
        if dates:
            jours = int((time.time() - max(dates)) / 86400)
            if jours > 30:
                a_regarder.append(f"le projet `{d}` n'a pas bougé depuis {jours} jours : fini, en pause, ou aux archives ?")
        if not os.path.exists(os.path.join(p, "suivi.md")):
            a_regarder.append(f"le projet `{d}` n'a pas de `suivi.md`.")


def doublons(racine):
    par_taille = {}
    for p in fichiers(racine):
        try:
            t = os.path.getsize(p)
        except OSError:
            continue
        if t > 200 and os.path.basename(p) != "CLAUDE.md":
            par_taille.setdefault(t, []).append(p)
    groupes = []
    for liste in par_taille.values():
        if len(liste) < 2:
            continue
        par_hash = {}
        for p in liste:
            h = hashlib.md5()
            with open(p, "rb") as f:
                for morceau in iter(lambda: f.read(1 << 20), b""):
                    h.update(morceau)
            par_hash.setdefault(h.hexdigest(), []).append(p)
        groupes += [g for g in par_hash.values() if len(g) > 1]
    for g in groupes[:10]:
        a_regarder.append("doublon : " + " = ".join(f"`{rel(racine, p)}`" for p in g) + " (en garder un, l'autre aux archives).")


def skills(racine):
    base = os.path.join(racine, ".claude", "skills")
    if not os.path.isdir(base):
        return
    for d in sorted(os.listdir(base)):
        p = os.path.join(base, d, "SKILL.md")
        if not os.path.exists(p):
            continue
        texte = lire(p)
        n = len(texte.splitlines())
        m = re.search(r"(?m)^description:\s*(.+)$", texte)
        if not m:
            a_corriger.append(f"le skill `{d}` n'a pas de description : Claude ne saura pas quand s'en servir.")
        elif len(m.group(1)) > 1024:
            a_corriger.append(f"la description du skill `{d}` dépasse 1 024 caractères.")
        if not re.search(r"(?m)^name:\s*" + re.escape(d) + r"\s*$", texte):
            a_regarder.append(f"le skill `{d}` : son `name:` devrait être « {d} », comme son dossier.")
        if n > 500:
            a_corriger.append(f"le skill `{d}` fait {n} lignes (500 au plus) : mettre le détail dans des fichiers à côté.")


def arbre(racine):
    """L'arbre des dossiers sur 2 niveaux (pour le message de livraison)."""
    print(os.path.basename(racine) + "/")
    hauts = sorted(d for d in os.listdir(racine) if not d.startswith(".") and os.path.isdir(os.path.join(racine, d)))
    for i, d in enumerate(hauts):
        bas = sorted(e for e in os.listdir(os.path.join(racine, d))
                     if not e.startswith(".") and os.path.isdir(os.path.join(racine, d, e)))
        detail = []
        for e in bas:
            sous = sorted(x for x in os.listdir(os.path.join(racine, d, e))
                          if not x.startswith(".") and os.path.isdir(os.path.join(racine, d, e, x)))
            detail.append(e + (" : " + ", ".join(sous) if sous and len(sous) <= 6 else (f" : {len(sous)} dossiers" if sous else "")))
        print(("└── " if i == len(hauts) - 1 else "├── ") + d + "/" + (f"  ({' ; '.join(detail)})" if detail else ""))


def main():
    racine = racine_du_cerveau(sys.argv[1:])
    if not os.path.isdir(os.path.join(racine, NOYAU)):
        print(f"Pas de second cerveau dans {racine} (il manque 00-NOYAU/).")
        sys.exit(1)
    if "--arbre" in sys.argv:
        arbre(racine)
        return
    total = taille_chargee(racine)
    secrets(racine)
    racine_propre(racine)
    liens(racine)
    titres_et_noms(racine)
    boite(racine)
    priorites(racine)
    projets_endormis(racine)
    doublons(racine)
    skills(racine)
    n_notes = sum(1 for _ in fichiers(racine, seulement_md=True))
    print(f"# Contrôle du second cerveau ({datetime.date.today().strftime('%d/%m/%Y')})")
    print(f"{n_notes} notes ; Claude lit {total or 0} lignes à chaque session.\n")
    print(f"## À corriger ({len(a_corriger)})")
    print("\n".join("- " + x for x in a_corriger) or "Rien.")
    print(f"\n## À regarder ({len(a_regarder)})")
    print("\n".join("- " + x for x in a_regarder) or "Rien.")
    if a_regler:
        print(f"\n## À régler par toi ({len(a_regler)}) : Claude n'y touche pas")
        print("\n".join("- " + x for x in a_regler))


if __name__ == "__main__":
    main()
