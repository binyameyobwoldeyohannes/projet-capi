# Projet CAPI : application de Planning Poker (binôme B45)

[![pipeline](https://gitlab.com/projet-capi-binome-b4-5/projet-capi/badges/main/pipeline.svg)](https://gitlab.com/projet-capi-binome-b4-5/projet-capi/-/pipelines)

Application web de Planning Poker pour estimer un backlog en équipe sur un même appareil (mode local).
Le moteur (règles, déroulement de la partie, JSON) est écrit en **Python** et exposé par une API **FastAPI** ; l'interface est une page **React**.
Règles disponibles : **stricte** (unanimité) et **médiane** (à partir du 2e tour), avec un premier tour toujours à l'unanimité.

## Installation et lancement

Prérequis : **Python 3.10 ou plus** (testé avec 3.12) et `pip`. Un navigateur récent avec accès à Internet (React est chargé depuis unpkg.com).

```bash
git clone https://gitlab.com/projet-capi-binome-b4-5/projet-capi.git
cd projet-capi
python -m pip install -r requirements.txt
```

Lancer l'application (depuis la racine du dépôt), puis ouvrir http://127.0.0.1:8000 :

```bash
python -m uvicorn src.api:app --reload
```

Lancer les tests :

```bash
python -m pytest
```

Générer la documentation en local (dossier `site/`) :

```bash
pdoc src -o site
```

## Déroulement d'une partie

1. Indiquer le nombre de joueurs, leurs pseudos et la règle de validation.
2. Charger un backlog JSON (ou l'exemple fourni).
3. Chaque joueur vote à son tour, en secret ; les cartes sont révélées quand tout le monde a voté.
4. Si tous les joueurs jouent la carte café, la partie est sauvegardée et peut être reprise depuis le menu.
5. Quand toutes les fonctionnalités sont estimées, le résultat est exporté en JSON.

## Format des fichiers JSON

Des exemples complets sont dans [`exemples/`](exemples/).

| Fichier | Exemple | Contenu |
|---|---|---|
| Backlog (entrée) | [`exemples/backlog.json`](exemples/backlog.json) | `projet` et `fonctionnalités` (chaque fonctionnalité : `id`, `titre`, `description`, `priorité`, `statut`) |
| Export final | [`exemples/export-final.json`](exemples/export-final.json) | `type: "export_capi"`, `projet`, `regle`, `joueurs`, `fonctionnalités` avec `estimation` |
| Sauvegarde café | [`exemples/sauvegarde-cafe.json`](exemples/sauvegarde-cafe.json) | `type: "sauvegarde_capi"`, `projet`, `regle`, `joueurs`, `index_courant` (fonctionnalité à reprendre), `fonctionnalités` |

Pendant une partie, l'application écrit l'export et la sauvegarde dans le dossier `sorties/` (non versionné). Les deux fichiers peuvent aussi être téléchargés depuis l'interface. Pour reprendre une partie : bouton « Reprendre une partie (fichier) » ou « Reprendre la dernière pause café » sur l'écran de configuration.

Cartes : `0`, `1/2`, `1`, `2`, `3`, `5`, `8`, `13`, `20`, `40`, `100`, `?`, `cafe`.

## Documentation générée

La documentation est générée par la CI avec `pdoc` à chaque pipeline :

- artefact `documentation` du job du même nom (onglet *Build > Pipelines*, puis télécharger l'artefact) ;
- version en ligne (GitLab Pages, branche principale) : https://projet-capi-binome-b4-5.gitlab.io/projet-capi/

## Organisation du dépôt

```
src/regles.py     règles de validation (sans dépendance à l'interface)
src/moteur.py     déroulement de la partie, export, sauvegarde et reprise
src/api.py        API FastAPI qui expose le moteur
src/index.html    interface React
tests/            tests unitaires (pytest)
exemples/         backlog, export final et sauvegarde café d'exemple
rendus/           R0, R1, R2
docs/             ADR, revue croisée, rétrospectives, rapport
```

## Choix et limites

<!-- À RÉDIGER PAR LE BINÔME (5 à 10 lignes, IA interdite) -->
