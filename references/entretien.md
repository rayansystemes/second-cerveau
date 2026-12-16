# L'entretien du cerveau (mode D, une fois par semaine)

## Le contrôle automatique
`python3 .claude/scripts/verifier.py` (depuis le cerveau). Il ne change rien. Il donne :
- **À corriger** (on le fait tout de suite, sans demander) : liens cassés, fichiers chargés trop longs, un fichier à la
  racine, une note sans titre, un dossier du cerveau qui manque, un secret écrit dans une note (on l'enlève et on note
  seulement où il est rangé, puis on le dit à la personne : elle devra peut-être changer ce code).
- **À regarder** (on le soumet à la personne) : la boîte pas vide, des priorités de plus de 14 jours, des « À
  compléter », un projet qui n'a pas bougé depuis 30 jours, des doublons, des noms de notes à nettoyer.

## La relecture (ce qu'un script ne voit pas)
Lire `00-NOYAU/identite.md`, `regles.md`, `maintenant.md` et les 10 dernières lignes de `decisions.md`, et chercher :
- deux règles qui se contredisent (la plus récente gagne : on réécrit l'autre, avec l'accord de la personne) ;
- une règle écrite à deux endroits (on garde une place, l'autre renvoie vers elle) ;
- un chiffre, une offre ou une priorité dépassés par une décision plus récente ;
- un projet de `maintenant.md` fini ou abandonné (son dossier → `05-ARCHIVES/`, une ligne dans `decisions.md`) ;
- une demande revenue au moins 3 fois dans les dernières semaines (dans `decisions.md`, les suivis) : proposer d'en faire
  un skill.

## Le rapport (court : elle le lit sur son téléphone)
```
Cerveau vérifié : 4 corrigés (2 liens, 1 note sans titre, 1 fichier rangé).
À trancher :
1) Tes priorités datent de 3 semaines : le lancement est-il toujours ton objectif n° 1 ?
2) Le projet « site » n'a pas bougé depuis 40 jours : je le mets en pause ou aux archives ?
3) Tu m'as demandé 3 fois un post LinkedIn : tu veux que j'en fasse un skill ?
```
Rien de ce qui touche à ses règles, ses chiffres ou ses priorités ne change sans son oui.
