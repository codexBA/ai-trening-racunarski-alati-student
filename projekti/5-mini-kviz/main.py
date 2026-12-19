"""
Mini-projekat: AI Kviz — Gradovi BiH
Svrha: AI generira kviz pitanja o bosanskim gradovima,
       studenti odgovaraju slobodnim tekstom, AI ocjenjuje odgovore.

Pokretanje:
    uvicorn main:app --reload --port 8012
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
    title="Mini-projekat — AI Kviz",
    description="AI generira kviz pitanja o gradovima BiH",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

GRADOVI = [
    "Sarajevo", "Tuzla", "Banja Luka", "Brčko", "Mostar",
    "Trebinje", "Bihać", "Zenica", "Stolac"
]

KATEGORIJE = ["historija", "geografija", "hrana", "kultura", "sport", "random"]


def get_llm_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and api_key != "sk-vas-kljuc-ovdje":
        return AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1"), "deepseek-chat"

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    return AsyncOpenAI(api_key="ollama", base_url=f"{ollama_url}/v1"), model


class PitanjeRequest(BaseModel):
    grad: str = "Sarajevo"
    kategorija: str = "random"
    tezina: int = 1


class PitanjeResponse(BaseModel):
    pitanje_id: int
    pitanje: str
    kategorija: str
    tezina: int
    grad: str
    model: str


class OdgovorRequest(BaseModel):
    pitanje_id: int
    odgovor: str


class OdgovorResponse(BaseModel):
    tacno: bool
    score: int
    tacan_odgovor: str
    objasnjenje: str
    zanimljivost: str
    komentar: str
    model: str


active_questions: dict[int, dict] = {}


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/api/kategorije")
async def get_kategorije():
    return {"gradovi": GRADOVI, "kategorije": KATEGORIJE}


@app.post("/api/generiraj-pitanje", response_model=PitanjeResponse)
async def generiraj_pitanje(req: PitanjeRequest):
    client, model = get_llm_client()

    kategorija = req.kategorija
    if kategorija == "random":
        kategorija = random.choice([k for k in KATEGORIJE if k != "random"])

    system_prompt = (
        "Ti si kviz-majstor koji pravi zanimljiva pitanja o bosanskohercegovačkim gradovima.\n"
        f"Grad: {req.grad}. Kategorija: {kategorija}. Težina: {req.tezina}/3.\n\n"
        "Vrati ISKLJUČIVO validan JSON objekt s ovim poljima:\n"
        '{"pitanje": "tekst pitanja", "tacan_odgovor": "kratak tačan odgovor (1-5 riječi)", '
        '"objasnjenje": "2-3 rečenice objašnjenja", "zanimljivost": "jedna iznenađujuća činjenica vezana za pitanje"}\n\n'
        "Težina 1 = osnovno znanje koje zna svako. "
        "Težina 2 = detalji koje zna prosječan stanovnik. "
        "Težina 3 = detalji koje znaju samo entuzijasti.\n"
        "Pitanja moraju biti specifična i zanimljiva. Nikad ne vraćaj ništa osim JSON-a.\n"
        "VAŽNO: Pitanja moraju biti neutralna — nikad ne spominji nacionalnost, vjeru ili etničku pripadnost. "
        "Fokusiraj se na geografiju, historijske događaje, hranu, sport, kulturu i zanimljivosti grada."
    )

    response = await client.chat.completions.create(
        model=model,
        temperature=0.8,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Generiši jedno kviz pitanje o gradu {req.grad}, kategorija: {kategorija}, težina: {req.tezina}/3."},
        ],
    )

    raw = response.choices[0].message.content.strip()

    try:
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        data = json.loads(raw)
    except (json.JSONDecodeError, IndexError):
        data = {
            "pitanje": f"Koji je najpoznatiji simbol grada {req.grad}?",
            "tacan_odgovor": f"Zavisi od grada {req.grad}",
            "objasnjenje": "AI nije uspio generirati pitanje u ispravnom formatu. Pokušajte ponovo.",
            "zanimljivost": "AI modeli ponekad ne poštuju JSON format — posebno manji modeli."
        }

    pitanje_id = random.randint(10000, 99999)

    active_questions[pitanje_id] = {
        "pitanje": data.get("pitanje", ""),
        "tacan_odgovor": data.get("tacan_odgovor", ""),
        "objasnjenje": data.get("objasnjenje", ""),
        "zanimljivost": data.get("zanimljivost", ""),
        "grad": req.grad,
        "kategorija": kategorija,
        "tezina": req.tezina,
    }

    return PitanjeResponse(
        pitanje_id=pitanje_id,
        pitanje=data.get("pitanje", "Greška pri generiranju pitanja."),
        kategorija=kategorija,
        tezina=req.tezina,
        grad=req.grad,
        model=model,
    )


@app.post("/api/provjeri-odgovor", response_model=OdgovorResponse)
async def provjeri_odgovor(req: OdgovorRequest):
    question_data = active_questions.get(req.pitanje_id)
    if not question_data:
        return OdgovorResponse(
            tacno=False, score=0, tacan_odgovor="Pitanje nije pronađeno.",
            objasnjenje="", zanimljivost="", komentar="Greška: pitanje nije pronađeno.", model=""
        )

    client, model = get_llm_client()

    system_prompt = (
        "Uporedi odgovor studenta s tačnim odgovorom na kviz pitanje. "
        "Budi blag u ocjenjivanju — prihvati sinonime, bliske odgovore, djelimične odgovore i odgovore s malim greškama u pisanju.\n\n"
        f'Pitanje: "{question_data["pitanje"]}"\n'
        f'Tačan odgovor: "{question_data["tacan_odgovor"]}"\n'
        f'Odgovor studenta: "{req.odgovor}"\n\n'
        "Vrati ISKLJUČIVO validan JSON objekt:\n"
        '{"tacno": true/false, "score": 0-100, "komentar": "kratak komentar na bosanskom (1-2 rečenice)"}\n'
        "Score: 100=savršen odgovor, 70-99=djelimično tačan, 50-69=na tragu, 0-49=netačno."
    )

    response = await client.chat.completions.create(
        model=model,
        temperature=0.0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "Ocijeni odgovor studenta."},
        ],
    )

    raw = response.choices[0].message.content.strip()

    try:
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        eval_data = json.loads(raw)
    except (json.JSONDecodeError, IndexError):
        student = req.odgovor.lower().strip()
        correct = question_data["tacan_odgovor"].lower().strip()
        is_close = correct in student or student in correct
        eval_data = {
            "tacno": is_close,
            "score": 80 if is_close else 20,
            "komentar": "Bravo!" if is_close else "Nije tačno, ali dobar pokušaj!"
        }

    active_questions.pop(req.pitanje_id, None)

    return OdgovorResponse(
        tacno=eval_data.get("tacno", False),
        score=eval_data.get("score", 0),
        tacan_odgovor=question_data["tacan_odgovor"],
        objasnjenje=question_data["objasnjenje"],
        zanimljivost=question_data["zanimljivost"],
        komentar=eval_data.get("komentar", ""),
        model=model,
    )
