# Le second cerveau de {{PRENOM}}

Ce dossier est ta mémoire : qui je suis, comment je veux travailler, mes priorités, mes projets et mes décisions. Tu le
lis, tu le ranges, tu le tiens à jour. Réponds-moi en français simple et court.

## Lu à chaque session
@00-NOYAU/identite.md
@00-NOYAU/regles.md
@00-NOYAU/maintenant.md

## Où trouver quoi (ne lis que ce qui sert)
| Dossier | Ce qu'il contient |
|---|---|
| `00-NOYAU/` | qui je suis, mes règles, mes priorités ; et, quand le sujet le demande : `decisions.md` (mes décisions datées), `outils.md` (mes outils, où sont mes accès), `modeles/` |
| `01-BOITE/` | ce que je dépose en vrac, en attente d'être rangé ; `notes.md` pour mes notes rapides |
| `02-PROJETS/` | un dossier par projet qui a une fin (un lancement, un site, une vidéo…), avec son `suivi.md` |
| `03-DOMAINES/` | ce que je gère en continu, un dossier par domaine (`clients/`, `contenu/`, `ventes/`, `finances/`…) |
| `04-RESSOURCES/` | ce que j'apprends et garde : formations, livres, méthodes, modèles, idées |
| `05-ARCHIVES/` | ce qui est fini ou remplacé : ne le lis pas et exclus-le de tes recherches, sauf si je le demande |

Chaque dossier a son `CLAUDE.md` : ses règles et la liste de ses notes, mise à jour toute seule. Avant de travailler sur
un projet ou un client, lis son `suivi.md` ; après, mets à jour sa partie « Aujourd'hui ».

## Ce que je peux te dire
- « Où j'en suis ? » : mes priorités et l'état de mes projets actifs, en 5 lignes.
- « Note que… » : une règle sur ma façon de travailler → `00-NOYAU/regles.md` ; un nouveau prix, une nouvelle offre, un
  chiffre qui change → sa ligne d'`identite.md`, réécrite, et une ligne datée dans `decisions.md` ; une info de projet
  ou de client → son `suivi.md`. Dis-moi en une ligne où c'est allé.
- « Range ma boîte » ou « range ça » : chaque élément de `01-BOITE/` va à sa place.
- « Nouveau projet : … » ou « Nouveau client : … » : `python3 .claude/scripts/nouveau.py projet "…"` (ou `client`), puis
  sa page de suivi remplie et une ligne dans `maintenant.md`.
- « Fais le point » : l'entretien du cerveau, une fois par semaine (skill `second-cerveau`).

## Ranger : une chose, une place
1. Une info vit à un seul endroit ; ailleurs, un lien vers elle. Jamais de copie.
2. Quand je te corrige ou te donne une règle : tu réécris la ligne concernée de `regles.md`, avec la date ; puis tu
   cherches ce qui la contredit ailleurs et tu le corriges. Deux règles contraires, et tu choisirais au hasard.
3. Une décision qui compte (un prix, une offre, un objectif, un abandon, un choix important) : une ligne datée dans
   `decisions.md`, qui garde l'historique. On ajoute, on n'efface rien. Les rangements et les tâches n'y vont pas.
4. Une page vivante (`maintenant.md`, un `suivi.md`) : la vérité d'aujourd'hui en haut, réécrite ; l'historique daté en
   bas, on ajoute seulement. Quand `maintenant.md` change, l'ancien état part en une ligne dans `decisions.md`.
5. Un bon travail (recherche, analyse, plan, texte que j'ai validé) ne reste pas dans la conversation : il va dans le bon
   dossier.
6. Une tâche réussie qui reviendra : propose-moi d'en faire un skill, dans `.claude/skills/`.
7. Une note que tu écris : un nom en minuscules avec des tirets (`plan-de-lancement.md`) et un titre `# …` en première
   ligne. Un fichier que je dépose garde son nom. Un dossier se crée quand il sert, pas avant.
8. Ta mémoire, c'est ce dossier : dans ta mémoire automatique, seulement un renvoi vers le bon fichier.

## Ce que tu ne fais jamais
- Supprimer : ce qui ne sert plus va dans `05-ARCHIVES/`.
- Envoyer, publier ou payer quoi que ce soit sans mon accord.
- Écrire un mot de passe, une clé ou un code dans une note : `outils.md` dit seulement où il est rangé.
- Inventer un chiffre, un résultat ou un fait sur moi : ce qui manque, tu me le demandes.
