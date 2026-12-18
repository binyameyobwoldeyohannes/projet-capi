# Rétrospective

## Partie A : rétrospective de sprint (séance 3)

### Faits

| US prévues | US terminées | Points prévus | Points réalisés (vélocité) |
|---|---|---|---|
| US-01a, US-01b, US-02 | US-01a, US-01b, US-02, puis US-03, US-04, US-05 (ajoutées en séance 2 avec les tests d'abord) | 11 | 20 |

On a terminé tout ce qui était prévu au sprint 1, mais on a surtout avancé sur les règles parce que la séance 2 était consacrée aux tests du moteur de règles. US-06a et US-06b (export et café) n'étaient pas commencées à la séance 3.

### Start / Stop / Continue

| Start (commencer à faire) | Stop (arrêter de faire) | Continue (continuer à faire) |
|---|---|---|
| A : lancer les tests en local avant chaque push, pour ne plus découvrir les erreurs dans la CI. | A : travailler longtemps sur une branche sans faire de merge request. | A : écrire le test avant le code, comme pour la médiane (CA-05.1). |
| B : mettre un minuteur pour changer de pilote toutes les 20 minutes. | B : modifier `AI_LOG.md` en même temps chacun de son côté (conflits au merge). | B : relire la MR de l'autre avant de fusionner. |

### Actions pour le sprint suivant (2 maximum)

| # | Action concrète et vérifiable | Comment saura-t-on qu'elle a été faite ? |
|---|---|---|
| 1 | Une branche et une merge request par US, relue et fusionnée par l'autre membre. | Chaque MR du sprint 2 a une approbation ou un commentaire de l'autre membre. |
| 2 | Lancer `python -m pytest` avant chaque push. | Aucun pipeline rouge sur `main` pendant le sprint 2 (hors commit rouge volontaire des tests). |

### Réponses aux issues reçues

- Issue 1 (lien) : …
- Issue 2 (lien) : …

Run de CI avec l'étape de documentation : …

---

## Partie B : rétrospective de fin de projet (séance 4)

### 1. Estimation et réalité (3 US)

| US | Estimation (points) | Temps réel passé | Commentaire |
|---|---|---|---|
| US-03 (règle stricte) | 2 | environ 1 h | Conforme : une seule condition sur l'unanimité, les tests étaient simples à écrire. |
| US-05 (médiane) | 5 | environ 2 h 30 | Un peu plus long que prévu : trier les cartes « 1/2 » et « 100 » comme des nombres, ignorer « ? » et trancher le cas pair. |
| US-06b (sauvegarde café et reprise) | 5 | environ 3 h 30 | Sous-estimée : il a fallu vérifier le fichier rechargé, corriger un bug (votes gardés après la pause) et relier l'interface. |

Conclusion sur l'estimation en difficulté : estimer en difficulté plutôt qu'en heures marchait bien pour comparer les US entre elles (US-03 reste clairement la plus simple). Par contre, on a sous-estimé les US qui touchent aux fichiers et à l'interface, parce qu'au planning poker on pensait surtout à la logique et pas aux cas d'erreur.

### 2. Une pratique

La plus utile a été d'écrire les tests avant le code : la table de décision nous a obligés à trancher la médiane paire et la carte « ? » avant de coder, et le test `test_CA_05_1` a échoué tant que la carte supérieure n'était pas retenue. La plus gênante a été l'intégration continue au début : le premier pipeline échouait avec un `ModuleNotFoundError` sur `src`, alors que les tests passaient en local, et on a perdu du temps avant de passer à `python -m pytest`.

### 3. L'IA

- Tâches où elle a fait gagner du temps, et tâches où elle en a fait perdre : elle a fait gagner du temps sur le fichier de CI, sur l'export et la sauvegarde JSON et sur l'interface. Elle en a fait perdre sur l'interface, dont la première version ne nous plaisait pas et a été refaite.
- Nombre de propositions rejetées ou corrigées : 4 (pseudos sans `strip()`, commande `pytest` dans la CI, règles en `if` remplacées par le dictionnaire `REGLES`, première version de l'interface).
- Ce que nous ferions différemment : donner plus de contexte à l'IA dès le départ (nos tests, notre table de décision) pour avoir moins de corrections à faire ensuite.
