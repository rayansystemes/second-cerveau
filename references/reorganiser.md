# Réorganiser un dossier déjà plein (mode B)

## 1. Lire l'inventaire
`python3 scripts/inventaire.py "<dossier>"` (ajouter `--json inventaire.json` pour le détail complet, à écrire hors du
dossier, par exemple dans un dossier temporaire). Repérer :
- les **projets** (un groupe de fichiers autour d'une chose qui a une fin : un lancement, un site, une formation) ;
- les **domaines** (des clients, du contenu, des factures : ce qui continue) ;
- les **ressources** (formations, livres, PDF de cours, notes de lecture, modèles) ;
- ce qui **dort** (pas touché depuis plus d'un an, anciennes versions, « copie de », « v1 ») → archives ;
- les **doublons** : en garder un à sa place, l'autre aux archives (jamais supprimé) ;
- les **projets de code** : déplacés entiers dans le projet ou le domaine qui les concerne, ou laissés en place ;
- les **gros fichiers** (vidéos, sons) : ils vont avec leur projet comme les autres ; l'historique les ignore ;
- les **fichiers à secret** (mots de passe, clés : `squelette.py` les signale) : hors du plan, jamais ouverts ;
- une **liste de tâches** (todo) : ses lignes vont dans `maintenant.md` et les suivis, le fichier dans `05-ARCHIVES/boite/`.
Où va quoi, quand on hésite : les factures d'un client dans son dossier, `03-DOMAINES/finances/` pour le reste (budget,
comptabilité) ; une activité de contenu (un compte Instagram, une chaîne) dans `03-DOMAINES/contenu/<nom>/`, avec un
`suivi.md` si elle a des actions en cours ; une idée d'offre dans `04-RESSOURCES/idees.md`.
En cas de doute sur un fichier, ouvrir ses premières lignes. Ne jamais ouvrir un élément caché.

## 2. Le plan montré à la personne (un seul message, ses mots, pas de chemins techniques inutiles)
```
Voici comment je range ton dossier :
• Projets → « formation-v2 » (le dossier « Formation v2 », 14 fichiers), « lancement-site » (« site », 6 fichiers)
• Clients → « dupont » (3 devis et 2 factures), « martin » (le contrat et les notes d'appel)
• Contenu → tes scripts de vidéos (« Scripts reels », 23 fichiers)
• Ressources → tes formations (« Cours marketing », 9 PDF) et tes notes de lecture (4)
• Archives → « Ancien site » et « logo v1.png » : pas ouverts depuis plus d'un an ; « devis dupont copie.pdf » : un doublon
• Je ne touche pas à : « mon-app » (un projet de code), « codes wifi.txt » (il contient un mot de passe : je te dis
  quoi en faire à la fin)
Et pour finir ton noyau : [seulement les questions du mode A dont les fichiers ne donnent pas la réponse]
Je range tout ça ? Rien n'est supprimé, et je peux tout annuler.
```

## 3. Le plan en fichier (après son oui)
Écrire le plan hors des dossiers rangés (par exemple `05-ARCHIVES/rangements/plan.json`, en créant le dossier), avec
les chemins relatifs au dossier :
```json
{"racine": "/Users/toi/Documents/mon-dossier",
 "deplacements": [
  {"de": "Formation v2", "vers": "02-PROJETS/formation-v2"},
  {"de": "site", "vers": "02-PROJETS/lancement-site"},
  {"de": "Devis Dupont.pdf", "vers": "03-DOMAINES/clients/dupont/"},
  {"de": "Facture Dupont mars.pdf", "vers": "03-DOMAINES/clients/dupont/"},
  {"de": "Scripts reels", "vers": "03-DOMAINES/contenu/scripts"},
  {"de": "Cours marketing", "vers": "04-RESSOURCES/marketing/cours"},
  {"de": "Ancien site", "vers": "05-ARCHIVES/"},
  {"de": "devis dupont copie.pdf", "vers": "05-ARCHIVES/doublons/"}
 ]}
```
- `vers` qui finit par `/` : l'élément garde son nom dans ce dossier ; sinon, c'est son nouveau chemin (un dossier peut
  ainsi être renommé en minuscules avec des tirets : `"Formation v2"` → `"02-PROJETS/formation-v2"`).
- Chaque élément une seule fois ; jamais un dossier et quelque chose qui est dedans : déplacer le dossier entier, puis,
  dans un 2e petit plan, ce qui doit en sortir (un doublon vers les archives) ; ou ses éléments un par un.
- Les fichiers gardent leur nom (des liens peuvent en dépendre) ; seuls les dossiers qui deviennent un projet, un client
  ou un domaine prennent un nom en minuscules avec des tirets. Une note sans titre peut recevoir une ligne `# …` en tête,
  sans rien changer d'autre ; jamais une copie.
- Puis : `python3 .claude/scripts/deplacer.py <plan> --essai`, relire, et relancer sans `--essai`.

## 4. Après le rangement
- Un `suivi.md` dans chaque projet et chaque client (modèle `00-NOYAU/modeles/suivi.md`), rempli avec ce que disent ses
  fichiers (en citant le fichier) et « À compléter » pour le reste.
- Le noyau rempli (mode A, étape 3) ; `maintenant.md` liste les projets actifs (ceux qui ont bougé ces 3 derniers mois).
- `python3 .claude/scripts/sommaires.py`, puis `python3 .claude/scripts/verifier.py` : corriger les liens cassés qui
  restent (souvent des liens qui l'étaient déjà avant).
- Le message de fin : ce qui est allé où (5 lignes au plus), avant et après en nombre de fichiers, « dis-moi « annule le
  rangement » pour revenir en arrière ».

## 5. Annuler
`python3 .claude/scripts/deplacer.py --annuler 05-ARCHIVES/rangements/rangement-<date>.json` : remet chaque élément à sa
place (dans l'ordre inverse) et rend aux notes leurs liens d'avant. Les fichiers créés ensuite (noyau, suivis) restent.
Si l'historique git existe, on peut aussi revenir à la photo « Premier état du dossier ».
