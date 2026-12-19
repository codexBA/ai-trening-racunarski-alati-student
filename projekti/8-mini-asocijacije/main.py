"""
Mini-projekat: AI Asocijacije
Svrha: AI generira table za igru "Asocijacije" (popularna balkanska TV igra).
       4 grupe po 4 nagovještaja, svaka grupa ima odgovor, svi odgovori vode do konačnog rješenja.
       Sve vezano za Bosnu i Hercegovinu.

Pokretanje:
    uvicorn main:app --reload --port 8015
"""

import json
import random

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

app = FastAPI(
    title="Mini-projekat — AI Asocijacije",
    description="AI generira table za igru Asocijacije — popularna balkanska TV igra",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")


# ---------------------------------------------------------------------------
# LLM klijent — isti pattern kao u ostalim projektima
# ---------------------------------------------------------------------------

def get_llm_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and api_key != "sk-vas-kljuc-ovdje":
        return AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1"), "deepseek-chat"

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    return AsyncOpenAI(api_key="ollama", base_url=f"{ollama_url}/v1"), model


# ---------------------------------------------------------------------------
# Pydantic modeli
# ---------------------------------------------------------------------------

class NovaIgraRequest(BaseModel):
    tema: str = "mijesano"


class OtkrijRequest(BaseModel):
    igra_id: int
    grupa: str
    pozicija: int


class PogodiGrupuRequest(BaseModel):
    igra_id: int
    grupa: str
    odgovor: str


class PogodiKonacnoRequest(BaseModel):
    igra_id: int
    odgovor: str


# ---------------------------------------------------------------------------
# Stanje igara u memoriji
# ---------------------------------------------------------------------------

active_games: dict[int, dict] = {}


# ---------------------------------------------------------------------------
# Pomoćne funkcije
# ---------------------------------------------------------------------------

def parse_json_response(raw: str) -> dict | None:
    """Parsira JSON odgovor od AI-a, uklanja markdown code blokove ako postoje."""
    text = raw.strip()

    # Ukloni markdown code blokove
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        parts = text.split("```")
        if len(parts) >= 3:
            text = parts[1].strip()

    try:
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        pass

    # Pokušaj pronaći JSON objekt u tekstu
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass

    return None


GENERATION_PROMPT = """Ti si dizajner igre "Asocijacije" (popularna balkanska TV igra).
Tema: {tema}

Kreiraj jednu kompletnu tablu za igru. Tabla ima:
- 4 grupe (A, B, C, D), svaka s 4 riječi-nagovještaja
- Svaka grupa ima TAČNO JEDNU poveznicu (odgovor grupe)
- Sva 4 odgovora grupa povezuje JEDNO konačno rješenje

SVE mora biti vezano za Bosnu i Hercegovinu.

Primjer (NE koristi ovaj primjer, smisli novi):
- A: [Neretva, Una, Drina, Bosna] → RIJEKE
- B: [ćevapi, burek, baklava, klepe] → HRANA
- C: [Baščaršija, Kujundžiluk, Ferhadija, Stari grad] → ULICE/DIJELOVI
- D: [ZOI84, SFF, MESS, Kaleidoskop] → FESTIVALI/DOGAĐAJI
- Konačno: SARAJEVO (rijeke teku kroz/pored, hrana se jede u, ulice su u, eventi su u Sarajevu)

Nagovještaji moraju biti dovoljno teški da nisu očigledni ali dovoljno fer da se mogu pogoditi.
VAŽNO: Izbjegavaj teme vezane za nacionalnost, vjeru ili etničku pripadnost. Fokusiraj se na geografiju, hranu, sport, kulturu, historijske događaje i zanimljivosti.

Vrati ISKLJUČIVO validan JSON:
{{
  "grupe": {{
    "A": {{"nagovijestaji": ["r1","r2","r3","r4"], "odgovor": "ODGOVOR_A"}},
    "B": {{"nagovijestaji": ["r1","r2","r3","r4"], "odgovor": "ODGOVOR_B"}},
    "C": {{"nagovijestaji": ["r1","r2","r3","r4"], "odgovor": "ODGOVOR_C"}},
    "D": {{"nagovijestaji": ["r1","r2","r3","r4"], "odgovor": "ODGOVOR_D"}}
  }},
  "konacno": {{"odgovor": "KONAČNI ODGOVOR", "objasnjenje": "kako su grupe povezane"}}
}}"""

EVALUATION_PROMPT = """Uporedi odgovor igrača s tačnim odgovorom u igri Asocijacije. Prihvati sinonime i bliske odgovore.
Tačan odgovor: "{correct}"
Odgovor igrača: "{guess}"
Vrati ISKLJUČIVO JSON: {{"tacno": true/false, "komentar": "..."}}"""

TEME_MAP = {
    "gradovi": "Gradovi Bosne i Hercegovine",
    "hrana": "Bosanskohercegovačka hrana i kuhinja",
    "historija": "Historija Bosne i Hercegovine",
    "mijesano": "Mješovita tema — kultura, geografija, poznate ličnosti, sve vezano za BiH",
}


# ---------------------------------------------------------------------------
# Endpointi
# ---------------------------------------------------------------------------

@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.post("/api/nova-igra")
async def nova_igra(req: NovaIgraRequest):
    client, model = get_llm_client()

    tema_opis = TEME_MAP.get(req.tema, TEME_MAP["mijesano"])
    prompt = GENERATION_PROMPT.format(tema=tema_opis)

    response = await client.chat.completions.create(
        model=model,
        temperature=0.7,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": f"Generiši novu tablu za Asocijacije. Tema: {tema_opis}."},
        ],
    )

    raw = response.choices[0].message.content.strip()
    data = parse_json_response(raw)

    if not data or "grupe" not in data or "konacno" not in data:
        # Fallback tabla ako AI ne vrati ispravan format
        data = {
            "grupe": {
                "A": {"nagovijestaji": ["Miljacka", "Željeznica", "Bosna", "Trebišnjica"], "odgovor": "RIJEKE"},
                "B": {"nagovijestaji": ["Ćevapi", "Burek", "Tufahije", "Begova čorba"], "odgovor": "JELA"},
                "C": {"nagovijestaji": ["Baščaršija", "Sebilj", "Vijećnica", "Latinska ćuprija"], "odgovor": "ZNAMENITOSTI"},
                "D": {"nagovijestaji": ["Dino Merlin", "Halid Bešlić", "Toše Proeski", "Hari Varešanović"], "odgovor": "PJEVAČI"},
            },
            "konacno": {"odgovor": "SARAJEVO", "objasnjenje": "Rijeke teku kroz grad, jela se jedu u gradu, znamenitosti su u gradu, pjevači su iz grada ili vezani za grad."},
        }

    igra_id = random.randint(10000, 99999)

    # Osiguraj da sve grupe imaju ispravnu strukturu
    for grupa_key in ["A", "B", "C", "D"]:
        grupa = data["grupe"].get(grupa_key, {})
        if "nagovijestaji" not in grupa or len(grupa["nagovijestaji"]) != 4:
            grupa["nagovijestaji"] = ["?", "?", "?", "?"]
        if "odgovor" not in grupa:
            grupa["odgovor"] = "NEPOZNATO"
        data["grupe"][grupa_key] = grupa

    if "odgovor" not in data.get("konacno", {}):
        data["konacno"] = {"odgovor": "NEPOZNATO", "objasnjenje": "AI nije generirao objašnjenje."}

    active_games[igra_id] = {
        "tabla": data,
        "otkriveno": {
            "A": [False, False, False, False],
            "B": [False, False, False, False],
            "C": [False, False, False, False],
            "D": [False, False, False, False],
        },
        "pogodjene_grupe": {},
        "konacno_pogodjeno": False,
        "score": 0,
        "ukupno_otkrivanja": 0,
        "tema": req.tema,
    }

    return {
        "igra_id": igra_id,
        "tema": req.tema,
        "model": model,
    }


