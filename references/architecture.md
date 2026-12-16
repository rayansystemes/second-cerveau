# Pourquoi le second cerveau est construit comme ça

## Sommaire
1. Le principe · 2. Le dossier · 3. Les fichiers du noyau · 4. Les réglages automatiques · 5. Adapter · Sources

## 1. Le principe
- **Claude n'a pas de mémoire d'une session à l'autre** : ce qu'il sait de toi au démarrage, c'est ce qu'il lit. Le
  `CLAUDE.md` à la racine d'un dossier est lu tout seul à chaque session de Claude Code, avec les fichiers qu'il importe
  (`@chemin`) [Anthropic, mémoire].
- **Le contexte est une ressource limitée** : plus Claude a de texte chargé, moins il retrouve bien une information. Au
  démarrage, seulement l'essentiel ; le reste se lit au moment où la tâche le demande, grâce aux noms de dossiers, aux
  sommaires et aux chemins [Anthropic, context engineering].
- **Un `CLAUDE.md` de moins de 200 lignes**, en titres et en puces, avec des consignes précises et vérifiables. Deux
  consignes qui se contredisent : Claude en choisit une au hasard. Améliorer un cerveau, c'est souvent retirer des
  lignes [Anthropic, mémoire et bonnes pratiques].
- **Un `CLAUDE.md` dans un sous-dossier** n'est lu que quand Claude travaille dans ce sous-dossier : chaque dossier porte
  ses propres règles sans encombrer le reste [Anthropic, mémoire].
- **Un sommaire lu en premier, un journal daté en ajout seul** suffisent jusqu'à quelques centaines de notes, sans base de
  données [Karpathy, gbrain].
- **Une page vivante** : la vérité d'aujourd'hui en haut, réécrite ; l'historique daté en bas, on ajoute seulement
  [gbrain].
- **Ranger par action, pas par sujet** : projets (avec une fin), domaines (en continu), ressources (pour plus tard),
  archives (fini) [Tiago Forte, PARA]. On ajoute devant le noyau (ce que Claude lit toujours) et la boîte d'entrée.
- **Le cerveau apprend** : chaque correction réécrit une règle, chaque décision laisse une ligne datée, chaque tâche
  réussie qui revient devient un skill [Anthropic, skills ; Karpathy].
- **L'humain garde la main** : rien d'envoyé, de publié, de payé ni de supprimé sans son accord.

## 2. Le dossier
| Élément | Rôle | Lu |
|---|---|---|
| `CLAUDE.md` | le mode d'emploi du cerveau : où est quoi, comment ranger, ce que Claude ne fait jamais | à chaque session |
| `00-NOYAU/` | `identite.md`, `regles.md`, `maintenant.md` (importés par `CLAUDE.md`) ; `decisions.md`, `outils.md`, `modeles/` | les 3 premiers à chaque session ; le reste à la demande |
| `01-BOITE/` | tout ce qu'on dépose sans réfléchir ; `notes.md` pour une idée en une ligne | quand on dit « range ma boîte » |
| `02-PROJETS/` | un dossier par projet qui a une fin, avec son `suivi.md` | quand on travaille sur ce projet |
| `03-DOMAINES/` | ce qu'on gère en continu : `clients/` (un dossier par client), `contenu/`, `ventes/`, `finances/`… | à la demande |
| `04-RESSOURCES/` | ce qu'on apprend : formations, livres, méthodes, modèles, `idees.md` | à la demande |
| `05-ARCHIVES/` | ce qui est fini ou remplacé ; `rangements/` (les journaux pour annuler) | jamais, sauf demande |
| `.claude/settings.json` | les réglages automatiques (§ 4) | par Claude Code |
| `.claude/scripts/` | les outils : sommaires, vérification, déplacements | par les réglages et par Claude |
| `.claude/skills/` | les skills sur mesure de la personne, créés au fil du temps | leur nom et leur description, à chaque session |

Les numéros gardent l'ordre des dossiers partout (Finder, Obsidian, terminal). Les noms de notes en minuscules avec
des tirets évitent les liens cassés.

## 3. Les fichiers du noyau
- **`identite.md`** (40 lignes au plus) : ce que Claude ne peut pas deviner : l'activité, l'offre et le prix, la cible
  et ses mots, où en est la personne (des chiffres vrais), sa façon de parler.
- **`regles.md`** : comment Claude travaille avec elle. Une règle par ligne, datée, avec ses mots. C'est le fichier qui
  rend Claude meilleur chaque semaine : chaque correction s'y écrit une fois, et tout ce qui la contredit est aligné.
- **`maintenant.md`** (30 lignes au plus) : l'objectif n° 1, les projets actifs avec un lien vers leur suivi, la
  semaine, les échéances, ce qui est en attente. Réécrit quand les priorités changent.
- **`decisions.md`** : une ligne par décision qui compte (date, décision, pourquoi). On n'efface jamais : c'est la
  mémoire longue, que Claude relit quand une question revient.
- **`outils.md`** : les outils, les comptes, et **où** sont rangés les accès, jamais leur valeur ; l'ordre pour agir sur
  un outil (connecteur ou outil officiel, puis API, puis navigateur).
- **`modeles/suivi.md`** : la page vivante d'un projet ou d'un client.

## 4. Les réglages automatiques (`.claude/settings.json`)
- **Interdiction de lire les fichiers de secrets** (`.env`, `.secrets/`, clés) : une règle dans un réglage s'applique
  toujours ; une consigne écrite, presque toujours [Anthropic, bonnes pratiques].
- **À la fin de chaque réponse de Claude** : les sommaires des dossiers se mettent à jour ; et, si le skill a créé
  l'historique local avec git, tout est sauvegardé (on peut revenir à n'importe quel état passé).
- Ils marchent à partir de la session suivante, quand Claude Code relit ses réglages.

## 5. Adapter
- **Un domaine ou un projet qui a ses propres règles** : un `CLAUDE.md` dans son dossier (lu seulement là).
- **Une méthode qui revient** (écrire un post, préparer un appel, faire un devis) : un skill dans `.claude/skills/<nom>/`
  (`SKILL.md` : un `name`, une `description` qui dit quoi et quand, moins de 500 lignes ; le détail dans des fichiers à
  côté) [Anthropic, skills].
- **Obsidian** : le dossier s'ouvre tel quel comme un coffre ; les liens marchent dans les deux.
- **Ne jamais** : recopier une règle dans deux fichiers, charger un gros fichier à chaque session, garder deux versions
  d'une même page.

## Sources
- Anthropic, la mémoire de Claude Code : https://code.claude.com/docs/en/memory
- Anthropic, les bonnes pratiques de Claude Code : https://code.claude.com/docs/en/best-practices
- Anthropic, « Effective context engineering for AI agents » : https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic, écrire un skill : https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- Andrej Karpathy, « LLM Wiki » : https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
- Garry Tan, gbrain : https://github.com/garrytan/gbrain
- Tiago Forte, la méthode PARA : https://fortelabs.com/blog/para/
