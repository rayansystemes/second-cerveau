# Second cerveau pour Claude

Un skill qui transforme un dossier de ton ordinateur en second cerveau. Dès que tu ouvres une session, Claude sait qui tu
es, ce que tu vends, tes priorités et où en sont tes projets. Il range chaque chose à sa place, et il apprend de tes
corrections.

C'est la version partageable du système que j'utilise tous les jours. — Rayan ([@rayan.systemes](https://www.instagram.com/rayan.systemes/))

## Ce qu'il fait
- **Il crée ton cerveau en 6 questions** : qui tu es, tes règles, tes priorités, un dossier par projet et par client.
- **Il range un dossier en désordre** : il te montre d'abord son plan, et rien ne bouge sans ton oui. Rien n'est
  supprimé, les liens entre tes notes sont réparés, et tout s'annule en une phrase.
- **Il apprend de toi** : chaque correction devient une règle datée, chaque décision une ligne dans ton journal.
- **Il reste propre tout seul** : après chaque réponse, les sommaires se mettent à jour et l'historique se sauvegarde.
  Une fois par semaine, « fais le point » vérifie tout.

## Ce que tu obtiens
```
cerveau/
├── CLAUDE.md          le mode d'emploi, lu par Claude à chaque session
├── 00-NOYAU/          qui tu es, tes règles, tes priorités, tes décisions, tes outils
├── 01-BOITE/          tu y déposes tout en vrac, Claude le range
├── 02-PROJETS/        un dossier par projet, avec sa page de suivi
├── 03-DOMAINES/       ce que tu gères en continu : clients, contenu, ventes…
├── 04-RESSOURCES/     ce que tu apprends : formations, livres, méthodes, idées
└── 05-ARCHIVES/       ce qui est fini (Claude ne le lit pas)
```

## Ce qu'il te faut
- **Claude Code**, inclus dans les abonnements payants de Claude (Pro ou plus) : dans l'app Claude (onglet Code) ou
  dans le terminal. Le skill a besoin d'accéder à un dossier de ton ordinateur : une conversation Claude classique ne
  suffit pas.
- **Python 3** et **git**, conseillés (déjà là sur la plupart des Mac). Sans eux, le skill marche quand même, sans les
  mises à jour automatiques.

## L'installer
**Le plus simple** : ouvre Claude Code et colle ce message :
```
Installe ce skill : clone https://github.com/rayanbenaz-cloud/second-cerveau dans ~/.claude/skills/second-cerveau
```

**Ou à la main** : bouton vert « Code » → « Download ZIP », dézippe, renomme le dossier `second-cerveau` (sans
`-main`) et mets-le dans `~/.claude/skills/` (le dossier `.claude` de ton dossier personnel). Ouvre ensuite une nouvelle
session de Claude Code.

## T'en servir
1. Crée un dossier vide (par exemple `cerveau` dans tes Documents), ouvre Claude Code dedans et dis :
   **« crée mon second cerveau »**. Il te pose 6 questions et construit tout.
   Tu as déjà un dossier plein ? Ouvre Claude Code dedans et dis : **« organise ce dossier en second cerveau »**.
2. Ensuite, ouvre toujours Claude Code dans ce dossier, et parle-lui normalement :

| Tu dis | Il fait |
|---|---|
| « Où j'en suis ? » | tes priorités et tes projets en 5 lignes |
| « Note que… » | il range la règle, la décision ou l'info au bon endroit |
| « Range ma boîte » | tout ce que tu as déposé dans `01-BOITE/` va à sa place |
| « Nouveau projet : … », « Nouveau client : … » | son dossier et sa page de suivi |
| « Fais le point » (une fois par semaine) | il vérifie tout et te dit ce qui est à trancher |

## Questions
- **Mes données ?** Elles restent sur ton ordinateur, dans ton dossier. Le skill n'envoie rien nulle part, et ses
  réglages interdisent à Claude de lire tes fichiers de secrets (comme `.env`).
- **Obsidian ?** Oui : le dossier s'ouvre tel quel comme un coffre.
- **Je peux le modifier ?** Oui, c'est fait pour (licence MIT).

## D'où vient la méthode
La documentation d'Anthropic sur la mémoire de Claude Code, le context engineering et les skills ; le « LLM Wiki »
d'Andrej Karpathy ; la méthode PARA de Tiago Forte ; gbrain de Garry Tan. Le détail et les liens :
[`references/architecture.md`](references/architecture.md).
