# Projet CAPI : application de Planning Poker (binôme B45)

[![pipeline](https://gitlab.com/projet-capi-binome-b4-5/projet-capi/badges/main/pipeline.svg)](https://gitlab.com/projet-capi-binome-b4-5/projet-capi/-/pipelines)

Application web de Planning Poker pour estimer un backlog en équipe, sur un même ordinateur (mode local) ou chacun sur son appareil (mode distant).
Le moteur (règles, déroulement de la partie, JSON) est écrit en **Python** et exposé par une API **FastAPI** ; l'interface est une page **React**.
Règles disponibles : **stricte**, **médiane**, **moyenne**, **majorité absolue** et **majorité relative**, avec un premier tour toujours à l'unanimité. Bonus : chronomètre de discussion après un désaccord et historique des tours.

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

Pour jouer **à distance** (chacun sur son appareil, sur le même réseau Wi-Fi), lancer le serveur en l'ouvrant au réseau local :

```bash
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000
```

L'animateur ouvre http://127.0.0.1:8000, choisit « Chacun sur son appareil », et l'application affiche le lien à donner aux joueurs (de la forme `http://<adresse-du-PC>:8000/?joueur`). Si un joueur ne peut pas se connecter, vérifier que le pare-feu autorise le port 8000.

Lancer les tests :

```bash
python -m pytest
```

Générer la documentation en local (dossier `site/`) :

```bash
pdoc src -o site
```

## Déroulement d'une partie

1. Indiquer le nombre de joueurs, leurs pseudos, la règle de validation, le mode (local ou distant) et le temps de discussion.
2. Charger un backlog JSON (ou l'exemple fourni).
3. En local, chaque joueur vote à son tour, en secret ; à distance, chacun vote sur son appareil, dans n'importe quel ordre, et peut changer d'avis jusqu'à la révélation ; les cartes sont révélées quand tout le monde a voté. En cas de désaccord, un chronomètre lance le temps de discussion, et les tours précédents s'affichent sur la fiche.
4. Si tous les joueurs jouent la carte café, la partie est sauvegardée et peut être reprise depuis le menu.
5. Quand toutes les fonctionnalités sont estimées, le résultat est exporté en JSON.

## Format des fichiers JSON

Des exemples complets sont dans [`exemples/`](exemples/).

| Fichier | Exemple | Contenu |
|---|---|---|
| Backlog (entrée) | [`exemples/backlog.json`](exemples/backlog.json) | `projet` et `fonctionnalités` (chaque fonctionnalité : `id`, `titre`, `description`, `priorité`, `statut`) |
| Export final | [`exemples/export-final.json`](exemples/export-final.json) | `type: "export_capi"`, `projet`, `regle`, `mode`, `joueurs`, `fonctionnalités` avec `estimation`, `historique` (votes de chaque tour) |
| Sauvegarde café | [`exemples/sauvegarde-cafe.json`](exemples/sauvegarde-cafe.json) | `type: "sauvegarde_capi"`, `projet`, `regle`, `mode` (facultatif), `joueurs`, `index_courant` (fonctionnalité à reprendre), `fonctionnalités`, `historique` (facultatif) |

Pendant une partie, l'application écrit l'export et la sauvegarde dans le dossier `sorties/` (non versionné). Les deux fichiers peuvent aussi être téléchargés depuis l'interface. Pour reprendre une partie : bouton « Reprendre une partie (fichier) » ou « Reprendre la dernière pause café » sur l'écran de configuration.

Règles (valeur de `regle`) : `stricte`, `mediane`, `moyenne`, `majorite_absolue`, `majorite_relative`. On les choisit sur l'écran « Nouvelle partie ».

Cartes : `0`, `1/2`, `1`, `2`, `3`, `5`, `8`, `13`, `20`, `40`, `100`, `?`, `cafe`.

## Documentation générée

La documentation est générée par la CI avec `pdoc` à chaque pipeline :

- artefact `documentation` du job du même nom (onglet *Build > Pipelines*, puis télécharger l'artefact) ;
- version en ligne (GitLab Pages, branche principale) : https://projet-capi-binome-b4-5.gitlab.io/projet-capi/

## Organisation du dépôt

```
src/regles.py     règles de validation (sans dépendance à l'interface)
src/moteur.py     déroulement de la partie, export, sauvegarde et reprise
src/api.py        API FastAPI qui expose le moteur (et les jetons du mode distant)
src/index.html    interface React
tests/            tests unitaires (pytest)
exemples/         backlog, export final et sauvegarde café d'exemple
rendus/           R0, R1, R2
docs/             ADR, revue croisée, rétrospectives, rapport
```

## Choix et limites

- Le moteur est découpé en trois couches (`regles.py`, `moteur.py`, `api.py`) pour tester les règles sans interface ; voir [ADR-01](docs/adr/ADR-01.md).
- Cinq règles sont implémentées, chacune est une fonction du dictionnaire `REGLES`. Le premier tour exige toujours l'unanimité. Les arrondis de la médiane et de la moyenne, la carte « ? », les égalités en majorité relative et la carte café sont expliqués dans [ADR-02](docs/adr/ADR-02.md).
- En mode local, un écran de passage masque les cartes entre deux joueurs. En mode distant, chaque pseudo reçoit un jeton secret à la connexion : personne ne peut voter à la place d'un autre, et le serveur ne publie que les noms de ceux qui ont voté, jamais leurs cartes.
- Le mode distant interroge le serveur toutes les 1,5 s au lieu d'utiliser des WebSockets : plus simple à écrire et à tester, mais un peu de latence. Il ne fonctionne que sur un même réseau local, sans comptes ni mot de passe.
- À la pause café, la fonctionnalité en cours est réestimée depuis le tour 1 à la reprise ; le tour interrompu reste dans l'historique.
- Le chronomètre est seulement indicatif : il ne bloque pas le vote quand le temps est écoulé.
- L'état de la partie est gardé en mémoire par le serveur : une seule partie à la fois, perdue si le serveur s'arrête sans pause café. Si un joueur ferme son onglet en mode distant, il ne peut revenir qu'après une nouvelle configuration.
- L'interface charge React depuis un CDN : il faut une connexion Internet.
- Non réalisé : parties multiples simultanées, connexion par Internet.
