"""
Mini-projekat: AI Detektiv — Misterije u bosanskim gradovima
Svrha: AI kreira kriminalističku misteriju, igrač postavlja da/ne pitanja
       da bi riješio slučaj. Demonstrira multi-turn razgovor i chat history.

Pokretanje:
    uvicorn main:app --reload --port 8016
"""

import json
import random
import time

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

app = FastAPI(
    title="Mini-projekat — AI Detektiv",
    description="AI kreira misterije u bosanskim gradovima, igrač ih rješava pitanjima",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

GRADOVI = [
    "Sarajevo", "Tuzla", "Banja Luka", "Brčko", "Mostar",
    "Trebinje", "Bihać", "Zenica", "Stolac"
]

QUESTION_LIMITS = {1: 15, 2: 12, 3: 10}


def get_llm_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and api_key != "sk-vas-kljuc-ovdje":
        return AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1"), "deepseek-chat"

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    return AsyncOpenAI(api_key="ollama", base_url=f"{ollama_url}/v1"), model


# --- Pydantic modeli ---

class NovaMisterijaRequest(BaseModel):
    grad: str = "Sarajevo"
    tezina: int = 1


class PitanjeRequest(BaseModel):
    misterija_id: int
    pitanje: str


class RjesenjeRequest(BaseModel):
    misterija_id: int
    rjesenje: str


# --- In-memory skladište misterija ---

active_mysteries: dict[int, dict] = {}


# --- Endpoints ---

@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/uputstvo")
async def uputstvo():
    return FileResponse("uputstvo.html")


@app.post("/api/nova-misterija")
async def nova_misterija(req: NovaMisterijaRequest):
    client, model = get_llm_client()

    tezina = max(1, min(3, req.tezina))
    grad = req.grad if req.grad in GRADOVI else "Sarajevo"
    question_limit = QUESTION_LIMITS[tezina]

    system_prompt = (
        "Ti si autor kriminalističkih priča smještenih u Bosni i Hercegovini.\n"
        f"Grad: {grad}. Težina: {tezina}/3.\n\n"
        "Kreiraj kratku misteriju. Misterija mora uključivati:\n"
        f"- Lokaciju specifičnu za {grad} (pravu ulicu, kafanu, most, park, instituciju...)\n"
        "- Kulturnu referencu (hrana, običaji, poznate ličnosti grada)\n"
        "- 3 osumnjičena s imenima tipičnim za BiH\n"
        "- Jasan motiv i rješenje koje se može logički zaključiti\n"
        "- VAŽNO: Imena osumnjičenih moraju biti etnički neutralna ili mješovita. "
        "Motivi ne smiju biti vezani za nacionalnost, vjeru ili etničku pripadnost. "
        "Koristi univerzalne motive: ljubomora, pohlepa, rivalstvo, nesporazum.\n\n"
        "Primjeri tema (odaberi ili izmisli novu):\n"
        "- Nestao tajni recept za originalne ćevape iz poznate ćevabdžinice\n"
        "- Ukradena slika sa izložbe u galeriji\n"
        "- Neko je promijenio sve satove na gradskom sahatu\n"
        "- Misteriozno nestala kafa uoči važnog sastanka\n\n"
        "Vrati ISKLJUČIVO validan JSON:\n"
        "{\n"
        '  "uvod": "Uvodni tekst koji igrač vidi (opisuje scenu, zločin, atmosferu — BEZ rješenja! 3-5 rečenica)",\n'
        '  "zlocin": "Šta se tačno desilo (kratko)",\n'
        '  "osumnjiceni": [\n'
        '    {"ime": "Ime Prezime", "opis": "Kratki opis osobe i njen mogući motiv"},\n'
        '    {"ime": "Ime Prezime", "opis": "..."},\n'
        '    {"ime": "Ime Prezime", "opis": "..."}\n'
        "  ],\n"
        '  "rjesenje": "Ko je to uradio i zašto — kompletno objašnjenje",\n'
        '  "kljucni_tragovi": ["trag1", "trag2", "trag3", "trag4", "trag5"]\n'
        "}"
    )

    response = await client.chat.completions.create(
        model=model,
        temperature=0.8,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Kreiraj misteriju za grad {grad}, težina {tezina}/3."},
        ],
    )

    raw = response.choices[0].message.content.strip()

    # Pokušaj parsirati JSON
    try:
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        data = json.loads(raw)
    except (json.JSONDecodeError, IndexError):
        # Fallback misterija
        data = {
            "uvod": (
                f"U centru grada {grad} sinoć se desilo nešto neobično. "
                f"Iz poznate kafane nestao je dragocjeni predmet — stara bakrena džezva "
                f"koja se u porodici vlasnika čuva već generacijama. Džezva je bila zaključana "
                f"u vitrini, ali jutros vitrina je bila prazna. Tri osobe su imale pristup kafani sinoć."
            ),
            "zlocin": f"Nestala je stara bakrena džezva iz kafane u {grad}u.",
            "osumnjiceni": [
                {"ime": "Hasan Hadžić", "opis": "Konobar koji je radio noćnu smjenu. Nedavno se zadužio za renoviranje stana."},
                {"ime": "Amra Begović", "opis": "Vlasnikova nećakinja koja studira historiju umjetnosti. Često je govorila kako džezva pripada u muzej."},
                {"ime": "Dragan Kovačević", "opis": "Stalni gost i kolekcionar antikviteta. Više puta je ponudio da kupi džezvu."},
            ],
            "rjesenje": "Amra Begović je uzela džezvu. Kao studentica historije umjetnosti, smatrala je da džezva propada u kafani i tajno ju je odnijela u lokalni muzej na procjenu vrijednosti, planirajući je vratiti prije nego iko primijeti.",
            "kljucni_tragovi": [
                "Vitrina nije bila provaljena — korišten je ključ",
                "Amra je jedina koja zna gdje se čuva rezervni ključ",
                "Na sigurnosnoj kameri se vidi ženski lik oko ponoći",
                "U Amrinom autu pronađena je zaštitna folija za pakovanje",
                "Muzej je potvrdio da je neko jutros donio džezvu na procjenu"
            ]
        }

    misterija_id = random.randint(100000, 999999)

    # Sačuvaj KOMPLETNU misteriju na serveru (uključujući rješenje)
    active_mysteries[misterija_id] = {
        "grad": grad,
        "tezina": tezina,
        "question_limit": question_limit,
        "questions_asked": 0,
        "full_mystery": data,
        "chat_history": [],
        "created_at": time.time(),
    }

    # Vrati SAMO uvod i osumnjičene (BEZ rješenja i tragova!)
    return {
        "misterija_id": misterija_id,
        "grad": grad,
        "tezina": tezina,
        "uvod": data.get("uvod", "Misterija je kreirana."),
        "zlocin": data.get("zlocin", ""),
        "osumnjiceni": data.get("osumnjiceni", []),
        "question_limit": question_limit,
        "model": model,
    }


