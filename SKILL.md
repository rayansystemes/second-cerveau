---
name: second-cerveau
description: Crée, range et entretient ton second cerveau dans un dossier de ton ordinateur. Claude y lit à chaque session qui tu es, tes règles, tes priorités et tes projets ; il range chaque chose à sa place et apprend de tes corrections. Range aussi un dossier en désordre sans rien perdre. Pour « crée mon second cerveau », « organise ce dossier », « range ma boîte », « fais le point sur mon cerveau ».
---

# Second cerveau

Un second cerveau est un dossier que Claude lit à chaque session : qui est la personne, comment elle veut travailler, ses
priorités, ses projets, ses décisions. Claude y range ce qui compte et le tient propre. Ce skill fait quatre choses :
créer le cerveau, réorganiser un dossier déjà plein, ranger la boîte d'entrée et faire l'entretien.

**Il faut un accès aux fichiers** : Claude Code (l'onglet Code de l'app Claude, le terminal ou un éditeur). Dans une simple
conversation sans accès aux fichiers, répondre seulement : « Ce skill construit ton cerveau dans un dossier de ton
ordinateur : ouvre Claude Code dans ce dossier, puis redis-moi « crée mon second cerveau ». »

Les chemins `scripts/`, `templates/` et `references/` partent du dossier de ce skill. Avec la personne : le tu, des phrases
courtes, aucun jargon (ni « markdown », ni « hook », ni « JSON ») ; on applique la méthode sans l'expliquer.
Python : `python3` (ou `python` sur Windows). Sans Python, chaque étape dit quoi faire à la main.

## Les règles qui ne bougent jamais
1. **Rien n'est supprimé ni écrasé.** Ce qui ne sert plus va dans `05-ARCHIVES/`. Un fichier qui existe déjà reste tel quel.
2. **Rien n'est inventé** sur la personne : ce qu'elle n'a pas dit s'écrit « À compléter ».
3. **Aucun secret écrit** (mot de passe, clé, token, code) : seulement l'endroit où il est rangé. Si elle en donne un,
   ne pas le recopier, et lui dire en une ligne de le garder dans son gestionnaire de mots de passe. Un fichier qui en
   contient déjà un (signalé par `squelette.py` ou le contrôle) : ni ouvert, ni déplacé, ni recopié ; il reste hors de
   l'historique, et la personne le règle elle-même (on le lui dit à la livraison).
4. **Aucun déplacement sans son oui** au plan (mode B). Rien hors du dossier choisi.
5. **On ne touche pas** aux éléments cachés (`.git`, `.obsidian`…) ni à l'intérieur d'un projet de code (un dossier avec
   `.git`, `package.json`, `requirements.txt`…) : il se déplace en entier, ou il reste.

## Choisir le mode
| La personne dit | Le dossier | Mode |
|---|---|---|
| « Crée mon second cerveau » | vide (ou seulement des éléments cachés) | A. Créer |
| « Crée mon second cerveau », « organise ce dossier » | déjà plein | B. Réorganiser |
| « Range ma boîte », « range ça » | un cerveau existe (`CLAUDE.md` et `00-NOYAU/`) | C. Ranger la boîte |
| « Fais le point », « vérifie mon cerveau » | un cerveau existe | D. Entretien |

**Le dossier** : celui où Claude est ouvert, sauf si elle en nomme un autre. Si c'est son dossier personnel, le Bureau,
la racine de Documents, ou un dossier de plus de 2 000 fichiers : proposer d'abord un nouveau dossier (« Je le crée dans
un nouveau dossier `cerveau`, dans tes Documents ? »). Un cerveau qui existe déjà n'est jamais recréé : on le complète
(mode D).

