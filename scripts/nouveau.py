#!/usr/bin/env python3
"""Crée un projet ou un client à partir du modèle de suivi (00-NOYAU/modeles/suivi.md), sans rien écraser.

Usage, depuis le cerveau : python3 .claude/scripts/nouveau.py projet "Formation CapCut"
                           python3 .claude/scripts/nouveau.py client "Studio Mira"
Affiche le chemin de la page de suivi, à relier dans 00-NOYAU/maintenant.md.
"""
import datetime
import os
import re
import sys
import unicodedata

PLACES = {"projet": "02-PROJETS", "client": os.path.join("03-DOMAINES", "clients")}


def nom_de_dossier(nom):
    s = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "sans-nom"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2 or args[0] not in PLACES:
        print(__doc__)
        sys.exit(1)
    genre, nom = args[0], " ".join(args[1:]).strip()
    racine = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    modele = os.path.join(racine, "00-NOYAU", "modeles", "suivi.md")
    if not os.path.exists(modele):
        print(f"Modèle introuvable : {modele}")
        sys.exit(1)
    dossier = os.path.join(racine, PLACES[genre], nom_de_dossier(nom))
    suivi = os.path.join(dossier, "suivi.md")
    rel = os.path.relpath(suivi, racine).replace(os.sep, "/")
    if os.path.exists(suivi):
        print(f"{rel} (existait déjà : rien n'est changé)")
        return
    os.makedirs(dossier, exist_ok=True)
    texte = open(modele, encoding="utf-8").read()
    texte = texte.replace("{{NOM}}", nom).replace("JJ/MM/AAAA", datetime.date.today().strftime("%d/%m/%Y"))
    with open(suivi, "w", encoding="utf-8") as s:
        s.write(texte)
    print(f"{rel} (créé)")


if __name__ == "__main__":
    main()
