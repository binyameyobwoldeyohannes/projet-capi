from typing import List, Dict, Any

CARTES_VALEURS = ["0", "1/2", "1", "2", "3", "5", "8", "13", "20", "40", "100", "?", "cafe"]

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
            raise ValueError("Une partie nécessite au moins 2 joueurs avec un pseudo valide.")
        if regle not in ("stricte", "mediane"):
            raise ValueError("Règle invalide : choisissez 'stricte' ou 'mediane'.")
        self.joueurs = noms_nettoyes
        self.regle = regle
        self.votes_courants = {}