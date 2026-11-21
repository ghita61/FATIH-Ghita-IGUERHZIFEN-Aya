"""API FastAPI devant run_agent.

Lancer :  uvicorn src.api:app --reload      (depuis la racine du projet)
          ou  cd src  puis  uvicorn api:app --reload
Documentation interactive : http://127.0.0.1:8000/docs

GET /decisions?start=2024-11-04&end=2024-11-10[&min_surplus=0][&max_price=150]
"""
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI, HTTPException, Query

import agent

app = FastAPI(title="Smart Grid : décisions de stockage")


@app.get("/")
def accueil():
    return {"message": "Smart Grid API", "decisions": "/decisions?start=2024-11-04&end=2024-11-10", "docs": "/docs"}


@app.get("/decisions")
def decisions(
    start: str = Query(..., description="Date de début, ex. 2024-11-04 (entre 2024-10-01 et 2024-12-31)"),
    end: str = Query(..., description="Date de fin, ex. 2024-11-10"),
    min_surplus: float = Query(0.0, ge=0, description="Marge de sécurité (même unité que la production)"),
    max_price: Optional[float] = Query(None, ge=0, description="Au-dessus de ce prix (EUR/MWh), on ne stocke pas"),
):
    """Renvoie, pour chaque pas de 15 minutes, les prévisions, le réel et les décisions."""
    try:
        df = agent.run_agent(start, end, min_surplus=min_surplus, max_price=max_price)
    except ValueError as e:  # période invalide
        raise HTTPException(status_code=400, detail=str(e))
    if len(df) == 0:
        raise HTTPException(status_code=503, detail="Aucune prévision disponible (voir logs/agent.log)")

    out = df.reset_index()
    out = out.rename(columns={out.columns[0]: "timestamp"})
    out["timestamp"] = out["timestamp"].astype(str)
    n_stocker = int((out["decision"] == agent.STOCKER).sum())
    return {
        "start": start,
        "end": end,
        "n": len(out),
        "n_stocker": n_stocker,
        "part_stocker": n_stocker / len(out),
        "decisions": out.where(out.notna(), None).to_dict(orient="records"),
    }