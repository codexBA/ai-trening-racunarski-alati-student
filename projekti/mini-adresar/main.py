"""
Mini-projekat: Adresar — Function Calling s simuliranim lokalnim API-jem
Pokretanje: uvicorn main:app --reload --port 8019
"""

import json
import logging
import os
import time
from typing import Any, List

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

# IMPORT SISTEM U PYTHONU (za .NET developere)
# Python nema automatsko učitavanje preko namespaces (nema 'using').
# Moramo eksplicitno reći Pythonu u kom fajlu se nešto nalazi.

# 1. Fajl u istom folderu:
# 'from sim_api' znači: Nađi fajl sim_api.py u istom folderu.
# 'import router' znači: Iz tog fajla uzmi samo varijablu koja se zove router.
# 'as sim_api_router' znači: Preimenuj je ovdje lokalno da se ne bi miješala sa drugim routerima.
from sim_api import router as sim_api_router

# 2. Fajl u pod-folderu:
# 'tools.adresar' znači: Uđi u folder 'tools' i nađi fajl 'adresar.py'. (tačka zamjenjuje slash /).
# 'import execute_tool' znači: Učitaj samo tu specifičnu funkciju iz tog fajla.
from tools.adresar import execute_tool

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mini-adresar")

app = FastAPI(
    title="Mini Adresar — Function Calling",
    description="AI asistent koji dohvaća podatke o osobama preko simuliranog lokalnog API-ja",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Ovdje MAIN "lijepi" rute iz sim_api.py unutar sebe. Zbog ovoga sve
# radi kao jedan jedini program na tvom uvicorn portu (npr. 8055).
app.include_router(sim_api_router)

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


class ToolTraceEntry(BaseModel):
    korak: int
    alat: str
    argumenti: dict
    rezultat: Any
    trajanje_ms: int


class AskRequest(BaseModel):
    pitanje: str
    tool_choice: str = "auto"


class AskResponse(BaseModel):
    pitanje: str
    odgovor: str
    model: str
    tool_trace: List[ToolTraceEntry]
    iteracije: int
    trajanje_ms: int


async def run_tool_loop(
    klijent: AsyncOpenAI,
    model: str,
    messages: list,
    tool_choice: str = "auto",
) -> tuple[str, list[ToolTraceEntry], int]:
    """
    Function calling petlja — max MAX_TOOL_ITERATIONS iteracija.
    AI ne izvršava alate; mi izvršavamo i vraćamo rezultat.
    """
    trace: list[ToolTraceEntry] = []
    current_messages = list(messages)

    for iteration in range(MAX_TOOL_ITERATIONS):
        response = await klijent.chat.completions.create(
            model=model,
            messages=current_messages,
            tools=TOOLS,
            tool_choice=tool_choice if iteration == 0 else "auto",
            temperature=0.3,
            max_tokens=500,
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content or "", trace, iteration + 1

        current_messages.append(msg.model_dump(exclude_none=True))

        for tc in msg.tool_calls:
            pocetak = time.monotonic()
            fn_name = tc.function.name
            fn_args = tc.function.arguments or "{}"
            try:
                args_dict = json.loads(fn_args)
            except json.JSONDecodeError:
                args_dict = {"raw": fn_args}

            result_str = execute_tool(fn_name, fn_args)
            trajanje = int((time.monotonic() - pocetak) * 1000)

            try:
                rezultat_parsed = json.loads(result_str)
            except json.JSONDecodeError:
                rezultat_parsed = result_str

            trace.append(
                ToolTraceEntry(
                    korak=len(trace) + 1,
                    alat=fn_name,
                    argumenti=args_dict,
                    rezultat=rezultat_parsed,
                    trajanje_ms=trajanje,
                )
            )
            logger.info("tool_call %s args=%s ms=%s", fn_name, fn_args, trajanje)

            current_messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result_str,
            })

    return "Ne mogu dovršiti zahtjev — previše koraka alata.", trace, MAX_TOOL_ITERATIONS


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/uputstvo")
async def uputstvo():
    return FileResponse("uputstvo.html")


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

    odgovor, trace, iteracije = await run_tool_loop(
        klijent, model, messages, zahtjev.tool_choice
    )
    trajanje = int((time.monotonic() - pocetak) * 1000)

    return AskResponse(
        pitanje=zahtjev.pitanje,
        odgovor=odgovor,
        model=model,
        tool_trace=trace,
        iteracije=iteracije,
        trajanje_ms=trajanje,
    )
