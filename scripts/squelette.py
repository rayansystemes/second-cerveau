#!/usr/bin/env python3
"""Crée le squelette d'un second cerveau dans un dossier, sans jamais rien écraser.

Usage : python3 squelette.py "<dossier>" [--prenom "Prénom"]

- copie les dossiers et les fichiers modèles de templates/ (un fichier qui existe déjà reste tel quel) ;
- installe les outils du cerveau dans <dossier>/.claude/scripts/ (sommaires, vérification, déplacements) ;
- écrit les réglages <dossier>/.claude/settings.json, fusionnés avec ceux qui existent : Claude ne lit jamais les
  fichiers de secrets ; à la fin de chaque réponse, les sommaires se mettent à jour, et l'historique se sauvegarde si
  ce script a pu le créer ;
- si git est installé et que le dossier n'est dans aucun dépôt git : crée l'historique local et une première
  sauvegarde (en mode réorganisation, c'est la photo du dossier avant rangement).
"""
import datetime
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
MODELES = os.path.join(os.path.dirname(ICI), "templates")
OUTILS = ["sommaires.py", "verifier.py", "deplacer.py", "nouveau.py"]
REFUS = ["Read(./.env)", "Read(./**/.env)", "Read(./**/.env.*)", "Read(./**/.secrets/**)",
         "Read(./**/*.pem)", "Read(./**/*.key)"]
IGNORE_GIT = """# Secrets : jamais dans l'historique
.env
.env.*
.secrets/
*.pem
*.key
*mot de passe*
*mots de passe*
*password*
*mdp*
*identifiants*
*credentials*
# Fichiers lourds : ils restent dans le dossier, hors de l'historique
*.mp4
*.mov
*.avi
*.mkv
*.wav
*.mp3
*.m4a
*.zip
*.dmg
*.iso
*.psd
.DS_Store
"""
GIT_ID = ["-c", "user.name=second-cerveau", "-c", "user.email=second-cerveau@local"]
NOMS_SECRETS = ["*mot de passe*", "*mots de passe*", "*password*", "*mdp*", "*identifiants*", "*credentials*"]
SECRETS = re.compile(
    r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,}|\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}|\bAKIA[0-9A-Z]{16}\b"
    r"|\bxox[abprs]-[A-Za-z0-9\-]{10,}|\bEAA[A-Za-z0-9]{60,}|\b[rs]k_(?:live|test)_[A-Za-z0-9]{16,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|(?i:\b(?:mot de passe|password|passwd|mdp|api[ _-]?key|token|secret)\b\s*[:=]\s*[\"']?[^\s\"'`]{6,})")
CODE = (".git", "package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod")


def git(cible, *args):
    return subprocess.run(["git", *args], cwd=cible, capture_output=True, text=True)


def copier_modeles(cible, prenom):
    aujourdhui = datetime.date.today().strftime("%d/%m/%Y")
    crees, gardes = [], []
    for dp, dn, fn in os.walk(MODELES):
        dn.sort()
        rel_dp = os.path.relpath(dp, MODELES)
        dossier = cible if rel_dp == "." else os.path.join(cible, rel_dp)
        os.makedirs(dossier, exist_ok=True)
        for f in sorted(fn):
            if f == ".DS_Store":
                continue
            dest = os.path.join(dossier, f)
            rel = os.path.normpath(os.path.join(rel_dp, f))
            if os.path.exists(dest):
                gardes.append(rel)
                continue
            texte = open(os.path.join(dp, f), encoding="utf-8").read()
            if not rel.startswith(os.path.join("00-NOYAU", "modeles")):
                texte = texte.replace("{{DATE}}", aujourdhui).replace("{{PRENOM}}", prenom or "À compléter")
            with open(dest, "w", encoding="utf-8") as s:
                s.write(texte)
            crees.append(rel)
    return crees, gardes


def installer_outils(cible):
    dest = os.path.join(cible, ".claude", "scripts")
    os.makedirs(dest, exist_ok=True)
    for f in OUTILS:
        shutil.copy2(os.path.join(ICI, f), os.path.join(dest, f))


def commande_python():
    for nom in ("python3", "python"):
        chemin = shutil.which(nom)
        if chemin:
            try:
                r = subprocess.run([chemin, "-c", "import sys; print(sys.version_info[0])"],
                                   capture_output=True, text=True, timeout=20)
                if r.stdout.strip() == "3":
                    return nom
            except Exception:
                pass
    return None


def reglages(cible, py, avec_git):
    chemin = os.path.join(cible, ".claude", "settings.json")
    donnees = {}
    if os.path.exists(chemin):
        try:
            donnees = json.load(open(chemin, encoding="utf-8"))
        except ValueError:
            print("ATTENTION : .claude/settings.json existe mais n'est pas lisible ; il n'est pas modifié.")
            return False
    refus = donnees.setdefault("permissions", {}).setdefault("deny", [])
    for r in REFUS:
        if r not in refus:
            refus.append(r)
    if py:   # les sommaires, puis la sauvegarde si l'historique existe
        commande = (f'cd "$CLAUDE_PROJECT_DIR" && {py} .claude/scripts/sommaires.py --silence'
                    + (" --sauver" if avec_git else "") + " >/dev/null 2>&1 ; true")
    elif avec_git:
        commande = ('cd "$CLAUDE_PROJECT_DIR" && git add -A >/dev/null 2>&1 && git ' + " ".join(GIT_ID)
                    + ' commit -q -m "Sauvegarde automatique" >/dev/null 2>&1 ; true')
    else:
        commande = None
    if commande:
        stop = donnees.setdefault("hooks", {}).setdefault("Stop", [])
        if "sommaires.py" not in json.dumps(stop) and "Sauvegarde automatique" not in json.dumps(stop):
            stop.append({"hooks": [{"type": "command", "command": commande}]})
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as s:
        json.dump(donnees, s, ensure_ascii=False, indent=2)
        s.write("\n")
    return True


