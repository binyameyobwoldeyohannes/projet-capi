from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Any
from pathlib import Path
from src.moteur import PartiePlanningPoker, CARTES_VALEURS

app = FastAPI(title="CAPI Planning Poker")
partie = PartiePlanningPoker()

class ConfigInput(BaseModel):
    joueurs: List[str]
    regle: str = "stricte"

class VoteInput(BaseModel):
    joueur: str
    carte: str

@app.get("/api/etat")
def obtenir_etat():
    tous_votes = partie.tous_ont_vote()
    return {
        "joueurs": partie.joueurs,
        "regle": partie.regle,
        "projet": partie.projet,
        "fonctionnalite_courante": partie.fonctionnalite_courante(),
        "nb_votes": len(partie.votes_courants),
        "tous_ont_vote": tous_votes,
        "votes_reveles": partie.votes_courants if tous_votes else None,
        "cartes": CARTES_VALEURS,
    }

@app.post("/api/configurer")
def configurer(config: ConfigInput):
    try:
        partie.configurer_partie(config.joueurs, config.regle)
        return obtenir_etat()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/charger-exemple")
def charger_exemple():
    try:
        partie.charger_backlog_fichier("exemples/backlog.json")
        return obtenir_etat()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/charger-json")
def charger_json(data: Dict[str, Any]):
    try:
        partie.charger_backlog_dict(data)
        return obtenir_etat()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/voter")
def voter(vote: VoteInput):
    try:
        partie.enregistrer_vote(vote.joueur, vote.carte)
        return obtenir_etat()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/", response_class=HTMLResponse)
def index():
    html_path = Path(__file__).parent / "index.html"
    return html_path.read_text(encoding="utf-8")