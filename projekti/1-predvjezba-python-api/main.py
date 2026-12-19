"""
Predvjezba: jednostavan Python API (biljeske u memoriji).

Pokretanje (iz ovog foldera, uz aktiviran .venv):
    python -m uvicorn main:app --reload --port 8090

Swagger:  http://127.0.0.1:8090/docs
HTTPie:   http GET http://127.0.0.1:8090/api/podesavanja

Biblioteke u ovom fajlu:
    fastapi       — definise API (rute). Ovo nije ugradeno u Python.
    pydantic      — provjera JSON tijela. Stize uz fastapi.
    python-dotenv — cita fajl .env i puni environment varijable procesa.
    uvicorn       — server. Uvozi se samo kad fajl pokrenete direktno
                    (python main.py). Inace ga zovete iz terminala.

Ime fajla main.py je nas dogovor. Python nema obaveznu funkciju main.
"""

# import uvede tudje ime u ovaj fajl. Bez toga Python ne zna sta je FastAPI.
# os dolazi uz Python. fastapi, dotenv i pydantic su paketi iz requirements.txt.
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Fajl .env (ako postoji u ovom folderu) postaje environment procesa.
# os.getenv cita taj environment. Drugi argument je vrijednost ako varijable nema.
load_dotenv()

app_title = os.getenv("APP_NASLOV", "Predvjezba — Python API")
welcome_message = os.getenv("POCETNA_PORUKA", "API radi")
port = int(os.getenv("PORT", "8090"))

# KORAK 1: Aplikacija. title se vidi na vrhu Swagger stranice.
app = FastAPI(
    title=app_title,
    description="Jednostavan API biljeski. Biblioteka je FastAPI, modul se zove main.",
    version="1.0.0",
)


# KORAK 2: Oblik tijela za POST. Polja su rijeci koje klijent salje u JSON-u.
class NoteCreate(BaseModel):
    naslov: str = Field(min_length=1, examples=["Cas"])
    tekst: str = Field(min_length=1, examples=["API radi"])


# KORAK 3: Odgovor ima isti sadrzaj plus id koji dodjeljuje server.
class Note(NoteCreate):
    id: int


# KORAK 4: Memorija. Nije baza — nestaje restartom procesa.
notes: list[Note] = [
    Note(id=1, naslov="Prva bilješka", tekst="Dobrodošli u API"),
]
next_id = 2


# Endpoint: @app.get mora stajati odmah iznad funkcije.
# Putanja "/" je adresa. Ime funkcije home klijent ne kuca.
# Uvicorn pozove home() tek kad stigne GET na tu putanju.
@app.get("/")
def home():
    """Kratka provjera. poruka dolazi iz varijable POCETNA_PORUKA."""
    return {
        "poruka": welcome_message,
        "dokumentacija": "/docs",
        "biblioteka": "fastapi",
        "modul": __name__,
    }


@app.get("/api/podesavanja")
def settings():
    """Vrijednosti procitane iz environmenta u trenutku pokretanja."""
    return {
        "app_naslov": app_title,
        "pocetna_poruka": welcome_message,
        "port": port,
    }


# Drugi endpoint je isti kalup: novi @app.get, nova funkcija, novi return.
@app.get("/api/zdravlje")
def health():
    """Status servisa. Ne cita listu biljeski."""
    return {"status": "ok"}


@app.get("/api/biljeske")
def list_notes():
    """Sve biljeske koje su trenutno u memoriji."""
    return notes


@app.get("/api/biljeske/{note_id}")
def get_note(note_id: int):
    """Jedna biljeska. Ako id ne postoji, odgovor je 404."""
    for note in notes:
        if note.id == note_id:
            return note
    raise HTTPException(status_code=404, detail="Bilješka nije pronađena")


@app.post("/api/biljeske", status_code=201)
def create_note(payload: NoteCreate):
    """Nova biljeska. FastAPI odbija tijelo bez naslov ili tekst (status 422)."""
    global next_id
    note = Note(id=next_id, naslov=payload.naslov, tekst=payload.tekst)
    next_id += 1
    notes.append(note)
    return note


# Ovaj blok NIJE funkcija main(). Python ga izvrsi samo kad vi pokrenete
# fajl: python main.py. Tada je __name__ jednak "__main__".
# Kad server krene naredbom `uvicorn main:app`, uvicorn uveze modul,
# __name__ je "main", i ovaj blok se preskoci.
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=port, reload=True)
