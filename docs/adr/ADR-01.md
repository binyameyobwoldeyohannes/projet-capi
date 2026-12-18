# ADR-01 : Choix du langage et de l'organisation du code

- **Date** : 2026-11-05 (rédigé le 2026-12-18)
- **Statut** : acceptée
- **Auteurs** : Membre A, Membre B (binôme B45)
- **Liens** : US-01a, US-01b, US-02 ; `src/regles.py`, `src/moteur.py`, `src/api.py`, `src/index.html` ; tests `tests/test_regles.py`, `tests/test_moteur.py` ; MR !4

## Contexte

Le sujet impose de tester les règles de validation séparément de l'interface, avec des tests écrits avant le code (séance 2), et laisse le langage libre (validé avant la séance 1). Nous avions environ 4 séances de 2 h, nous connaissions tous les deux Python et les bases du web, et l'application devait se lancer en une commande après un `git clone` (FURPS : *Supportability* et *Usability*).

## Options envisagées

1. **Python avec Tkinter (application de bureau)** : un seul langage et rien à installer en plus, mais l'interface est datée, difficile à rendre agréable, et la logique a tendance à se mélanger aux callbacks des widgets.
2. **Java avec JavaFX** : typage fort, JUnit bien connu, mais installation et configuration plus lourdes (JDK, Maven, modules JavaFX), et c'est le langage que nous maîtrisons le moins.
3. **Python (FastAPI) pour le moteur, page React pour l'interface** : moteur en Python pur testable avec pytest, interface web moderne dans le navigateur, mode distant possible plus tard ; en contrepartie, deux langages et une API à maintenir entre les deux.

## Décision

Nous retenons l'option 3, organisée en trois couches : `regles.py` (fonctions pures, sans état ni dépendance), `moteur.py` (classe `PartiePlanningPoker` : joueurs, tours, JSON) et `api.py` (FastAPI, aucune règle métier) ; l'interface `index.html` ne fait qu'appeler l'API.

## Conséquences

- Positives : les règles se testent sans lancer de serveur (8 tests dans `test_regles.py`) ; ajouter une règle revient à ajouter une fonction au dictionnaire `REGLES` ; le moteur se teste aussi sans interface (`test_moteur.py`).
- **Négatives** : deux langages (Python, JavaScript) ; React et Babel sont chargés depuis un CDN, donc l'interface a besoin d'Internet ; l'état de la partie est une variable globale du serveur, ce qui limite l'application à une seule partie à la fois.
- Ce qui nous ferait revenir sur cette décision : passer au mode distant avec plusieurs parties simultanées (il faudrait une partie par session), ou une exigence de fonctionnement hors ligne.
