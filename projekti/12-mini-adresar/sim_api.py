"""
Simulirani vanjski API — čita podatke iz lokalnog JSON fajla.
Pedagoški: isti HTTP pattern kao Open-Meteo u dan4-prognoza.
"""

from fastapi import APIRouter, HTTPException

# Ovdje učitavamo drugi lokalni fajl 'data_store.py' koji se nalazi u istom folderu.
# Iz njega direktno čupamo (importujemo) samo dvije funkcije koje nam trebaju za rad.
from data_store import find_person, list_people

# Ovdje definišemo naš "Simulirani API" router. 
# Zamišljamo da je ovo kod nekog potpuno drugog servera na internetu, ali
# ga radi lakšeg vježbanja stavljamo u naš projekat.
router = APIRouter(prefix="/sim-api", tags=["sim-api"])


@router.get("/zdravlje")
async def zdravlje():
    """Health check za dijagnostiku sim-API-ja."""
    return {"status": "ok", "servis": "mini-adresar-sim-api"}


@router.get("/osobe")
async def osobe():
    """Lista svih osoba u adresaru."""
    return list_people()


@router.get("/osoba/{query}")
async def osoba(query: str):
    """Pretraga osobe po imenu."""
    # Kad AI alat (preko httpx) pošalje HTTP GET zahtjev na /sim-api/osoba/Emin,
    # FastAPI proslijedi taj zahtjev u ovu funkciju!
    rezultat = find_person(query)
    if not rezultat.get("pronadjen"):
        raise HTTPException(status_code=404, detail=rezultat)
    return rezultat
