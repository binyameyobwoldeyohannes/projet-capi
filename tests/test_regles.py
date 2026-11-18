from src.regles import evaluer_votes


def test_CA_03_2_stricte_tour1_unanimite():
    votes = ["5", "5", "5", "5", "5"]
    regle = "stricte"
    tour = 1

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "valide"
    assert valeur == "5"


def test_CA_03_1_stricte_tour1_desaccord():
    votes = ["3", "5", "5", "5", "8"]
    regle = "stricte"
    tour = 1

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "revote"
    assert valeur is None


def test_CA_03_3_stricte_tour2_unanimite():
    votes = ["5", "5", "5", "5", "5"]
    regle = "stricte"
    tour = 2

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "valide"
    assert valeur == "5"


def test_CA_04_1_mediane_tour1_exige_unanimite():
    votes = ["3", "5", "5", "5", "8"]
    regle = "mediane"
    tour = 1

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "revote"
    assert valeur is None


def test_CA_05_2_mediane_tour2_impair():
    votes = ["2", "3", "5", "8", "13"]
    regle = "mediane"
    tour = 2

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "valide"
    assert valeur == "5"


def test_CA_05_1_mediane_tour2_pair_avec_point_interrogation():
    votes = ["2", "3", "5", "8", "?"]
    regle = "mediane"
    tour = 2

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "valide"
    assert valeur == "5"


def test_CA_05_3_mediane_tour2_uniquement_inconnu():
    votes = ["?", "?", "?", "?", "?"]
    regle = "mediane"
    tour = 2

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "revote"
    assert valeur is None


def test_CA_06_1_unanimite_carte_cafe():
    votes = ["cafe", "cafe", "cafe", "cafe", "cafe"]
    regle = "stricte"
    tour = 1

    statut, valeur = evaluer_votes(votes, regle, tour)

    assert statut == "pause_cafe"
    assert valeur == "cafe"
