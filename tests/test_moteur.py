import copy
import json

import pytest

from src.moteur import PartiePlanningPoker

BACKLOG = {
    "projet": "Projet test",
    "fonctionnalités": [
        {"id": "F1", "titre": "Première", "description": "d1", "priorité": "Haute", "statut": "À faire"},
        {"id": "F2", "titre": "Deuxième", "description": "d2", "priorité": "Basse", "statut": "À faire"},
    ],
}


@pytest.fixture
def partie():
    p = PartiePlanningPoker()
    p.configurer_partie(["Alice", "Bob"], "mediane")
    p.charger_backlog_dict(BACKLOG)
    return p


def voter_tous(partie, carte):
    for joueur in partie.joueurs:
        partie.enregistrer_vote(joueur, carte)


def test_CA_06_2_pause_cafe_bloque_les_votes(partie):
    voter_tous(partie, "cafe")

    assert partie.en_pause is True
    assert partie.votes_courants == {}
    assert partie.index_courant == 0
    with pytest.raises(ValueError):
        partie.enregistrer_vote("Alice", "5")


def test_CA_06_3_aller_retour_sauvegarde(partie):
    voter_tous(partie, "5")
    voter_tous(partie, "cafe")

    sauvegarde = partie.sauvegarder()
    nouvelle = PartiePlanningPoker()
    nouvelle.reprendre_dict(sauvegarde)

    assert nouvelle.joueurs == ["Alice", "Bob"]
    assert nouvelle.regle == "mediane"
    assert nouvelle.index_courant == 1
    assert nouvelle.fonctionnalites[0]["estimation"] == "5"
    assert nouvelle.fonctionnalite_courante()["id"] == "F2"
    assert nouvelle.tour == 1
    assert nouvelle.en_pause is False


def test_CA_06_3_aller_retour_sauvegarde_fichier(partie, tmp_path):
    voter_tous(partie, "5")
    voter_tous(partie, "cafe")
    chemin = tmp_path / "sauvegarde.json"

    partie.sauvegarder_fichier(str(chemin))
    nouvelle = PartiePlanningPoker()
    nouvelle.reprendre_fichier(str(chemin))

    assert nouvelle.sauvegarder() == partie.sauvegarder()
    assert json.loads(chemin.read_text(encoding="utf-8"))["regle"] == "mediane"


def test_CA_06_3_partie_reprise_peut_continuer(partie):
    voter_tous(partie, "cafe")
    nouvelle = PartiePlanningPoker()
    nouvelle.reprendre_dict(partie.sauvegarder())

    voter_tous(nouvelle, "3")

    assert nouvelle.fonctionnalites[0]["estimation"] == "3"
    assert nouvelle.index_courant == 1


@pytest.mark.parametrize(
    "modification",
    [
        lambda d: d.pop("type"),
        lambda d: d.update(type="autre_chose"),
        lambda d: d.pop("regle"),
        lambda d: d.update(regle="inconnue"),
        lambda d: d.update(index_courant=99),
        lambda d: d.update(joueurs=["Seul"]),
        lambda d: d.update({"fonctionnalités": []}),
    ],
    ids=["sans_type", "mauvais_type", "sans_regle", "regle_inconnue",
         "index_hors_limites", "un_seul_joueur", "backlog_vide"],
)
def test_CA_06_4_sauvegarde_invalide_refusee(partie, modification):
    sauvegarde = partie.sauvegarder()
    modification(sauvegarde)

    with pytest.raises(ValueError):
        PartiePlanningPoker().reprendre_dict(sauvegarde)


def test_CA_06_4_backlog_donne_comme_sauvegarde_refuse():
    with pytest.raises(ValueError):
        PartiePlanningPoker().reprendre_dict(BACKLOG)


def test_CA_06_5_export_final_contient_regle_et_estimations(partie):
    voter_tous(partie, "5")
    voter_tous(partie, "8")

    export = partie.exporter_resultats()

    assert export["regle"] == "mediane"
    assert export["projet"] == "Projet test"
    assert [f["estimation"] for f in export["fonctionnalités"]] == ["5", "8"]


def test_CA_06_6_export_refuse_avant_la_fin(partie):
    voter_tous(partie, "5")

    with pytest.raises(ValueError):
        partie.exporter_resultats()


def test_CA_01_backlog_original_non_modifie():
    original = copy.deepcopy(BACKLOG)
    p = PartiePlanningPoker()
    p.configurer_partie(["Alice", "Bob"], "stricte")
    p.charger_backlog_dict(BACKLOG)

    voter_tous(p, "5")

    assert BACKLOG == original


# --- Historique des tours (US-10) --------------------------------------------

def test_CA_10_1_historique_garde_chaque_tour(partie):
    partie.enregistrer_vote("Alice", "3")
    partie.enregistrer_vote("Bob", "8")
    voter_tous(partie, "5")

    tours = partie.historique_de("F1")

    assert [t["tour_evalue"] for t in tours] == [1, 2]
    assert tours[0]["statut"] == "revote"
    assert tours[0]["votes"] == {"Alice": "3", "Bob": "8"}
    assert tours[1]["valeur"] == "5"


def test_CA_10_2_historique_dans_export_et_sauvegarde(partie):
    voter_tous(partie, "5")
    voter_tous(partie, "cafe")

    nouvelle = PartiePlanningPoker()
    nouvelle.reprendre_dict(partie.sauvegarder())
    voter_tous(nouvelle, "8")

    export = nouvelle.exporter_resultats()
    assert [t["fonctionnalite"] for t in export["historique"]] == ["F1", "F2", "F2"]
    assert [t["statut"] for t in export["historique"]] == ["valide", "pause_cafe", "valide"]


def test_CA_10_3_ancienne_sauvegarde_sans_historique_acceptee(partie):
    sauvegarde = partie.sauvegarder()
    del sauvegarde["historique"]

    nouvelle = PartiePlanningPoker()
    nouvelle.reprendre_dict(sauvegarde)

    assert nouvelle.historique == []


@pytest.mark.parametrize("regle", ["moyenne", "majorite_absolue", "majorite_relative"])
def test_CA_07_regles_bonus_acceptees_a_la_configuration(regle):
    p = PartiePlanningPoker()
    p.configurer_partie(["Alice", "Bob"], regle)

    assert p.regle == regle