@app.post("/api/otkrij")
async def otkrij(req: OtkrijRequest):
    game = active_games.get(req.igra_id)
    if not game:
        return {"error": "Igra nije pronađena."}

    grupa = req.grupa.upper()
    if grupa not in game["otkriveno"]:
        return {"error": "Nepoznata grupa."}

    if req.pozicija < 0 or req.pozicija > 3:
        return {"error": "Pozicija mora biti 0-3."}

    if grupa in game["pogodjene_grupe"]:
        return {"error": "Ova grupa je već pogođena."}

    if game["otkriveno"][grupa][req.pozicija]:
        # Već otkriveno — vrati riječ bez penala
        rijec = game["tabla"]["grupe"][grupa]["nagovijestaji"][req.pozicija]
        preostalo = 16 - game["ukupno_otkrivanja"]
        return {"rijec": rijec, "preostalo_otkrivanja": preostalo}

    if game["ukupno_otkrivanja"] >= 16:
        return {"error": "Potrošili ste sva otkrivanja."}

    # Otkrij riječ
    game["otkriveno"][grupa][req.pozicija] = True
    game["ukupno_otkrivanja"] += 1
    game["score"] -= 2

    rijec = game["tabla"]["grupe"][grupa]["nagovijestaji"][req.pozicija]
    preostalo = 16 - game["ukupno_otkrivanja"]

    return {"rijec": rijec, "preostalo_otkrivanja": preostalo}


