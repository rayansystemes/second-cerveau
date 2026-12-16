#!/usr/bin/env python3
"""Inventaire d'un dossier avant de le réorganiser en second cerveau. Ne modifie rien.

Usage : python3 inventaire.py "<dossier>" [--json fichier.json]

Affiche : le total, les types de fichiers, l'arbre sur 2 niveaux avec ce qu'il contient, les projets de code (à garder
entiers), les gros fichiers, les doublons, ce qui dort depuis plus d'un an, et le titre de chaque note (.md, .txt).
Les éléments cachés (.git, .obsidian…) sont comptés mais jamais ouverts.
"""
import datetime
import hashlib
import json
import os
import sys
import time

CODE = (".git", "package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod", "Gemfile",
        "composer.json", "pubspec.yaml")
IGNORES = {"node_modules", "__pycache__", "venv", ".venv"}
GROS = 100 * 1024 * 1024
UN_AN = 365 * 86400
MAX_NOTES = 300


def taille(n):
    for unite in ("o", "Ko", "Mo", "Go"):
        if n < 1024 or unite == "Go":
            return f"{n:.0f} {unite}" if unite == "o" else f"{n:.1f} {unite}"
        n /= 1024


def est_code(dossier):
    return any(os.path.exists(os.path.join(dossier, c)) for c in CODE)


def premiere_ligne(p):
    try:
        with open(p, encoding="utf-8", errors="ignore") as f:
            for l in f.read(8000).splitlines():
                s = l.strip().lstrip("#").strip()
                if s and s != "---" and not s.startswith("<!--"):
                    return s[:80]
    except OSError:
        pass
    return ""


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__)
        sys.exit(1)
    racine = os.path.abspath(os.path.expanduser(args[0]))
    maintenant = time.time()
    tous, caches, codes = [], [], []
    for dp, dn, fn in os.walk(racine):
        rel_dp = os.path.relpath(dp, racine)
        caches += [os.path.normpath(os.path.join(rel_dp, d)) for d in dn if d.startswith(".")]
        dn[:] = sorted(d for d in dn if not d.startswith(".") and d not in IGNORES)
        if rel_dp != "." and est_code(dp):
            codes.append(rel_dp)
            dn[:] = []
            continue
        for f in fn:
            if f.startswith("."):
                if rel_dp == ".":
                    caches.append(f)
                continue
            p = os.path.join(dp, f)
            try:
                st = os.stat(p)
            except OSError:
                continue
            tous.append({"chemin": os.path.normpath(os.path.join(rel_dp, f)), "taille": st.st_size, "modifie": st.st_mtime})

    total = sum(x["taille"] for x in tous)
    print(f"# Inventaire de {racine}")
    print(f"{len(tous)} fichiers, {taille(total)} (hors éléments cachés et projets de code).\n")
    if len(tous) > 2000:
        print("ATTENTION : plus de 2 000 fichiers. Proposer un nouveau dossier pour le cerveau, ou ne ranger qu'une partie.\n")

    types = {}
    for x in tous:
        e = os.path.splitext(x["chemin"])[1].lower() or "(sans extension)"
        types.setdefault(e, [0, 0])
        types[e][0] += 1
        types[e][1] += x["taille"]
    print("## Types de fichiers")
    print(", ".join(f"{e} {n} ({taille(t)})" for e, (n, t) in sorted(types.items(), key=lambda kv: -kv[1][0])[:15]) + "\n")

    print("## L'arbre (2 niveaux)")
    arbre = {}
    for x in tous:
        parties = x["chemin"].split(os.sep)
        cle = os.sep.join(parties[:2]) if len(parties) > 2 else (parties[0] if len(parties) == 2 else ".")
        d = arbre.setdefault(cle, {"n": 0, "t": 0, "vieux": 0, "noms": []})
        d["n"] += 1
        d["t"] += x["taille"]
        d["vieux"] += maintenant - x["modifie"] > UN_AN
        if len(d["noms"]) < 6:
            d["noms"].append(parties[-1])
    for cle in sorted(arbre, key=lambda c: (c != ".", c.lower())):
        d = arbre[cle]
        nom = "(racine)" if cle == "." else cle + "/"
        vieux = f", {d['vieux']} pas touchés depuis plus d'un an" if d["vieux"] else ""
        print(f"- {nom} : {d['n']} fichier(s), {taille(d['t'])}{vieux} — ex. : {', '.join(d['noms'])}")
    print()

    if codes:
        print("## Projets de code (à déplacer entiers ou à laisser en place, jamais à ouvrir)")
        print("\n".join(f"- {c}/" for c in codes) + "\n")
    if caches:
        print("## Éléments cachés (jamais touchés)")
        print(", ".join(sorted(set(caches))[:20]) + "\n")

    gros = sorted([x for x in tous if x["taille"] >= GROS], key=lambda x: -x["taille"])
    if gros:
        print("## Gros fichiers (100 Mo et plus)")
        print("\n".join(f"- {x['chemin']} ({taille(x['taille'])})" for x in gros[:20]) + "\n")

    par_taille = {}
    for x in tous:
        if x["taille"] > 0:
            par_taille.setdefault(x["taille"], []).append(x)
    doublons = []
    for liste in par_taille.values():
        if len(liste) < 2:
            continue
        par_hash = {}
        for x in liste:
            h = hashlib.md5()
            with open(os.path.join(racine, x["chemin"]), "rb") as f:
                for morceau in iter(lambda: f.read(1 << 20), b""):
                    h.update(morceau)
            par_hash.setdefault(h.hexdigest(), []).append(x["chemin"])
        doublons += [g for g in par_hash.values() if len(g) > 1]
    if doublons:
        print("## Doublons (même contenu)")
        print("\n".join("- " + " = ".join(g) for g in doublons[:30]) + "\n")

    notes = [x for x in tous if x["chemin"].lower().endswith((".md", ".txt"))]
    if notes:
        print(f"## Les notes ({len(notes)}) : leur première ligne")
        for x in sorted(notes, key=lambda x: x["chemin"].lower())[:MAX_NOTES]:
            date = datetime.date.fromtimestamp(x["modifie"]).strftime("%m/%Y")
            print(f"- {x['chemin']} ({date}) : {premiere_ligne(os.path.join(racine, x['chemin']))}")
        if len(notes) > MAX_NOTES:
            print(f"… et {len(notes) - MAX_NOTES} autres.")

    if "--json" in args and args.index("--json") + 1 < len(args):
        sortie = args[args.index("--json") + 1]
        json.dump({"racine": racine, "fichiers": tous, "codes": codes, "caches": sorted(set(caches)),
                   "doublons": doublons}, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n(détail complet : {sortie})")


if __name__ == "__main__":
    main()
