import pytest

from src.regles import evaluer_votes


@pytest.mark.parametrize(
    "regle",
    ["moyenne", "majorite_absolue", "majorite_relative"],
)
def test_CA_07_1_premier_tour_exige_unanimite(regle):
    statut, valeur = evaluer_votes(["5", "5", "8"], regle, 1)

    assert statut == "revote"
    assert valeur is None


# --- Moyenne (US-07) ---------------------------------------------------------

def test_CA_07_2_moyenne_arrondie_a_la_carte_superieure():
    statut, valeur = evaluer_votes(["2", "3", "5", "8"], "moyenne", 2)

    assert statut == "valide"
    assert valeur == "5"  # moyenne 4,5


def test_CA_07_2_moyenne_tombant_sur_une_carte():
    statut, valeur = evaluer_votes(["3", "5", "13"], "moyenne", 2)

    assert statut == "valide"
    assert valeur == "8"  # moyenne 7, carte suivante 8


def test_CA_07_3_moyenne_ignore_les_cartes_speciales():
    statut, valeur = evaluer_votes(["1/2", "?", "cafe", "1/2"], "moyenne", 2)

    assert statut == "valide"
    assert valeur == "1/2"


def test_CA_07_3_moyenne_sans_carte_numerique():
    assert evaluer_votes(["?", "?", "cafe"], "moyenne", 2) == ("revote", None)


# --- Majorité absolue (US-08) ------------------------------------------------

def test_CA_08_1_majorite_absolue_atteinte():
    assert evaluer_votes(["5", "5", "5", "8", "13"], "majorite_absolue", 2) == ("valide", "5")


def test_CA_08_2_majorite_absolue_moitie_exacte_insuffisante():
    assert evaluer_votes(["5", "5", "8", "8"], "majorite_absolue", 2) == ("revote", None)


def test_CA_08_3_majorite_absolue_les_point_interrogation_comptent():
    # 2 votes sur 4 pour la carte 5 : pas plus de la moitié
    assert evaluer_votes(["5", "5", "?", "?"], "majorite_absolue", 2) == ("revote", None)


# --- Majorité relative (US-09) -----------------------------------------------

def test_CA_09_1_majorite_relative_carte_la_plus_jouee():
    assert evaluer_votes(["3", "5", "5", "8"], "majorite_relative", 2) == ("valide", "5")


def test_CA_09_2_majorite_relative_egalite_revote():
    assert evaluer_votes(["3", "3", "5", "5"], "majorite_relative", 2) == ("revote", None)


def test_CA_09_3_majorite_relative_ignore_les_cartes_speciales():
    assert evaluer_votes(["8", "?", "?", "?"], "majorite_relative", 2) == ("valide", "8")


def test_cafe_unanime_prioritaire_sur_toutes_les_regles():
    for regle in ["moyenne", "majorite_absolue", "majorite_relative"]:
        assert evaluer_votes(["cafe", "cafe"], regle, 3) == ("pause_cafe", "cafe")
