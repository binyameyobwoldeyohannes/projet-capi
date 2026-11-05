import json
from typing import List, Dict, Any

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


class PartiePlanningPoker:
    def __init__(self):
        self.joueurs: List[str] = []
        self.regle: str = "stricte"
        self.projet: str = ""
        self.fonctionnalites: List[Dict[str, Any]] = []
        self.index_courant: int = 0
        self.votes_courants: Dict[str, str] = {}

    def configurer_partie(self, joueurs: List[str], regle: str = "stricte") -> None:
        noms_nettoyes = [j.strip() for j in joueurs if j.strip()]
        if len(noms_nettoyes) < 2:
            raise ValueError(
                "Une partie nécessite au moins 2 joueurs avec un pseudo valide."
            )
        if regle not in ("stricte", "mediane"):
            raise ValueError("Règle invalide : choisissez 'stricte' ou 'mediane'.")
        self.joueurs = noms_nettoyes
        self.regle = regle
        self.votes_courants = {}

    def charger_backlog_dict(self, data: Dict[str, Any]) -> None:
        if (
            not isinstance(data, dict)
            or "projet" not in data
            or "fonctionnalités" not in data
        ):
            raise ValueError(
                "Structure JSON invalide : clés 'projet' et 'fonctionnalités' requises."
            )
        liste_f = data["fonctionnalités"]
        if not isinstance(liste_f, list) or len(liste_f) == 0:
            raise ValueError(
                "La liste 'fonctionnalités' doit contenir au moins un élément."
            )
        for f in liste_f:
            if not isinstance(f, dict) or not all(k in f for k in CHAMPS_REQUIS):
                raise ValueError(
                    "Chaque fonctionnalité doit contenir : 'id', 'titre', 'description', 'priorité' et 'statut'."
                )
        self.projet = data["projet"]
        self.fonctionnalites = liste_f
        self.index_courant = 0
        self.votes_courants = {}

    def charger_backlog_fichier(self, chemin: str) -> None:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.charger_backlog_dict(data)

    def fonctionnalite_courante(self) -> Dict[str, Any] | None:
        if 0 <= self.index_courant < len(self.fonctionnalites):
            return self.fonctionnalites[self.index_courant]
        return None

    def enregistrer_vote(self, joueur: str, carte: str) -> None:
        if joueur not in self.joueurs:
            raise ValueError(f"Joueur inconnu : {joueur}")
        if carte not in CARTES_VALEURS:
            raise ValueError(f"Carte invalide : {carte}")
        self.votes_courants[joueur] = carte

    def tous_ont_vote(self) -> bool:
        return len(self.joueurs) > 0 and len(self.votes_courants) == len(self.joueurs)
