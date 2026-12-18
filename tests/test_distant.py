import pytest
from fastapi.testclient import TestClient

import src.api as api
from src.moteur import PartiePlanningPoker

JOUEURS = ["Alice", "Bob", "Charlie"]


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Partie neuve et dossier de sortie temporaire pour chaque test
    monkeypatch.setattr(api, "partie", PartiePlanningPoker())
    monkeypatch.setattr(api, "DOSSIER_SORTIES", tmp_path)
    monkeypatch.setattr(api, "FICHIER_SAUVEGARDE", tmp_path / "sauvegarde-cafe.json")
    monkeypatch.setattr(api, "FICHIER_EXPORT", tmp_path / "export-final.json")
    api.jetons.clear()
    c = TestClient(api.app)
    c.post("/api/configurer", json={"joueurs": JOUEURS, "regle": "mediane", "mode": "distant"})
    c.post("/api/charger-exemple")
    return c


def rejoindre_tous(client):
    return {j: client.post("/api/rejoindre", json={"joueur": j}).json()["jeton"] for j in JOUEURS}


def voter(client, jetons, joueur, carte):
    return client.post("/api/voter", json={"joueur": joueur, "carte": carte, "jeton": jetons[joueur]})


def test_CA_11_1_un_pseudo_ne_peut_etre_pris_qu_une_fois(client):
    assert client.post("/api/rejoindre", json={"joueur": "Alice"}).status_code == 200
    assert client.post("/api/rejoindre", json={"joueur": "Alice"}).status_code == 409
    assert client.post("/api/rejoindre", json={"joueur": "Inconnu"}).status_code == 404


def test_CA_11_2_vote_refuse_sans_le_bon_jeton(client):
    jetons = rejoindre_tous(client)

    sans = client.post("/api/voter", json={"joueur": "Alice", "carte": "5"})
    usurpe = client.post("/api/voter", json={"joueur": "Alice", "carte": "5", "jeton": jetons["Bob"]})

    assert sans.status_code == 403
    assert usurpe.status_code == 403


def test_CA_11_3_votes_dans_n_importe_quel_ordre_et_secrets(client):
    jetons = rejoindre_tous(client)

    etat = voter(client, jetons, "Charlie", "5").json()

    assert etat["ont_vote"] == ["Charlie"]
    assert "5" not in str(etat["ont_vote"])  # seuls les noms sont publiés
    assert etat["dernier_resultat"] is None


def test_CA_11_4_un_joueur_peut_changer_d_avis_avant_la_revelation(client):
    jetons = rejoindre_tous(client)
    voter(client, jetons, "Alice", "3")
    voter(client, jetons, "Alice", "5")
    voter(client, jetons, "Bob", "5")

    etat = voter(client, jetons, "Charlie", "5").json()

    assert etat["dernier_resultat"]["statut"] == "valide"
    assert etat["dernier_resultat"]["votes"]["Alice"] == "5"


def test_CA_11_5_reprise_apres_cafe_garde_les_joueurs_connectes(client):
    jetons = rejoindre_tous(client)
    for j in JOUEURS:
        voter(client, jetons, j, "cafe")

    etat = client.post("/api/reprendre-derniere").json()

    assert etat["mode"] == "distant"
    assert etat["connectes"] == JOUEURS
    assert voter(client, jetons, "Alice", "8").status_code == 200


def test_CA_11_6_mode_local_sans_jeton(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "partie", PartiePlanningPoker())
    api.jetons.clear()
    c = TestClient(api.app)
    c.post("/api/configurer", json={"joueurs": ["Alice", "Bob"], "regle": "stricte"})
    c.post("/api/charger-exemple")

    assert c.post("/api/voter", json={"joueur": "Alice", "carte": "5"}).status_code == 200
    assert c.post("/api/rejoindre", json={"joueur": "Bob"}).status_code == 400


def test_CA_11_7_mode_invalide_refuse():
    with pytest.raises(ValueError):
        PartiePlanningPoker().configurer_partie(["Alice", "Bob"], "stricte", "satellite")


def test_CA_11_8_mode_conserve_dans_la_sauvegarde():
    p = PartiePlanningPoker()
    p.configurer_partie(["Alice", "Bob"], "stricte", "distant")
    p.charger_backlog_dict({"projet": "P", "fonctionnalités": [
        {"id": "F1", "titre": "t", "description": "d", "priorité": "Haute", "statut": "À faire"}]})

    nouvelle = PartiePlanningPoker()
    nouvelle.reprendre_dict(p.sauvegarder())

    assert nouvelle.mode == "distant"
