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

- **Demande (résumé fidèle)** : Génération d'une classe Python `PartiePlanningPoker` dans `src/moteur.py` séparée de l'interface pour gérer le nombre de joueurs, leurs pseudos et la règle de validation, exposée via une route FastAPI `/api/configurer` et un formulaire React.
- **Résultat** : modifié
- **Ce que nous avons vérifié** : Lecture ligne à ligne par le copilote et essai manuel de saisie des joueurs avec vérification du rejet si moins de 2 joueurs sont saisis.
- **Ce que nous avons changé ou rejeté, et pourquoi** : Séparation stricte entre `src/moteur.py` (logique pure sans dépendance web) et `src/api.py` pour pouvoir tester le moteur sans lancer l'interface en séance 2.

### 2026-11-05 : Chargement et validation du fichier de backlog JSON enrichi (US-01b)

- **Demande (résumé fidèle)** : Ajout des méthodes `charger_backlog_dict`, `charger_backlog_fichier` et `fonctionnalite_courante` dans `src/moteur.py` adaptées à notre schéma JSON.
- **Résultat** : modifié
- **Ce que nous avons vérifié** : Lecture du code par le copilote et test avec `exemples/backlog.json` en vérifiant l'encodage UTF-8 pour les clés accentuées (`fonctionnalités`, `priorité`).
- **Ce que nous avons changé ou rejeté, et pourquoi** :

## Bilan (à compléter en séance 4, 3 lignes)

- Nombre d'entrées et de propositions rejetées ou corrigées :
- Tâches où l'IA a fait gagner du temps :
- Tâches où l'IA a fait perdre du temps :