@app.post("/api/pitaj")
async def pitaj(req: PitanjeRequest):
    mystery = active_mysteries.get(req.misterija_id)
    if not mystery:
        return {"greska": "Misterija nije pronađena. Pokrenite novu misteriju."}

    if mystery["questions_asked"] >= mystery["question_limit"]:
        return {
            "greska": "Potrošili ste sva pitanja! Pokušajte riješiti misteriju s informacijama koje imate.",
            "preostala_pitanja": 0,
        }

    client, model = get_llm_client()

    full_mystery = mystery["full_mystery"]

    system_prompt = (
        "Ti si narrator kriminalističke priče. Igrač pokušava riješiti misteriju postavljajući pitanja.\n\n"
        "MISTERIJA:\n"
        f"{json.dumps(full_mystery, ensure_ascii=False, indent=2)}\n\n"
        "PRAVILA:\n"
        "1. Odgovaraj SAMO sa \"Da.\", \"Ne.\", ili \"Djelimično.\" na početku odgovora\n"
        "2. Poslije Da/Ne/Djelimično dodaj kratko pojašnjenje (1-2 rečenice)\n"
        "3. NIKAD ne otkrivaj rješenje direktno\n"
        "4. NIKAD ne imenuj krivca osim ako igrač eksplicitno pita \"Da li je [ime] kriv/krivac?\"\n"
        "5. Ako pitanje nije relevantno, odgovori: \"To pitanje nema veze s misterijom. Pokušajte nešto drugo.\"\n"
        "6. Budi konzistentan s prethodnim odgovorima\n"
        "7. Odgovaraj na bosanskom jeziku"
    )

    # Kreiraj listu poruka: system + kompletna chat historija + novo pitanje
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(mystery["chat_history"])
    messages.append({"role": "user", "content": req.pitanje})

    response = await client.chat.completions.create(
        model=model,
        temperature=0.3,
        messages=messages,
    )

    odgovor = response.choices[0].message.content.strip()

    # Dodaj pitanje i odgovor u chat historiju
    mystery["chat_history"].append({"role": "user", "content": req.pitanje})
    mystery["chat_history"].append({"role": "assistant", "content": odgovor})
    mystery["questions_asked"] += 1

    # Hint logika: svako 5. pitanje daje hint iz kljucni_tragovi
    hint = None
    questions_asked = mystery["questions_asked"]
    if questions_asked > 0 and questions_asked % 5 == 0:
        tragovi = full_mystery.get("kljucni_tragovi", [])
        hint_index = (questions_asked // 5) - 1
        if hint_index < len(tragovi):
            hint = tragovi[hint_index]

    preostala = mystery["question_limit"] - mystery["questions_asked"]

    return {
        "odgovor": odgovor,
        "preostala_pitanja": preostala,
        "pitanja_koriscena": mystery["questions_asked"],
        "hint": hint,
        "model": model,
    }


@app.post("/api/rijesi")
async def rijesi(req: RjesenjeRequest):
    mystery = active_mysteries.get(req.misterija_id)
    if not mystery:
        return {"greska": "Misterija nije pronađena."}

    client, model = get_llm_client()

    full_mystery = mystery["full_mystery"]
    solution = full_mystery.get("rjesenje", "")

    system_prompt = (
        "Uporedi rješenje igrača s tačnim rješenjem misterije. "
        "Igrač ne mora pogoditi svaki detalj — dovoljno je da imenuje krivca i približno opiše motiv.\n\n"
        f'Tačno rješenje: "{solution}"\n'
        f'Rješenje igrača: "{req.rjesenje}"\n\n'
        'Vrati ISKLJUČIVO JSON: {"tacno": true/false, "komentar": "Objašnjenje na bosanskom jeziku zašto je odgovor tačan ili netačan (2-3 rečenice)"}'
    )

    response = await client.chat.completions.create(
        model=model,
        temperature=0.0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "Ocijeni rješenje igrača."},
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
        # Fallback: jednostavno poređenje
        player = req.rjesenje.lower().strip()
        correct = solution.lower().strip()
        # Provjeri da li je igrač spomenuo neko ime iz rješenja
        words_in_solution = correct.split()
        match_count = sum(1 for w in words_in_solution if len(w) > 3 and w in player)
        is_close = match_count >= 2
        eval_data = {
            "tacno": is_close,
            "komentar": "Čestitamo, blizu ste rješenja!" if is_close else "Nažalost, to nije tačno rješenje."
        }

    questions_used = mystery["questions_asked"]
    is_correct = eval_data.get("tacno", False)

    # Score: 100 - (pitanja * 3), minimum 10 ako je tačno, 0 ako je netačno
    if is_correct:
        score = max(10, 100 - (questions_used * 3))
    else:
        score = 0

    # Ukloni misteriju iz aktivnih
    active_mysteries.pop(req.misterija_id, None)

    return {
        "tacno": is_correct,
        "score": score,
        "pravo_rjesenje": solution,
        "objasnjenje": eval_data.get("komentar", ""),
        "pitanja_koriscena": questions_used,
        "model": model,
    }
