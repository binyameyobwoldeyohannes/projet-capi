from collections import Counter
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
    """Applique la règle stricte : la fonctionnalité est validée si tous les joueurs ont posé la même carte numérique.

    Args:
        votes: les cartes jouées, une par joueur (ex. ``["5", "5", "5"]``).

    Returns:
        ``("valide", carte)`` si tous les votes sont identiques et numériques,
        sinon ``("revote", None)``. Une unanimité sur « ? » n'est donc pas validée.

    Table de décision (``rendus/R2.md``) : lignes 1 à 4 ; aussi utilisée pour le
    premier tour de toutes les règles (CA-04.1).
    """
    if len(set(votes)) == 1 and votes[0] in ORDRE_CARTES:
        return ("valide", votes[0])
    return ("revote", None)


def _regle_mediane(votes: List[str]) -> Tuple[str, Optional[str]]:
    """Applique la règle de la médiane (à partir du deuxième tour).

    Les cartes non numériques (« ? », café isolé) sont ignorées. Avec un nombre
    pair de cartes numériques, on retient la carte supérieure des deux valeurs
    centrales, pour que l'estimation reste une carte du paquet (ADR-02).

    Args:
        votes: les cartes jouées, une par joueur.

    Returns:
        ``("valide", carte_mediane)``, ou ``("revote", None)`` si aucune carte
        numérique n'a été posée.

    Table de décision : ligne 5 (impair), ligne 6 (pair avec « ? » : 2, 3, 5, 8
    donne 5), ligne 7 (que des « ? » : revote).
    """
    numeriques = [v for v in votes if v in ORDRE_CARTES]
    if not numeriques:
        return ("revote", None)
    tries = sorted(numeriques, key=lambda c: ORDRE_CARTES[c])
    # Pour un nombre pair, prend automatiquement la carte supérieure
    valeur_mediane = tries[len(tries) // 2]
    return ("valide", valeur_mediane)


def _cartes_numeriques(votes: List[str]) -> List[str]:
    """Renvoie les votes qui sont des cartes numériques (sans « ? » ni café)."""
    return [v for v in votes if v in ORDRE_CARTES]


def _regle_moyenne(votes: List[str]) -> Tuple[str, Optional[str]]:
    """Applique la règle de la moyenne (à partir du deuxième tour).

    On fait la moyenne des cartes numériques (« ? » et café isolé ignorés), puis
    on retient la plus petite carte du paquet supérieure ou égale à cette
    moyenne, pour rester dans le paquet comme pour la médiane (ADR-02).

    Args:
        votes: les cartes jouées, une par joueur.

    Returns:
        ``("valide", carte)``, ou ``("revote", None)`` si aucune carte numérique
        n'a été posée. Exemple : 2, 3, 5, 8 donne une moyenne de 4,5 donc 5.
    """
    numeriques = _cartes_numeriques(votes)
    if not numeriques:
        return ("revote", None)
    moyenne = sum(ORDRE_CARTES[c] for c in numeriques) / len(numeriques)
    for carte, valeur in ORDRE_CARTES.items():
        if valeur >= moyenne:
            return ("valide", carte)
    return ("valide", "100")


def _regle_majorite_absolue(votes: List[str]) -> Tuple[str, Optional[str]]:
    """Applique la majorité absolue (à partir du deuxième tour).

    Une carte numérique est retenue si elle a été posée par strictement plus de
    la moitié des joueurs. Les « ? » et cafés comptent dans le nombre de
    joueurs : ils ne peuvent pas faire gagner une carte, mais ils l'empêchent
    d'avoir la majorité.

    Args:
        votes: les cartes jouées, une par joueur.

    Returns:
        ``("valide", carte)`` si une carte dépasse la moitié des votes, sinon
        ``("revote", None)``. Exemple : 5, 5, 5, 8, 13 donne 5 ; 5, 5, 8, 8 donne un revote.
    """
    numeriques = _cartes_numeriques(votes)
    if not numeriques:
        return ("revote", None)
    carte, nombre = Counter(numeriques).most_common(1)[0]
    if nombre > len(votes) / 2:
        return ("valide", carte)
    return ("revote", None)


def _regle_majorite_relative(votes: List[str]) -> Tuple[str, Optional[str]]:
    """Applique la majorité relative (à partir du deuxième tour).

    On retient la carte numérique la plus jouée. En cas d'égalité entre
    plusieurs cartes en tête, on relance un tour : on préfère une discussion de
    plus à un choix arbitraire (ADR-02).

    Args:
        votes: les cartes jouées, une par joueur.

    Returns:
        ``("valide", carte)`` s'il y a une seule carte en tête, sinon
        ``("revote", None)``. Exemple : 3, 5, 5, 8 donne 5 ; 3, 3, 5, 5 donne un revote.
    """
    numeriques = _cartes_numeriques(votes)
    if not numeriques:
        return ("revote", None)
    classement = Counter(numeriques).most_common()
    if len(classement) > 1 and classement[0][1] == classement[1][1]:
        return ("revote", None)
    return ("valide", classement[0][0])


REGLES: dict[str, Callable[[List[str]], Tuple[str, Optional[str]]]] = {
    "stricte": _regle_stricte,
    "mediane": _regle_mediane,
    "moyenne": _regle_moyenne,
    "majorite_absolue": _regle_majorite_absolue,
    "majorite_relative": _regle_majorite_relative,
}


def evaluer_votes(votes: List[str], regle: str, tour: int) -> Tuple[str, Optional[str]]:
    """Évalue les votes d'un tour et dit si la fonctionnalité est validée.

    Ordre des vérifications : aucun vote donne un revote ; un café unanime
    déclenche la pause ; au tour 1, l'unanimité est exigée quelle que soit la
    règle ; ensuite, la règle choisie s'applique.

    Args:
        votes: les cartes jouées, une par joueur.
        regle: une clé du dictionnaire ``REGLES`` (``"stricte"``, ``"mediane"``,
            ``"moyenne"``, ``"majorite_absolue"``, ``"majorite_relative"``).
        tour: numéro du tour pour la fonctionnalité courante, à partir de 1.

    Returns:
        Un couple ``(statut, valeur)`` avec ``statut`` parmi ``"valide"``,
        ``"revote"`` et ``"pause_cafe"``.

    Raises:
        ValueError: si la règle est inconnue (à partir du tour 2).

    Table de décision : ligne 4 (tour 1 en médiane : revote), ligne 8 (café
    unanime : ``("pause_cafe", "cafe")``).
    """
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
