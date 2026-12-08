"""
Mini-projekat: Adresar API — AI agent (function calling)
Pokretanje: uvicorn main:app --reload --port 8021
(Adresar API mora već raditi na portu 8020)
"""

import json
import logging
import os
import time
from pathlib import Path
from typing import Any, List

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import AsyncOpenAI
from pydantic import BaseModel

# IMPORT SISTEM U PYTHONU (za .NET developere)
# Python nema automatsko učitavanje preko namespaces (nema 'using').
# Moramo eksplicitno reći Pythonu u kom fajlu se nešto nalazi.

# Fajl u pod-folderu:
# 'tools.adresar' znači: Uđi u folder 'tools' i nađi fajl 'adresar.py'. (tačka zamjenjuje slash /).
# 'import execute_tool' znači: Učitaj samo tu specifičnu funkciju iz tog fajla.
from tools.adresar import execute_tool

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=_PROJECT_ROOT / ".env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mini-adresar-api-agent")

app = FastAPI(
    title="Mini Adresar API — AI Agent",
    description="AI asistent koji dohvaća podatke o osobama preko zasebnog adresar REST API-ja",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Za razliku od mini-adresar monolita, ovaj agent NE sadrži adresar podatke.
# Podaci žive u zasebnom procesu (api/main.py na portu 8020).

MAX_TOOL_ITERATIONS = 3

DEFAULT_SYSTEM = """Ti si asistent koji odgovara na pitanja o tome gdje ljudi rade i žive.
Za činjenice MORAŠ koristiti alate lookup_person i list_people — ne izmišljaj podatke.
Kada korisnik pita "gdje radi" — koristi posao i ustanovu iz alata.
Kada pita "gdje živi" ili "u kom gradu" — koristi grad iz alata.
Odgovaraj jasno na bosanskom jeziku."""

# KORAK 1: Definicija alata (JSON schema) — model čita opis da zna KADA koristiti alat
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_person",
            "description": (
                "Dohvata podatke o osobi iz adresara (posao, ustanova, grad). "
                "Koristi kada korisnik pita gdje neko radi, živi, ili traži podatke o osobi po imenu."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Ime ili puno ime osobe, npr. Emin, Amra Kovačević",
                    },
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_people",
            "description": (
                "Vraća listu svih osoba u adresaru. "
                "Koristi kada korisnik pita koje osobe poznaješ ili koga ima u bazi."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


def get_llm_client() -> tuple[AsyncOpenAI, str]:
    """Prioritet: DeepSeek API → Ollama lokalno."""
    deepseek_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if deepseek_key and deepseek_key.startswith("sk-") and deepseek_key != "sk-vas-kljuc-ovdje":
        return AsyncOpenAI(api_key=deepseek_key, base_url="https://api.deepseek.com"), "deepseek-chat"

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    try:
        httpx.get(f"{ollama_url}/api/tags", timeout=2.0)
        model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
        return AsyncOpenAI(api_key="ollama", base_url=f"{ollama_url}/v1"), model
    except Exception:
        raise RuntimeError(
            "Ni DeepSeek API ni Ollama nisu dostupni! Dodajte DEEPSEEK_API_KEY u .env."
        )


class AskRequest(BaseModel):
    pitanje: str
    tool_choice: str = "auto"


class AskResponse(BaseModel):
    pitanje: str
    odgovor: str
    model: str
    trajanje_ms: int



async def run_tool_loop_simple(
    klijent: AsyncOpenAI,
    model: str,
    messages: list
) -> str:
    """
    Pojednostavljena verzija bez praćenja vremena (trace) i parsiranja.
    Vraća samo finalni tekstualni odgovor modela.
    """
    # Pravimo kopiju poruka kako ne bismo mijenjali originalnu listu iz vanjskog koda
    current_messages = list(messages)

    # Postavljamo limit (npr. max 5 iteracija) da spriječimo beskonačnu petlju
    for _ in range(5):
        
        # 1. Šaljemo trenutni razgovor i definicije alata (TOOLS) modelu
        response = await klijent.chat.completions.create(
            model=model,
            messages=current_messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message # .message nam donosi sadržaj koji je model smislio

        # 2. Ako model NIJE zatražio alat, znači da ima spreman odgovor za korisnika.
        #    Vraćamo njegov tekstualni odgovor i izlazimo iz funkcije.
        if not msg.tool_calls: # provjerava da li model traži alat
            return msg.content or ""

        # 3. Model je zatražio alat(e). Prvo dodajemo taj njegov zahtjev u historiju razgovora.
        current_messages.append(msg.model_dump(exclude_none=True))

        # 4. Izvršavamo svaki alat koji je model tražio i rezultat dodajemo nazad u historiju
        for tc in msg.tool_calls:
            fn_name = tc.function.name
            fn_args = tc.function.arguments or "{}"
            
            # Izvršavamo stvarni API poziv / funkciju
            result_str = execute_tool(fn_name, fn_args)

            # Poruku s rezultatom alata dodajemo u razgovor.
            # Uloga (role) MORA biti "tool", i mora se poslati id alata (tool_call_id)
            current_messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result_str,
            })
            
        # Nakon što for petlja završi, while/for iteracija se ponavlja, 
        # a model dobija historiju sa svim rezultatima alata kako bi formulisao konačan odgovor.

    return "Greška: Agent nije uspio završiti zadatak unutar 5 koraka."


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/uputstvo")
async def uputstvo():
    return FileResponse(_PROJECT_ROOT / "uputstvo.html")


@app.get("/api/config")
async def api_config():
    """Konfiguracija za frontend — URL adresar API-ja za direktni test."""
    return {
        "adresar_api_url": os.getenv("ADRESAR_API_BASE_URL", "http://127.0.0.1:8020").rstrip("/"),
    }


@app.get("/api/tools")
async def api_tools():
    """Lista definisanih alata za function calling."""
    return {"alati": TOOLS}


@app.post("/api/ask", response_model=AskResponse)
async def ask(zahtjev: AskRequest):
    """
    Stateless pitanje — šalje samo system + user poruku (nema historije).
    Pokreće function calling petlju.
    """
    klijent, model = get_llm_client()
    pocetak = time.monotonic()

    messages = [
        {"role": "system", "content": DEFAULT_SYSTEM},
        {"role": "user", "content": zahtjev.pitanje},
    ]

    odgovor = await run_tool_loop_simple(
        klijent, model, messages
    )
    trajanje = int((time.monotonic() - pocetak) * 1000)

    return AskResponse(
        pitanje=zahtjev.pitanje,
        odgovor=odgovor,
        model=model,
        trajanje_ms=trajanje,
    )