def ignore_git(cible):
    chemin = os.path.join(cible, ".gitignore")
    deja = open(chemin, encoding="utf-8").read() if os.path.exists(chemin) else ""
    manque = [l for l in IGNORE_GIT.splitlines() if l and not l.startswith("#") and l not in deja.splitlines()]
    if not deja:
        open(chemin, "w", encoding="utf-8").write(IGNORE_GIT)
    elif manque:
        with open(chemin, "a", encoding="utf-8") as s:
            s.write("\n# Ajouté par le second cerveau\n" + "\n".join(manque) + "\n")


def fichiers_a_secret(cible):
    """Les fichiers qui semblent contenir un mot de passe ou une clé (par leur nom ou leur contenu)."""
    trouves = []
    for dp, dn, fn in os.walk(cible):
        dn[:] = [d for d in dn if not d.startswith(".") and d != "node_modules"
                 and not any(os.path.exists(os.path.join(dp, d, c)) for c in CODE)]
        for f in fn:
            if f.startswith("."):
                continue
            p = os.path.join(dp, f)
            par_nom = any(fnmatch.fnmatch(f.lower(), m) for m in NOMS_SECRETS)
            par_contenu = False
            if not par_nom and f.lower().endswith((".txt", ".md", ".json", ".csv", ".yml", ".yaml", ".ini", ".cfg")):
                try:
                    if os.path.getsize(p) < 2_000_000:
                        par_contenu = bool(SECRETS.search(open(p, encoding="utf-8", errors="ignore").read()))
                except OSError:
                    pass
            if par_nom or par_contenu:
                trouves.append(os.path.relpath(p, cible).replace(os.sep, "/"))
    return sorted(trouves)


def exclure(cible, chemins):
    if not chemins:
        return
    with open(os.path.join(cible, ".gitignore"), "a", encoding="utf-8") as s:
        s.write("\n# Fichiers qui semblent contenir un secret : jamais dans l'historique\n")
        s.write("\n".join("/" + re.sub(r"([\[\]*?!#])", r"\\\1", c) for c in chemins) + "\n")


def historique(cible, secrets=()):
    """Crée l'historique local si possible. Renvoie (actif, message)."""
    if not shutil.which("git"):
        return False, "git n'est pas installé : pas d'historique automatique."
    if git(cible, "rev-parse", "--is-inside-work-tree").returncode == 0:
        racine = git(cible, "rev-parse", "--show-toplevel").stdout.strip()
        if os.path.realpath(racine) == os.path.realpath(cible) and os.path.exists(os.path.join(cible, ".git")):
            return False, "le dossier a déjà son historique git : je n'y ajoute pas de sauvegarde automatique."
        return False, "le dossier est dans un autre dépôt git : pas de sauvegarde automatique."
    if git(cible, "init", "-q").returncode != 0:
        return False, "git n'a pas pu créer l'historique."
    ignore_git(cible)
    exclure(cible, secrets)
    git(cible, "add", "-A")
    r = git(cible, *GIT_ID, "commit", "-q", "-m", "Premier état du dossier (avant le second cerveau)")
    if r.returncode != 0 and "nothing to commit" not in (r.stdout + r.stderr):
        return True, "historique créé (la première sauvegarde n'a pas pu se faire : " + r.stderr.strip()[:120] + ")"
    return True, "historique local créé : chaque changement est sauvegardé, rien n'est jamais perdu."


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__)
        sys.exit(1)
    cible = os.path.abspath(os.path.expanduser(args[0]))
    prenom = args[args.index("--prenom") + 1] if "--prenom" in args and args.index("--prenom") + 1 < len(args) else None
    os.makedirs(cible, exist_ok=True)

    secrets = fichiers_a_secret(cible)
    actif, message_git = historique(cible, secrets)  # d'abord : la photo du dossier tel qu'il est
    crees, gardes = copier_modeles(cible, prenom)
    installer_outils(cible)
    py = commande_python()
    reglages(cible, py, actif)
    if actif:
        ignore_git(cible)
        git(cible, "add", "-A")
        git(cible, *GIT_ID, "commit", "-q", "-m", "Création du second cerveau")

    print(f"Second cerveau : {cible}")
    print(f"- {len(crees)} fichiers modèles créés" + (f", {len(gardes)} déjà là et gardés tels quels : "
                                                     + ", ".join(gardes[:8]) if gardes else ""))
    print("- outils installés : .claude/scripts/ (" + ", ".join(OUTILS) + ")")
    print("- réglages : .claude/settings.json (fichiers de secrets interdits en lecture"
          + (f" ; sommaires mis à jour après chaque réponse avec « {py} »" if py else " ; Python introuvable : "
             "pas de sommaires automatiques") + ")")
    print("- " + message_git)
    if secrets:
        print(f"- ATTENTION : {len(secrets)} fichier(s) semblent contenir un mot de passe ou une clé (exclus de "
              "l'historique, à ne pas déplacer ni ouvrir) : " + ", ".join(secrets))


if __name__ == "__main__":
    main()
