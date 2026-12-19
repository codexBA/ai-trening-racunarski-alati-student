# Predvježba — jednostavan Python API

Uvod prije AI poglavlja: student napiše mali FastAPI servis, otvori Swagger i pozove rute alatom HTTPie.

Nema LLM-a, baze ni web stranice. Bilješke stoje u listi u memoriji i nestaju kad se server ugasi.

API piše biblioteka **FastAPI** (`from fastapi import FastAPI` u `main.py`). **Uvicorn** je server koji taj objekat drži na portu. **python-dotenv** učita `.env`. Ime fajla `main.py` je dogovor: u naredbi `main:app` riječ `main` je taj fajl, a `app` je varijabla `app = FastAPI(...)`. Python nema obaveznu funkciju `main`.

**Port:** 8090  
**Pun vodič:** [uputstvo.html](uputstvo.html)

## Pokretanje

Iz ovog foldera, u PowerShellu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8090
```

Za prvi, minimalni primjer bez POST rute pokrenite:

```powershell
python main_first.py
```

Zatim otvorite Swagger na http://127.0.0.1:8090/docs i u njemu
izvršite `GET /health`.

`.env` drži `APP_NASLOV`, `POCETNA_PORUKA` i `PORT`. Ako fajla nema, kod koristi iste podrazumijevane vrijednosti. Poslije izmjene `.env` server se mora ponovo pokrenuti.

- Swagger: http://127.0.0.1:8090/docs
- HTTPie (drugi terminal, isti aktivirani venv): `http GET http://127.0.0.1:8090/api/podesavanja`

## Rute

| Metoda | Putanja | Šta radi |
|--------|---------|----------|
| GET | `/` | Poruka iz `POCETNA_PORUKA`, plus ime biblioteke i modula |
| GET | `/api/podesavanja` | Vrijednosti pročitane iz environmenta |
| GET | `/api/zdravlje` | `{"status": "ok"}` |
| GET | `/api/biljeske` | Lista bilješki |
| GET | `/api/biljeske/{id}` | Jedna bilješka ili 404 |
| POST | `/api/biljeske` | Nova bilješka, status 201 |