## A. Créer
1. **Les questions**, en un seul message, telles quelles :
   > Pour construire ton second cerveau, réponds en vrac à ces 6 questions. Même en mots-clés, même à la voix ; « je sais
   > pas » marche aussi.
   > 1. Qui es-tu, et qu'est-ce que tu fais ?
   > 2. Qu'est-ce que tu vends, à qui, et à quel prix ? (si tu vends déjà)
   > 3. Sur quoi tu travailles en ce moment ? (tes projets, et tes clients s'il y en a)
   > 4. Ton objectif n° 1 pour les 3 prochains mois ?
   > 5. Comment tu veux que je travaille avec toi ? (ton, longueur des réponses, ce que je ne dois jamais faire)
   > 6. Quels outils tu utilises ? (Instagram, Notion, Canva, Stripe…)
   >
   > Tu peux aussi me donner des fichiers ou coller des textes : je les range.
2. **Le squelette** : `python3 scripts/squelette.py "<dossier>" --prenom "<prénom>"`. Il crée les 6 dossiers et les
   fichiers modèles sans rien écraser, installe les outils du cerveau dans `.claude/scripts/` et écrit les réglages
   (`.claude/settings.json`) : Claude ne lit jamais les fichiers de secrets ; à la fin de chaque réponse, les sommaires se
   mettent à jour et, si `git` est installé, l'historique se sauvegarde. *Sans Python* : copier le contenu de
   `templates/` à la main sans rien écraser (`cp -Rn`), remplacer `{{DATE}}` et `{{PRENOM}}` ; pas de réglages
   automatiques.
3. **Remplir avec ses mots** (sa phrase vaut mieux qu'une reformulation), en gardant les titres et les commentaires
   `<!-- … -->` des modèles (ils guident Claude) :
   - `00-NOYAU/identite.md` ← réponses 1 et 2 ; `00-NOYAU/outils.md` ← 6 (l'outil, pour quoi, son compte public ou son
     identifiant ; jamais un accès).
   - `00-NOYAU/regles.md` ← 5, ajouté aux règles de départ du modèle (elle peut les changer), daté du jour.
   - Chaque projet et chaque client de la réponse 3 : `python3 .claude/scripts/nouveau.py projet "<nom>"` ou
     `nouveau.py client "<nom>"` (il crée le dossier et sa page de suivi), puis la page remplie avec ce qu'elle a dit.
     Un domaine (contenu, ventes, finances…) se crée seulement s'il sert déjà.
   - `00-NOYAU/maintenant.md` ← 4, puis 3 : une ligne par projet et par client actif, avec un lien vers son suivi
     (relatif au fichier : `../02-PROJETS/<nom>/suivi.md`).
   - Ses fichiers et ses textes : dans `01-BOITE/`, puis le mode C.
   - **Ce qu'elle n'a pas dit reste « À compléter »**, jamais une déduction (l'offre d'un client, un chiffre, une date).
     Un mois sans année : le prochain.
4. **Les sommaires, la sauvegarde et la vérification**, depuis le cerveau : `python3 .claude/scripts/sommaires.py
   --sauver`, puis `python3 .claude/scripts/verifier.py`. Tout ce qui est « À corriger » se corrige avant de livrer ;
   ce qui est « À régler par toi » se dit dans la livraison, en une ligne.
5. **Livrer**, court :
   > Ton second cerveau est prêt dans `<dossier>`. [l'arbre : `python3 .claude/scripts/verifier.py --arbre`]
   > Pour t'en servir, ouvre Claude Code dans ce dossier et dis :
   > – « Où j'en suis ? » : tes priorités et tes projets en 5 lignes ;
   > – « Note que… » : je range la règle, la décision ou l'info au bon endroit ;
   > – « Range ma boîte » : ce que tu as déposé dans `01-BOITE/` va à sa place ;
   > – « Nouveau projet : … » ou « Nouveau client : … » ;
   > – « Fais le point », une fois par semaine.
   >
   > Reste à compléter : [en mots simples, d'après la ligne « À compléter » du contrôle]. Les réglages automatiques
   > marchent à partir de ta prochaine session.

## B. Réorganiser un dossier déjà plein
Le détail et un exemple de plan : `references/reorganiser.md`.
1. **L'inventaire** : `python3 scripts/inventaire.py "<dossier>"` (ce qu'il y a, où, les doublons, les projets de code, les
   gros fichiers, ce qui dort depuis plus d'un an, le titre de chaque note). Lire quelques notes si besoin.
2. **Le plan, en un seul message** : pour chaque dossier d'arrivée, ce qui y va (des noms qu'elle reconnaît, regroupés) ;
   ce qui va aux archives, et pourquoi ; ce qui reste en place, et pourquoi. Puis seulement les questions du mode A dont
   les fichiers ne donnent pas la réponse. Fin : « Je range tout ça ? Rien n'est supprimé, et je peux tout annuler. »
3. **À son oui** :
   - `squelette.py` (si `git` est installé, il garde une photo du dossier avant le rangement) ;
   - le plan dans un fichier (`references/reorganiser.md`), testé avec `python3 .claude/scripts/deplacer.py <plan> --essai`,
     puis lancé sans `--essai`. Les liens entre notes sont réparés ; le journal du rangement va dans
     `05-ARCHIVES/rangements/`.
4. **Remplir le noyau et les suivis** (mode A, étape 3) avec ses réponses et ce que disent ses fichiers, en citant le
   fichier ; jamais une déduction. Puis sommaires, vérification et livraison (mode A, étapes 4 et 5), avec en plus :
   « Avant : N fichiers. Après : N fichiers (les chiffres de `deplacer.py`). Pour annuler, dis-moi « annule le
   rangement ». »
5. **« Annule le rangement »** : `python3 .claude/scripts/deplacer.py --annuler <le journal .json le plus récent>`.

## C. Ranger la boîte (« range ma boîte », « range ça »)
1. Lire `01-BOITE/` : chaque fichier, et chaque ligne de `01-BOITE/notes.md`.
2. Pour chacun, sa place (les règles « Ranger » du `CLAUDE.md` du cerveau) :
   - une règle sur sa façon de travailler → `00-NOYAU/regles.md` (la ligne concernée réécrite, datée) ;
   - une décision → `00-NOYAU/decisions.md` ; un changement de priorité → `00-NOYAU/maintenant.md` (réécrit) ;
   - une info, une tâche ou un fichier d'un projet ou d'un client → son dossier et son `suivi.md` ;
   - ce qu'on apprend (formation, livre, article, méthode) → `04-RESSOURCES/<sujet>/` ;
   - une idée sans projet → `04-RESSOURCES/idees.md`.
   Une note que j'écris (une note rapide, un texte collé) : un nom en minuscules avec des tirets et un titre `# …`. Un
   fichier déposé : déplacé tel quel, avec son nom. Un fichier dont tout le contenu est passé dans les notes (une liste
   de tâches) : dans `05-ARCHIVES/boite/`.
3. Ce qui hésite entre deux places : une seule question pour tout, avec ma proposition pour chacun.
4. `notes.md` vidé (son titre reste), les sommaires, puis une ligne par élément : « X → Y ».

## D. Entretien (« fais le point », une fois par semaine)
Le détail : `references/entretien.md`.
1. `python3 .claude/scripts/verifier.py` : corriger tout de suite le mécanique (lien cassé, sommaire, fichier à la
   racine, note sans titre).
2. Relire le noyau (`identite.md`, `regles.md`, `maintenant.md`, les 10 dernières lignes de `decisions.md`) : deux
   règles qui se contredisent, une priorité ou un chiffre dépassé, une même règle écrite à deux endroits.
3. Le rapport, court : « Cerveau vérifié : X corrigés. À trancher : 1) … 2) … » (une ligne chacun, avec ma proposition) ;
   et si une même demande est revenue au moins 3 fois : « Tu veux que j'en fasse un skill ? ».
Rien de ce qui touche à ses règles, ses chiffres ou ses priorités ne change sans son accord.

## Pourquoi c'est construit comme ça
`references/architecture.md` : le rôle de chaque dossier et de chaque fichier, et les sources. À lire avant d'adapter la
structure à une demande particulière.
