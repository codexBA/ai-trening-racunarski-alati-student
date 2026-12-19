"""
Poglavlje 3: Ollama — lokalni LLM server, usporedba cloud vs lokalno, streaming
Pokretanje: uvicorn main:app --reload --port 8003
"""

import asyncio
import json
import logging
import os
import time
from typing import AsyncGenerator, List, Literal, Optional

import httpx
import psutil
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("dan3-ollama")

app = FastAPI(title="Poglavlje 3 — Ollama", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

DEFAULT_SYSTEM = (
    "Ti si korisni asistent na univerzitetskom AI kursu. "
    "Odgovaraj na bosanskom jeziku, kratko i jasno (max 4 rečenice)."
)


def ollama_base_url() -> str:
    """Vraća URL Ollama servera iz .env."""
    return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")


def preporuci_model(ram_gb: float) -> str:
    """
    Preporučuje Ollama model prema slobodnom RAM-u.
    Logika iz blueprint Ispravke 2.
    """
    if ram_gb < 3:
        return os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    if ram_gb < 6:
        return os.getenv("OLLAMA_MODEL_MEDIUM", "llama3.2:3b")
    return os.getenv("OLLAMA_MODEL_LARGE", "llama3.1:8b")


def ram_info() -> dict:
    """Sistemske informacije o RAM-u i preporuci modela."""
    mem = psutil.virtual_memory()
    slobodno_gb = mem.available / (1024**3)
    return {
        "ram_ukupno_gb": round(mem.total / (1024**3), 1),
        "ram_slobodno_gb": round(slobodno_gb, 1),
        "ram_zauzeto_postotak": mem.percent,
        "preporuceni_model": preporuci_model(slobodno_gb),
    }


async def ollama_dostupan() -> bool:
    """Provjerava da li Ollama server odgovara."""
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            r = await client.get(f"{ollama_base_url()}/api/tags")
            return r.status_code == 200
    except Exception:
        return False


async def lista_ollama_modela() -> list:
    """Dohvata listu preuzetih modela s Ollama servera."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{ollama_base_url()}/api/tags")
            r.raise_for_status()
            data = r.json()
            return [m.get("name", "") for m in data.get("models", [])]
    except Exception as exc:
        logger.warning("Ne mogu dohvatiti modele: %s", exc)
        return []


def get_ollama_client() -> tuple[AsyncOpenAI, str]:
    """
    Vraća OpenAI-kompatibilan klijent za Ollama.
    Poglavlje 3 koristi Ollama kao primarni izvor — bez cloud fallbacka u chat endpointu.
    """
    import httpx as sync_httpx

    url = ollama_base_url()
    try:
        sync_httpx.get(f"{url}/api/tags", timeout=2.0)
    except Exception as exc:
        raise RuntimeError(
            f"Ollama nije dostupan na {url}!\n"
            "Rješenje: iz root repoa pokrenite: docker compose up -d ollama\n"
            "Zatim: docker exec ai-trening-ollama ollama pull llama3.2:1b"
        ) from exc

    model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    return AsyncOpenAI(api_key="ollama", base_url=f"{url}/v1"), model


def get_deepseek_client() -> tuple[AsyncOpenAI, str]:
    """DeepSeek klijent — samo za usporedbu cloud vs lokalno."""
    key = os.getenv("DEEPSEEK_API_KEY", "")
    if not key or not key.startswith("sk-"):
        raise RuntimeError(
            "DEEPSEEK_API_KEY nije postavljen u .env — potreban za usporedbu modela."
        )
    return AsyncOpenAI(api_key=key, base_url="https://api.deepseek.com"), "deepseek-chat"


class Poruka(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    poruke: List[Poruka] = Field(default_factory=list)
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    temperature: float = 0.7


class ChatResponse(BaseModel):
    odgovor: str
    poruke: List[Poruka]
    model: str
    tokeni_input: int
    tokeni_output: int
    trajanje_ms: int
    izvor: str = "ollama"


class CompareRequest(BaseModel):
    prompt: str
    ollama_model: Optional[str] = None
    temperature: float = 0.7


class ModelOdgovor(BaseModel):
    tekst: str
    model: str
    izvor: str
    trajanje_ms: int
    tokeni_input: int = 0
    tokeni_output: int = 0
    greska: Optional[str] = None


class CompareResponse(BaseModel):
    prompt: str
    deepseek: ModelOdgovor
    ollama: ModelOdgovor


class StreamRequest(BaseModel):
    prompt: str
    model: Optional[str] = None
    system_prompt: Optional[str] = None


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/api/status")
async def status():
    """Status Ollama servera, modeli i RAM preporuka."""
    info = ram_info()
    dostupan = await ollama_dostupan()
    modeli = await lista_ollama_modela() if dostupan else []
    return {
        **info,
        "ollama_url": ollama_base_url(),
        "ollama_dostupan": dostupan,
        "ucitani_modeli": modeli,
    }


@app.get("/api/models")
async def models():
    """Preporučeni modeli prema RAM-u i trenutno učitani."""
    info = ram_info()
    ucitani = await lista_ollama_modela()
    return {
        "preporuceni": info["preporuceni_model"],
        "slobodan_ram_gb": info["ram_slobodno_gb"],
        "ucitani_modeli": ucitani,
        "sve_opcije": [
            os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b"),
            os.getenv("OLLAMA_MODEL_MEDIUM", "llama3.2:3b"),
            os.getenv("OLLAMA_MODEL_LARGE", "llama3.1:8b"),
        ],
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(zahtjev: ChatRequest):
    """Chat isključivo preko Ollama — lokalni LLM."""
    klijent, default_model = get_ollama_client()
    model = zahtjev.model or default_model
    system = zahtjev.system_prompt or DEFAULT_SYSTEM

    poruke_api = [{"role": "system", "content": system}]
    for p in zahtjev.poruke:
        if p.role != "system":
            poruke_api.append({"role": p.role, "content": p.content})

    pocetak = time.monotonic()
    odgovor = await klijent.chat.completions.create(
        model=model,
        messages=poruke_api,
        temperature=zahtjev.temperature,
        max_tokens=400,
    )
    trajanje = int((time.monotonic() - pocetak) * 1000)
    tekst = odgovor.choices[0].message.content or ""

    nova_historija = list(zahtjev.poruke) + [Poruka(role="assistant", content=tekst)]
    tin = odgovor.usage.prompt_tokens if odgovor.usage else 0
    tout = odgovor.usage.completion_tokens if odgovor.usage else 0
    logger.info("chat ollama model=%s in=%s out=%s ms=%s", model, tin, tout, trajanje)

    return ChatResponse(
        odgovor=tekst,
        poruke=nova_historija,
        model=model,
        tokeni_input=tin,
        tokeni_output=tout,
        trajanje_ms=trajanje,
        izvor="ollama",
    )


async def _jedan_poziv(
    klijent: AsyncOpenAI,
    model: str,
    izvor: str,
    prompt: str,
    temperature: float,
) -> ModelOdgovor:
    """Jedan LLM poziv za usporedbu."""
    pocetak = time.monotonic()
    try:
        odgovor = await klijent.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": DEFAULT_SYSTEM},
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
            max_tokens=300,
        )
        trajanje = int((time.monotonic() - pocetak) * 1000)
        tekst = odgovor.choices[0].message.content or ""
        tin = odgovor.usage.prompt_tokens if odgovor.usage else 0
        tout = odgovor.usage.completion_tokens if odgovor.usage else 0
        return ModelOdgovor(
            tekst=tekst,
            model=model,
            izvor=izvor,
            trajanje_ms=trajanje,
            tokeni_input=tin,
            tokeni_output=tout,
        )
    except Exception as exc:
        trajanje = int((time.monotonic() - pocetak) * 1000)
        return ModelOdgovor(
            tekst="",
            model=model,
            izvor=izvor,
            trajanje_ms=trajanje,
            greska=str(exc),
        )


@app.post("/api/compare", response_model=CompareResponse)
async def compare(zahtjev: CompareRequest):
    """Isti prompt paralelno na DeepSeek (cloud) i Ollama (lokalno)."""
    ollama_klijent, default_ollama = get_ollama_client()
    ollama_model = zahtjev.ollama_model or default_ollama

    ollama_task = _jedan_poziv(
        ollama_klijent, ollama_model, "ollama", zahtjev.prompt, zahtjev.temperature
    )

    try:
        ds_klijent, ds_model = get_deepseek_client()
        ds_rez, ollama_rez = await asyncio.gather(
            _jedan_poziv(ds_klijent, ds_model, "deepseek", zahtjev.prompt, zahtjev.temperature),
            ollama_task,
        )
    except RuntimeError:
        ollama_rez = await ollama_task
        ds_rez = ModelOdgovor(
            tekst="",
            model="deepseek-chat",
            izvor="deepseek",
            trajanje_ms=0,
            greska="DEEPSEEK_API_KEY nije postavljen u .env",
        )

    return CompareResponse(prompt=zahtjev.prompt, deepseek=ds_rez, ollama=ollama_rez)


async def stream_generator(zahtjev: StreamRequest) -> AsyncGenerator[str, None]:
    """SSE generator — token po token iz Ollama streama."""
    klijent, default_model = get_ollama_client()
    model = zahtjev.model or default_model
    system = zahtjev.system_prompt or DEFAULT_SYSTEM

    stream = await klijent.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": zahtjev.prompt},
        ],
        temperature=0.7,
        max_tokens=300,
        stream=True,
    )

    async for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            payload = json.dumps({"token": delta}, ensure_ascii=False)
            yield f"data: {payload}\n\n"

    yield "data: [DONE]\n\n"


@app.post("/api/stream")
async def stream_chat(zahtjev: StreamRequest):
    """Streaming odgovor preko Server-Sent Events."""
    return StreamingResponse(
        stream_generator(zahtjev),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
