import copy
import json
from typing import List, Dict, Any
from src.regles import evaluer_votes, REGLES

CARTES_VALEURS = [
    "0",
    "1/2",
    "1",
    "2",
    "3",
    "5",
    "8",
    "13",
    "20",
    "40",
    "100",
    "?",
    "cafe",
]
CHAMPS_REQUIS = ("id", "titre", "description", "priorité", "statut")
REGLES_AUTORISEES = tuple(REGLES)
TYPE_SAUVEGARDE = "sauvegarde_capi"
TYPE_EXPORT = "export_capi"
MODES = ("local", "distant")


class PartiePlanningPoker:
    def __init__(self):
        self.joueurs: List[str] = []
        self.regle: str = "stricte"
        self.mode: str = "local"
        self.projet: str = ""
        self.fonctionnalites: List[Dict[str, Any]] = []
        self.index_courant: int = 0
        self.tour: int = 1
        self.votes_courants: Dict[str, str] = {}
        self.dernier_resultat: Dict[str, Any] | None = None
        self.en_pause: bool = False
        # Historique de tous les tours joués (une entrée par tour évalué)
        self.historique: List[Dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Configuration et chargement du backlog
    # ------------------------------------------------------------------
    def configurer_partie(
        self, joueurs: List[str], regle: str = "stricte", mode: str = "local"
    ) -> None:
        noms_nettoyes = [j.strip() for j in joueurs if j.strip()]
        if len(noms_nettoyes) < 2:
            raise ValueError(
                "Une partie nécessite au moins 2 joueurs avec un pseudo valide."
            )
        if len(set(noms_nettoyes)) != len(noms_nettoyes):
            raise ValueError("Deux joueurs ne peuvent pas avoir le même pseudo.")
        if regle not in REGLES_AUTORISEES:
            raise ValueError(
                f"Règle invalide : choisissez parmi {', '.join(REGLES_AUTORISEES)}."
            )
        if mode not in MODES:
            raise ValueError("Mode invalide : choisissez 'local' ou 'distant'.")
        self.joueurs = noms_nettoyes
        self.regle = regle
        self.mode = mode
        self.tour = 1
        self.votes_courants = {}
        self.dernier_resultat = None
        self.en_pause = False
        self.historique = []

    @staticmethod
    def _verifier_fonctionnalites(liste_f: Any) -> None:
        if not isinstance(liste_f, list) or len(liste_f) == 0:
            raise ValueError(
                "La liste 'fonctionnalités' doit contenir au moins un élément."
            )
        for f in liste_f:
            if not isinstance(f, dict) or not all(k in f for k in CHAMPS_REQUIS):
                raise ValueError(
                    "Champs requis : 'id', 'titre', 'description', 'priorité', 'statut'."
                )

    def charger_backlog_dict(self, data: Dict[str, Any]) -> None:
        if (
            not isinstance(data, dict)
            or "projet" not in data
            or "fonctionnalités" not in data
        ):
            raise ValueError(
                "Structure JSON invalide : clés 'projet' et 'fonctionnalités' requises."
            )
        self._verifier_fonctionnalites(data["fonctionnalités"])
        self.projet = data["projet"]
        # Copie profonde : le backlog d'origine n'est jamais modifié (garantie minimale CU-01)
        self.fonctionnalites = copy.deepcopy(data["fonctionnalités"])
        self.index_courant = 0
        self.tour = 1
        self.votes_courants = {}
        self.dernier_resultat = None
        self.en_pause = False
        self.historique = []

    def charger_backlog_fichier(self, chemin: str) -> None:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.charger_backlog_dict(data)

    # ------------------------------------------------------------------
    # Déroulement des votes
    # ------------------------------------------------------------------
    def fonctionnalite_courante(self) -> Dict[str, Any] | None:
        if 0 <= self.index_courant < len(self.fonctionnalites):
            return self.fonctionnalites[self.index_courant]
        return None

    def est_terminee(self) -> bool:
        return len(self.fonctionnalites) > 0 and self.fonctionnalite_courante() is None

    def tous_ont_vote(self) -> bool:
        return len(self.joueurs) > 0 and len(self.votes_courants) == len(self.joueurs)

    def joueurs_ayant_vote(self) -> List[str]:
        # Seulement les noms : les cartes restent secrètes jusqu'à la révélation
        return [j for j in self.joueurs if j in self.votes_courants]

    def enregistrer_vote(self, joueur: str, carte: str) -> None:
        if self.en_pause:
            raise ValueError("Partie en pause café : reprenez la partie avant de voter.")
        if self.fonctionnalite_courante() is None:
            raise ValueError("Aucune fonctionnalité à estimer.")
        if joueur not in self.joueurs:
            raise ValueError(f"Joueur inconnu : {joueur}")
        if carte not in CARTES_VALEURS:
            raise ValueError(f"Carte invalide : {carte}")
        self.votes_courants[joueur] = carte

        if self.tous_ont_vote():
            liste_votes = [self.votes_courants[j] for j in self.joueurs]
            statut, valeur = evaluer_votes(liste_votes, self.regle, self.tour)
            self.dernier_resultat = {
                "statut": statut,
                "valeur": valeur,
                "votes": dict(self.votes_courants),
                "tour_evalue": self.tour,
                "fonctionnalite": self.fonctionnalites[self.index_courant]["id"],
            }
            self.historique.append(dict(self.dernier_resultat))
            # Les votes du tour sont toujours effacés après évaluation
            # (corrige le bug : après une pause café, les anciens votes restaient en mémoire)
            self.votes_courants = {}
            if statut == "valide":
                self.fonctionnalites[self.index_courant]["estimation"] = valeur
                self.fonctionnalites[self.index_courant]["statut"] = "Estimée"
                self.index_courant += 1
                self.tour = 1
            elif statut == "revote":
                self.tour += 1
            elif statut == "pause_cafe":
                # La fonctionnalité courante sera réestimée depuis le tour 1 à la reprise
                self.tour = 1
                self.en_pause = True

    # ------------------------------------------------------------------
    # Export final (US-06a)
    # ------------------------------------------------------------------
    def historique_de(self, id_fonctionnalite: str) -> List[Dict[str, Any]]:
        return [t for t in self.historique if t["fonctionnalite"] == id_fonctionnalite]

    def exporter_resultats(self) -> Dict[str, Any]:
        if not self.est_terminee():
            raise ValueError(
                "Export impossible : toutes les fonctionnalités ne sont pas encore estimées."
            )
        return {
            "type": TYPE_EXPORT,
            "projet": self.projet,
            "regle": self.regle,
            "mode": self.mode,
            "joueurs": list(self.joueurs),
            "fonctionnalités": copy.deepcopy(self.fonctionnalites),
            "historique": copy.deepcopy(self.historique),
        }

    def exporter_fichier(self, chemin: str) -> None:
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(self.exporter_resultats(), f, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------------
    # Sauvegarde café et reprise (US-06b)
    # ------------------------------------------------------------------
    def sauvegarder(self) -> Dict[str, Any]:
        if not self.joueurs or not self.fonctionnalites:
            raise ValueError("Rien à sauvegarder : la partie n'est pas configurée.")
        return {
            "type": TYPE_SAUVEGARDE,
            "projet": self.projet,
            "regle": self.regle,
            "mode": self.mode,
            "joueurs": list(self.joueurs),
            "index_courant": self.index_courant,
            "fonctionnalités": copy.deepcopy(self.fonctionnalites),
            "historique": copy.deepcopy(self.historique),
        }

    def sauvegarder_fichier(self, chemin: str) -> None:
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(self.sauvegarder(), f, ensure_ascii=False, indent=2)

    def reprendre_dict(self, data: Dict[str, Any]) -> None:
        if not isinstance(data, dict) or data.get("type") != TYPE_SAUVEGARDE:
            raise ValueError("Ce fichier n'est pas une sauvegarde CAPI valide.")
        for cle in ("projet", "regle", "joueurs", "index_courant", "fonctionnalités"):
            if cle not in data:
                raise ValueError(f"Sauvegarde incomplète : clé '{cle}' manquante.")
        self._verifier_fonctionnalites(data["fonctionnalités"])
        index = data["index_courant"]
        if not isinstance(index, int) or not 0 <= index <= len(data["fonctionnalités"]):
            raise ValueError("Sauvegarde invalide : 'index_courant' hors limites.")
        # configurer_partie vérifie les joueurs et la règle
        # Clé facultative « mode » : les anciennes sauvegardes sont en mode local
        self.configurer_partie(data["joueurs"], data["regle"], data.get("mode", "local"))
        self.projet = data["projet"]
        self.fonctionnalites = copy.deepcopy(data["fonctionnalités"])
        self.index_courant = index
        # Clé facultative : les sauvegardes faites avant l'historique restent valides
        historique = data.get("historique", [])
        if not isinstance(historique, list):
            raise ValueError("Sauvegarde invalide : 'historique' doit être une liste.")
        self.historique = copy.deepcopy(historique)

    def reprendre_fichier(self, chemin: str) -> None:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.reprendre_dict(data)
