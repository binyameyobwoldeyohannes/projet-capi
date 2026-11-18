from typing import List, Tuple, Optional, Callable

ORDRE_CARTES = {
    "0": 0.0,
    "1/2": 0.5,
    "1": 1.0,
    "2": 2.0,
    "3": 3.0,
    "5": 5.0,
    "8": 8.0,
    "13": 13.0,
    "20": 20.0,
    "40": 40.0,
    "100": 100.0,
}


def _regle_stricte(votes: List[str]) -> Tuple[str, Optional[str]]:
    if len(set(votes)) == 1 and votes[0] in ORDRE_CARTES:
        return ("valide", votes[0])
    return ("revote", None)


def _regle_mediane(votes: List[str]) -> Tuple[str, Optional[str]]:
    numeriques = [v for v in votes if v in ORDRE_CARTES]
    if not numeriques:
        return ("revote", None)
    tries = sorted(numeriques, key=lambda c: ORDRE_CARTES[c])
    # Pour un nombre pair, prend automatiquement la carte supérieure
    valeur_mediane = tries[len(tries) // 2]
    return ("valide", valeur_mediane)


REGLES: dict[str, Callable[[List[str]], Tuple[str, Optional[str]]]] = {
    "stricte": _regle_stricte,
    "mediane": _regle_mediane,
}


def evaluer_votes(votes: List[str], regle: str, tour: int) -> Tuple[str, Optional[str]]:
    # Si la liste de votes est vide, aucun consensus n'est possible : on relance un tour
    if not votes:
        return ("revote", None)

    # Si tous les joueurs votent la carte café, on déclenche la pause/sauvegarde
    if all(v == "cafe" for v in votes):
        return ("pause_cafe", "cafe")

    # Au premier tour, toutes les règles exigent l'unanimité
    if tour == 1:
        return _regle_stricte(votes)

    if regle not in REGLES:
        raise ValueError(f"Règle inconnue : {regle}")

    return REGLES[regle](votes)
