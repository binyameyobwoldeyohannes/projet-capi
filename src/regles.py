from typing import List, Tuple, Optional


def evaluer_votes(votes: List[str], regle: str, tour: int) -> Tuple[str, Optional[str]]:
    """
    Évalue les votes d'un tour de planning poker.
    Retourne un tuple (statut, valeur_retenue) où statut vaut :
    - 'valide' (avec la carte retenue en str)
    - 'revote' (avec None)
    - 'pause_cafe' (avec 'cafe')
    """
    raise NotImplementedError("Le moteur de règles n'est pas encore implémenté.")
