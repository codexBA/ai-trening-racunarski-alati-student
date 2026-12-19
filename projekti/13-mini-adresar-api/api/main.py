"""
Adresar REST API — čita podatke iz lokalnog JSON fajla.
Zaseban servis na portu 8020; agent ga poziva preko HTTP-a (kao Open-Meteo u dan4-prognoza).

Pokretanje:
    uvicorn main:app --reload --port 8020
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from data_store import find_person, list_people

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

# CORS — agent UI (port 8021) može direktno testirati API iz browsera
_agent_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:8021,http://127.0.0.1:8021",
).split(",")

app = FastAPI(
    title="Mini Adresar API",
    description="REST servis za pretragu osoba iz JSON adresara",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _agent_origins if o.strip()],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/zdravlje")
async def zdravlje():
    """Health check za dijagnostiku adresar API-ja."""
    return {"status": "ok", "servis": "mini-adresar-api"}


@app.get("/osobe")
async def osobe():
    """Lista svih osoba u adresaru."""
    return list_people()


@app.get("/osoba/{query}")
async def osoba(query: str):
    """Pretraga osobe po imenu."""
    # Kad AI alat (preko httpx) pošalje HTTP GET zahtjev na /osoba/Emin,
    # FastAPI proslijedi taj zahtjev u ovu funkciju!
    rezultat = find_person(query)
    if not rezultat.get("pronadjen"):
        raise HTTPException(status_code=404, detail=rezultat)
    return rezultat
