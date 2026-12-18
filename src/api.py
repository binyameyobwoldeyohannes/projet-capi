import secrets
import socket
from pathlib import Path
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.moteur import PartiePlanningPoker, CARTES_VALEURS
from src.regles import REGLES

# Chemins absolus : l'application fonctionne quel que soit le dossier de lancement
RACINE = Path(__file__).resolve().parent.parent
BACKLOG_EXEMPLE = RACINE / "exemples" / "backlog.json"
DOSSIER_SORTIES = RACINE / "sorties"
FICHIER_SAUVEGARDE = DOSSIER_SORTIES / "sauvegarde-cafe.json"
FICHIER_EXPORT = DOSSIER_SORTIES / "export-final.json"

app = FastAPI(title="CAPI Planning Poker")
partie = PartiePlanningPoker()

# Mode distant : un jeton secret par joueur connecté (pseudo -> jeton).
# Gardé dans l'API et pas dans le moteur : c'est une question de connexion, pas une règle du jeu.
jetons: Dict[str, str] = {}


class ConfigInput(BaseModel):
    joueurs: List[str]
    regle: str = "stricte"
    mode: str = "local"


class VoteInput(BaseModel):
    joueur: str
    carte: str
    jeton: Optional[str] = None


class RejoindreInput(BaseModel):
    joueur: str


def _erreur(e: Exception) -> HTTPException:
    return HTTPException(status_code=400, detail=str(e))


def _adresse_locale() -> str:
    # Adresse IP de la machine sur le réseau local (aucun paquet n'est envoyé)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


@app.get("/api/etat")
def obtenir_etat():
    return {
        "joueurs": partie.joueurs,
        "regle": partie.regle,
        "mode": partie.mode,
        "projet": partie.projet,
        "tour": partie.tour,
        "fonctionnalite_courante": partie.fonctionnalite_courante(),
        "fonctionnalites": partie.fonctionnalites,
        "nb_votes": len(partie.votes_courants),
        "ont_vote": partie.joueurs_ayant_vote(),
        "connectes": list(jetons),
        "dernier_resultat": partie.dernier_resultat,
        "cartes": CARTES_VALEURS,
        "en_pause": partie.en_pause,
        "terminee": partie.est_terminee(),
        "sauvegarde_disponible": FICHIER_SAUVEGARDE.exists(),
        "historique": partie.historique,
        "regles": list(REGLES),
    }


@app.get("/api/invitation")
def invitation(request: Request):
    port = request.url.port or 8000
    return {"lien": f"http://{_adresse_locale()}:{port}/?joueur"}


@app.post("/api/configurer")
def configurer(config: ConfigInput):
    try:
        partie.configurer_partie(config.joueurs, config.regle, config.mode)
        jetons.clear()
        return obtenir_etat()
    except ValueError as e:
        raise _erreur(e)


@app.post("/api/rejoindre")
def rejoindre(demande: RejoindreInput):
    if partie.mode != "distant":
        raise HTTPException(status_code=400, detail="La partie n'est pas en mode distant.")
    if demande.joueur not in partie.joueurs:
        raise HTTPException(status_code=404, detail=f"Aucun joueur « {demande.joueur} » dans cette partie.")
    if demande.joueur in jetons:
        raise HTTPException(status_code=409, detail=f"« {demande.joueur} » est déjà connecté sur un autre appareil.")
    jetons[demande.joueur] = secrets.token_urlsafe(16)
    return {"joueur": demande.joueur, "jeton": jetons[demande.joueur]}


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
    # En mode distant, seul l'appareil qui a rejoint sous ce pseudo peut voter pour lui
    if partie.mode == "distant" and jetons.get(vote.joueur) != vote.jeton:
        raise HTTPException(status_code=403, detail="Vote refusé : rejoignez la partie depuis votre appareil.")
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
        jetons.clear()
        return obtenir_etat()
    except ValueError as e:
        raise _erreur(e)


@app.post("/api/reprendre-derniere")
def reprendre_derniere():
    if not FICHIER_SAUVEGARDE.exists():
        raise HTTPException(status_code=404, detail="Aucune sauvegarde café trouvée.")
    try:
        # Les joueurs déjà connectés gardent leur jeton : ils n'ont pas à rejoindre de nouveau
        partie.reprendre_fichier(str(FICHIER_SAUVEGARDE))
        for joueur in list(jetons):
            if joueur not in partie.joueurs:
                del jetons[joueur]
        return obtenir_etat()
    except (ValueError, OSError) as e:
        raise _erreur(e)


@app.get("/", response_class=HTMLResponse)
def index():
    return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")
