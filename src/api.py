from pathlib import Path
from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.moteur import PartiePlanningPoker, CARTES_VALEURS

# l'application fonctionne quel que soit le dossier de lancement
RACINE = Path(__file__).resolve().parent.parent
BACKLOG_EXEMPLE = RACINE / "exemples" / "backlog.json"
DOSSIER_SORTIES = RACINE / "sorties"
FICHIER_SAUVEGARDE = DOSSIER_SORTIES / "sauvegarde-cafe.json"
FICHIER_EXPORT = DOSSIER_SORTIES / "export-final.json"

app = FastAPI(title="CAPI Planning Poker")
partie = PartiePlanningPoker()


class ConfigInput(BaseModel):
    joueurs: List[str]
    regle: str = "stricte"


class VoteInput(BaseModel):
    joueur: str
    carte: str


def _erreur(e: Exception) -> HTTPException:
    return HTTPException(status_code=400, detail=str(e))


@app.get("/api/etat")
def obtenir_etat():
    return {
        "joueurs": partie.joueurs,
        "regle": partie.regle,
        "projet": partie.projet,
        "tour": partie.tour,
        "fonctionnalite_courante": partie.fonctionnalite_courante(),
        "fonctionnalites": partie.fonctionnalites,
        "nb_votes": len(partie.votes_courants),
        "dernier_resultat": partie.dernier_resultat,
        "cartes": CARTES_VALEURS,
        "en_pause": partie.en_pause,
        "terminee": partie.est_terminee(),
        "sauvegarde_disponible": FICHIER_SAUVEGARDE.exists(),
    }


@app.post("/api/configurer")
def configurer(config: ConfigInput):
    try:
        partie.configurer_partie(config.joueurs, config.regle)
        return obtenir_etat()
    except ValueError as e:
        raise _erreur(e)


@app.post("/api/charger-exemple")
def charger_exemple():
    try:
        partie.charger_backlog_fichier(str(BACKLOG_EXEMPLE))
        return obtenir_etat()
    except (ValueError, OSError) as e:
        raise _erreur(e)


@app.post("/api/charger-json")
def charger_json(data: Dict[str, Any]):
    try:
        partie.charger_backlog_dict(data)
        return obtenir_etat()
    except ValueError as e:
        raise _erreur(e)


@app.post("/api/voter")
def voter(vote: VoteInput):
    try:
        partie.enregistrer_vote(vote.joueur, vote.carte)
        # Carte café unanime : sauvegarde automatique de l'avancement
        if partie.en_pause:
            DOSSIER_SORTIES.mkdir(exist_ok=True)
            partie.sauvegarder_fichier(str(FICHIER_SAUVEGARDE))
        # Fin du backlog : export automatique des résultats
        elif partie.est_terminee():
            DOSSIER_SORTIES.mkdir(exist_ok=True)
            partie.exporter_fichier(str(FICHIER_EXPORT))
        return obtenir_etat()
    except ValueError as e:
        raise _erreur(e)


@app.get("/api/export")
def exporter():
    try:
        return partie.exporter_resultats()
    except ValueError as e:
        raise _erreur(e)


@app.get("/api/sauvegarde")
def telecharger_sauvegarde():
    try:
        return partie.sauvegarder()
    except ValueError as e:
        raise _erreur(e)


@app.post("/api/reprendre")
def reprendre(data: Dict[str, Any]):
    try:
        partie.reprendre_dict(data)
        return obtenir_etat()
    except ValueError as e:
        raise _erreur(e)


@app.post("/api/reprendre-derniere")
def reprendre_derniere():
    if not FICHIER_SAUVEGARDE.exists():
        raise HTTPException(status_code=404, detail="Aucune sauvegarde café trouvée.")
    try:
        partie.reprendre_fichier(str(FICHIER_SAUVEGARDE))
        return obtenir_etat()
    except (ValueError, OSError) as e:
        raise _erreur(e)


@app.get("/", response_class=HTMLResponse)
def index():
    return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")