@app.post("/api/pogodi-grupu")
async def pogodi_grupu(req: PogodiGrupuRequest):
    game = active_games.get(req.igra_id)
    if not game:
        return {"error": "Igra nije pronađena."}

    grupa = req.grupa.upper()
    if grupa not in game["tabla"]["grupe"]:
        return {"error": "Nepoznata grupa."}

    if grupa in game["pogodjene_grupe"]:
        return {"error": "Ova grupa je već pogođena."}

    tacan_odgovor = game["tabla"]["grupe"][grupa]["odgovor"]
    client, model = get_llm_client()

    eval_prompt = EVALUATION_PROMPT.format(correct=tacan_odgovor, guess=req.odgovor)

    try:
        response = await client.chat.completions.create(
            model=model,
            temperature=0.0,
            messages=[
                {"role": "system", "content": eval_prompt},
                {"role": "user", "content": "Ocijeni odgovor igrača."},
            ],
        )

        raw = response.choices[0].message.content.strip()
        eval_data = parse_json_response(raw)

        if not eval_data:
            # Fallback — prosta usporedba
            tacno = req.odgovor.strip().lower() in tacan_odgovor.lower() or tacan_odgovor.lower() in req.odgovor.strip().lower()
            eval_data = {"tacno": tacno, "komentar": "Bravo!" if tacno else "Nije tačno."}
    except Exception:
        tacno = req.odgovor.strip().lower() in tacan_odgovor.lower() or tacan_odgovor.lower() in req.odgovor.strip().lower()
        eval_data = {"tacno": tacno, "komentar": "Bravo!" if tacno else "Nije tačno."}

    tacno = eval_data.get("tacno", False)
    score_change = 0

    if tacno:
        score_change = 20
        game["score"] += score_change
        game["pogodjene_grupe"][grupa] = tacan_odgovor
        # Otkrij sve riječi u grupi
        for i in range(4):
            if not game["otkriveno"][grupa][i]:
                game["otkriveno"][grupa][i] = True

    nagovijestaji = game["tabla"]["grupe"][grupa]["nagovijestaji"]

    return {
        "tacno": tacno,
        "tacan_odgovor": tacan_odgovor,
        "score_change": score_change,
        "komentar": eval_data.get("komentar", ""),
        "nagovijestaji": nagovijestaji,
    }


@app.post("/api/pogodi-konacno")
async def pogodi_konacno(req: PogodiKonacnoRequest):
    game = active_games.get(req.igra_id)
    if not game:
        return {"error": "Igra nije pronađena."}

    if game["konacno_pogodjeno"]:
        return {"error": "Konačno rješenje je već pogođeno."}

    tacan_odgovor = game["tabla"]["konacno"]["odgovor"]
    objasnjenje = game["tabla"]["konacno"].get("objasnjenje", "")
    client, model = get_llm_client()

    eval_prompt = EVALUATION_PROMPT.format(correct=tacan_odgovor, guess=req.odgovor)

    try:
        response = await client.chat.completions.create(
            model=model,
            temperature=0.0,
            messages=[
                {"role": "system", "content": eval_prompt},
                {"role": "user", "content": "Ocijeni odgovor igrača."},
            ],
        )

        raw = response.choices[0].message.content.strip()
        eval_data = parse_json_response(raw)

        if not eval_data:
            tacno = req.odgovor.strip().lower() in tacan_odgovor.lower() or tacan_odgovor.lower() in req.odgovor.strip().lower()
            eval_data = {"tacno": tacno, "komentar": "Bravo!" if tacno else "Nije tačno."}
    except Exception:
        tacno = req.odgovor.strip().lower() in tacan_odgovor.lower() or tacan_odgovor.lower() in req.odgovor.strip().lower()
        eval_data = {"tacno": tacno, "komentar": "Bravo!" if tacno else "Nije tačno."}

    tacno = eval_data.get("tacno", False)

    if tacno:
        game["score"] += 40
        game["konacno_pogodjeno"] = True

    # Otkrij cijelu tablu
    tabla_data = {}
    for g in ["A", "B", "C", "D"]:
        tabla_data[g] = {
            "nagovijestaji": game["tabla"]["grupe"][g]["nagovijestaji"],
            "odgovor": game["tabla"]["grupe"][g]["odgovor"],
        }

    return {
        "tacno": tacno,
        "tacan_odgovor": tacan_odgovor,
        "objasnjenje": objasnjenje,
        "ukupan_score": game["score"],
        "komentar": eval_data.get("komentar", ""),
        "tabla": tabla_data,
    }
