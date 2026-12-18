# AI_LOG.md : journal d'usage de l'IA

> À placer à la racine du dépôt. À remplir **au fil de l'eau**, pas en fin de projet. Une entrée par tâche (pas par message), en 5 lignes.
> Rappel : l'IA est autorisée pour le **code de production** et la **configuration d'outils** uniquement. Qui a fait la demande, les fichiers touchés et les commits se retrouvent dans l'historique Git : ne les recopiez pas.

## Outils utilisés (à remplir une fois)

| Outil  | Modèle (si connu) | Mode (autocomplétion, chat, agent) |
| ------ | ----------------- | ---------------------------------- |
| Gemini | Gemini            | Chat                               |

Fichier d'instructions pour agent versionné (`CLAUDE.md`, `AGENTS.md`...) : non

## Entrées

### 2026-11-05 : Squelette du moteur et configuration de la partie (US-01a)

- **Demande (résumé fidèle)** : Génération d'une classe Python `PartiePlanningPoker` dans `src/moteur.py` séparée de l'interface pour gérer le nombre de joueurs, leurs pseudos et la règle de validation.
- **Résultat** : modifié
- **Ce que nous avons vérifié** : Lecture ligne à ligne par le copilote et vérification de la levée d'exception `ValueError` si moins de 2 joueurs sont fournis ou si la règle est inconnue.
- **Ce que nous avons changé ou rejeté, et pourquoi** : Nettoyage des espaces vides dans les pseudos (`strip()`) et isolation stricte dans `src/moteur.py` sans dépendance web pour permettre les tests unitaires en séance 2.

### 2026-11-05 : Chargement et validation du fichier de backlog JSON (US-01b)

- **Demande (résumé fidèle)** : Ajout des méthodes `charger_backlog_dict`, `charger_backlog_fichier` et `fonctionnalite_courante` dans `src/moteur.py` pour parser le fichier JSON et retourner la première fonctionnalité.
- **Résultat** : modifié
- **Ce que nous avons vérifié** : Lecture du code par le copilote et test avec le fichier `exemples/backlog.json` ainsi qu'avec un dictionnaire JSON incomplet.
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-18 : Configuration du pipeline GitLab CI (.gitlab-ci.yml)

- **Demande (résumé fidèle)** : Génération d'un fichier `.gitlab-ci.yml` déclenché sur les push et les Merge Requests pour installer `requirements.txt` et exécuter `pytest` sous Python 3.12.
- **Résultat** : modifié
- **Ce que nous avons vérifié** : Exécution du pipeline sur GitLab et vérification qu'il échoue bien (run rouge) sur les tests non encore implémentés.
- **Ce que nous avons changé ou rejeté, et pourquoi** : Utilisation de `python -m pytest` au lieu de `pytest` seul pour éviter un `ModuleNotFoundError` sur le package `src`, et rédaction de commentaires personnels sur chaque bloc du YAML.

### 2026-11-18 : Implémentation du moteur de règles et branchement dans le jeu (US-03, US-04, US-05)

- **Demande (résumé fidèle)** : Implémentation de `evaluer_votes` dans `src/regles.py` contrainte par nos 8 tests unitaires sans les modifier, puis intégration dans `src/moteur.py`, `src/api.py` et `src/index.html`.
- **Résultat** : modifié
- **Ce que nous avons vérifié** : Exécution de `python -m pytest` (8/8 tests verts) et simulation manuelle d'une partie complète en mode médiane (tour 1 à l'unanimité puis validation au tour 2).
- **Ce que nous avons changé ou rejeté, et pourquoi** : Structuration des règles via un dictionnaire extensible `REGLES` dans `src/regles.py` afin qu'ajouter une nouvelle règle ne modifie pas les règles existantes.

### 2026-12-18 : Mode distant (US-11)

- **Demande (résumé fidèle)** : Ajout d'un mode où chaque joueur vote depuis son appareil sur le réseau local : attribut `mode` dans le moteur, jetons par joueur et routes `/api/rejoindre` et `/api/invitation` dans l'API, écrans animateur et joueur, uniquement les tests pour le mode distant `test_distant.py`.
- **Résultat** : accepté
- **Ce que nous avons vérifié** : 51 tests verts, partie à 3 sur un PC et deux téléphones, vote refusé sans jeton.
- **Ce que nous avons changé ou rejeté, et pourquoi** : …


## Bilan (à compléter en séance 4, 3 lignes)

- Nombre d'entrées et de propositions rejetées ou corrigées :
- Tâches où l'IA a fait gagner du temps :
- Tâches où l'IA a fait perdre du temps :
