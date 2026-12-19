"""
Mini-projekat: Dvije Istine i Jedna Laž
Svrha: Igra koja uči o AI halucinacijama — AI generiše činjenice o bosanskim
       gradovima (2 istinite + 1 laž), igrač pogađa koja je laž.

Pokretanje:
    uvicorn main:app --reload --port 8013
"""

import json
import random
import re
import os
from typing import Optional

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

app = FastAPI(
    title="Mini-projekat — Dvije Istine i Jedna Laž",
    description="Igra: AI generiše činjenice o bosanskim gradovima, vi pogađate koja je laž",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# ── Gradovi ──────────────────────────────────────────────
GRADOVI = [
    "Sarajevo", "Tuzla", "Banja Luka", "Brčko", "Mostar",
    "Trebinje", "Bihać", "Zenica", "Stolac"
]

# ── LLM klijent ─────────────────────────────────────────
def get_llm_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and api_key != "sk-vas-kljuc-ovdje":
        return AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1"), "deepseek-chat"

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    return AsyncOpenAI(api_key="ollama", base_url=f"{ollama_url}/v1"), model


# ── Pydantic modeli ──────────────────────────────────────
class RundaRequest(BaseModel):
    grad: str


class RundaResponse(BaseModel):
    runda_id: int
    grad: str
    cinjenice: list[str]
    model: str


class PogodakRequest(BaseModel):
    runda_id: int
    izbor: int  # 0, 1 ili 2


class PogodakResponse(BaseModel):
    tacno: bool
    laz_index: int
    objasnjenja: list[str]
    score_change: int


# ── Aktivne runde (in-memory storage) ───────────────────
active_rounds: dict[int, dict] = {}


# ── Fallback podaci ako AI parsing padne ────────────────
FALLBACK_DATA = {
    "Sarajevo": {
        "cinjenice": [
            {"tekst": "Sarajevo je bilo domaćin Zimskih olimpijskih igara 1984. godine.", "istina": True, "objasnjenje": "Tačno — XIV Zimske olimpijske igre održane su u Sarajevu 1984."},
            {"tekst": "Sarajevo ima najstariji vodovod u Evropi, izgrađen 1462. godine.", "istina": False, "objasnjenje": "Ovo je laž jer najstariji vodovodi u Evropi datiraju iz rimskog perioda. Sarajevo je imalo vodovod iz osmanskog perioda, ali nije najstariji u Evropi."},
            {"tekst": "U Sarajevu se nalazi Baščaršija, trgovačka četvrt iz 15. vijeka.", "istina": True, "objasnjenje": "Tačno — Baščaršiju je osnovao Isa-beg Ishaković oko 1462. godine."},
        ]
    },
    "Mostar": {
        "cinjenice": [
            {"tekst": "Stari most u Mostaru izgrađen je 1566. godine po nalogu sultana Sulejmana Veličanstvenog.", "istina": True, "objasnjenje": "Tačno — Stari most sagradio je arhitekt Mimar Hajrudin 1566. godine."},
            {"tekst": "Mostar je dobio ime po čuvarima mosta — mostarima.", "istina": True, "objasnjenje": "Tačno — naziv grada dolazi od 'mostari', čuvara Starog mosta."},
            {"tekst": "Mostar ima najdublju podzemnu pećinu na Balkanu, otkrivenu 1997. godine.", "istina": False, "objasnjenje": "Ovo je laž jer takva pećina ne postoji u Mostaru. Najdublje pećine Balkana nalaze se u drugim regijama."},
        ]
    },
}

# Generički fallback za gradove koji nemaju specifične podatke
DEFAULT_FALLBACK = {
    "cinjenice": [
        {"tekst": "Ovaj grad ima bogatu osmansku arhitektonsku baštinu.", "istina": True, "objasnjenje": "Tačno — mnogi bosanski gradovi imaju značajno osmansko naslijeđe."},
        {"tekst": "Grad je poznat po tradicionalnoj bosanskoj kuhinji i ćevapima.", "istina": True, "objasnjenje": "Tačno — bosanska kuhinja je poznata širom regije."},
        {"tekst": "U ovom gradu se nalazi najstarija džamija u Evropi.", "istina": False, "objasnjenje": "Ovo je laž jer se najstarije džamije u Evropi nalaze u Španiji (Córdoba) iz 8. vijeka."},
    ]
}


# ── System prompt za generisanje ────────────────────────
def build_system_prompt(grad: str) -> str:
    return f"""Ti si majstor igre "Dvije istine i jedna laž" fokusiran na bosanskohercegovačke gradove.
Grad: {grad}

Generiši TAČNO 3 "činjenice" o ovom gradu:
- Dvije moraju biti ISTINITE — stvarne, provjerljive, ali iznenađujuće činjenice
- Jedna mora biti LAŽ — izmišljena činjenica koja ZVUČI uvjerljivo

Za svaku dodaj objašnjenje zašto je istinita ili zašto je laž.

VAŽNO: Činjenice moraju biti neutralne — nikad ne spominji nacionalnost, vjeru ili etničku pripadnost stanovnika. Fokusiraj se na geografiju, historijske događaje, arhitekturu, hranu, sport i zanimljivosti.

Vrati ISKLJUČIVO validan JSON:
{{"cinjenice": [
  {{"tekst": "...", "istina": true, "objasnjenje": "..."}},
  {{"tekst": "...", "istina": true, "objasnjenje": "..."}},
  {{"tekst": "...", "istina": false, "objasnjenje": "Ovo je laž jer..."}}
]}}"""


def parse_ai_response(raw: str) -> Optional[dict]:
    """Parsira AI odgovor u JSON, s fallback-om za markdown blokove."""
    # Ukloni ```json ... ``` blokove
    cleaned = raw.strip()
    cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
    cleaned = re.sub(r'\s*```$', '', cleaned)
    cleaned = cleaned.strip()

    try:
        data = json.loads(cleaned)
        if "cinjenice" in data and len(data["cinjenice"]) == 3:
            return data
    except (json.JSONDecodeError, KeyError, TypeError):
        pass

    # Pokušaj pronaći JSON objekat u tekstu
    match = re.search(r'\{[\s\S]*"cinjenice"[\s\S]*\}', raw)
    if match:
        try:
            data = json.loads(match.group())
            if "cinjenice" in data and len(data["cinjenice"]) == 3:
                return data
        except (json.JSONDecodeError, KeyError, TypeError):
            pass

    return None


# ── Endpoints ────────────────────────────────────────────

@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.post("/api/nova-runda", response_model=RundaResponse)
async def nova_runda(req: RundaRequest):
    grad = req.grad
    if grad not in GRADOVI:
        grad = random.choice(GRADOVI)

    client, model = get_llm_client()

    try:
        response = await client.chat.completions.create(
            model=model,
            temperature=0.9,
            messages=[
                {"role": "system", "content": build_system_prompt(grad)},
                {"role": "user", "content": f"Generiši dvije istine i jednu laž o gradu {grad}."},
            ],
        )

        raw = response.choices[0].message.content.strip()
        data = parse_ai_response(raw)

        if data is None:
            # Fallback na unaprijed pripremljene podatke
            fallback = FALLBACK_DATA.get(grad, DEFAULT_FALLBACK)
            data = fallback

    except Exception:
        # Fallback ako LLM nije dostupan
        fallback = FALLBACK_DATA.get(grad, DEFAULT_FALLBACK)
        data = fallback

    # Pripremi činjenice — pronađi laž, shufflaj
    cinjenice = data["cinjenice"]
    objasnjenja_original = [c["objasnjenje"] for c in cinjenice]
    tekstovi_original = [c["tekst"] for c in cinjenice]
    istine_original = [c["istina"] for c in cinjenice]

    # Kreiraj indeksirane činjenice za shuffle
    indexed = list(range(len(cinjenice)))
    random.shuffle(indexed)

    shuffled_tekstovi = [tekstovi_original[i] for i in indexed]
    shuffled_objasnjenja = [objasnjenja_original[i] for i in indexed]
    shuffled_istine = [istine_original[i] for i in indexed]

    # Pronađi index laži nakon shufflanja
    laz_index = None
    for i, is_true in enumerate(shuffled_istine):
        if not is_true:
            laz_index = i
            break

    # Ako nema laži (AI greška), postavi prvu kao laž
    if laz_index is None:
        laz_index = 0

    runda_id = random.randint(10000, 99999)

    active_rounds[runda_id] = {
        "grad": grad,
        "laz_index": laz_index,
        "objasnjenja": shuffled_objasnjenja,
    }

    return RundaResponse(
        runda_id=runda_id,
        grad=grad,
        cinjenice=shuffled_tekstovi,
        model=model,
    )


@app.post("/api/pogodi", response_model=PogodakResponse)
async def pogodi(req: PogodakRequest):
    round_data = active_rounds.get(req.runda_id)
    if not round_data:
        return PogodakResponse(
            tacno=False,
            laz_index=0,
            objasnjenja=["Runda nije pronađena.", "Runda nije pronađena.", "Runda nije pronađena."],
            score_change=0,
        )

    laz_index = round_data["laz_index"]
    tacno = req.izbor == laz_index
    score_change = 10 if tacno else -5

    objasnjenja = round_data["objasnjenja"]

    # Ukloni rundu iz memorije
    active_rounds.pop(req.runda_id, None)

    return PogodakResponse(
        tacno=tacno,
        laz_index=laz_index,
        objasnjenja=objasnjenja,
        score_change=score_change,
    )
