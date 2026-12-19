"""
Mini-projekat: najosnovniji RAG.

RAG su tri koraka, ovim redom:
    1. Retrieval    — vektorska baza vrati odlomke najblize pitanju
    2. Augmentation — ti odlomci se nalijepe u poruku modelu
    3. Generation   — model napise odgovor citajuci samo taj tekst

Baza nije Chroma i nije SQL. Baza je lista u vector_store.py:
svaki element je tekst plus vektor (brojevi dobijeni brojanjem rijeci).

Pokretanje (iz ovog foldera, uz aktiviran .venv):
    python -m uvicorn main:app --reload --port 8023

Web:     http://127.0.0.1:8023
Swagger: http://127.0.0.1:8023/docs
Baza:    http://127.0.0.1:8023/api/baza
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

from vector_store import VectorStore

load_dotenv()

port = int(os.getenv("APP_PORT", "8023"))
TOP_K = 2
KNOWLEDGE_PATH = Path(__file__).with_name("knowledge.txt")

# Lista se pravi jednom, kad se modul ucita. Restart servera ponovo cita knowledge.txt.
STORE = VectorStore(KNOWLEDGE_PATH)

SYSTEM = (
    "Ti si asistent na univerzitetskom kursu. "
    "Odgovaraj SAMO na osnovu KONTEKSTA. "
    "Ako odgovor nije u kontekstu, reci: U dokumentu nemam tu informaciju. "
    "Odgovori jednom ili dvjema recenicama na bosanskom."
)

app = FastAPI(
    title="Mini — RAG",
    description=(
        "Pretraga je kosinus nad vektorima u memoriji. "
        "Generacija je obican chat poziv kojem su pronadjeni odlomci zalijepljeni u poruku."
    ),
    version="1.0.0",
)


def get_llm_client():
    """Vrati (klijent, ime modela) prema LLM_PROVIDER u .env."""
    provider = os.getenv("LLM_PROVIDER", "deepseek").strip().lower()

    if provider == "deepseek":
        api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        if not api_key or api_key == "sk-vas-kljuc-ovdje":
            raise RuntimeError("U .env postavite DEEPSEEK_API_KEY")
        client = AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1")
        return client, "deepseek-chat"

    if provider == "ollama":
        url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        model = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
        client = AsyncOpenAI(api_key="ollama", base_url=f"{url}/v1")
        return client, model

    raise RuntimeError(f"Nepoznat LLM_PROVIDER: {provider!r}")


class Hit(BaseModel):
    tekst: str
    slicnost: float
    rijeci: list[dict]


class SearchResponse(BaseModel):
    rijeci_upita: list[dict]
    pronadeno: list[Hit]


class ChatRequest(BaseModel):
    poruka: str = Field(min_length=1, examples=["Gdje je Stari most?"])


class ChatResponse(SearchResponse):
    odgovor: str


def retrieve(question: str) -> SearchResponse:
    """Samo pretraga. Model se ne zove. Skor 0 znaci: nijedna poznata rijec se ne poklapa."""
    return SearchResponse(
        rijeci_upita=STORE.query_words(question),
        pronadeno=STORE.search(question, top_k=TOP_K),
    )


async def answer(client, model: str, question: str) -> ChatResponse:
    """Retrieval, pa augmentation, pa generation."""
    found = retrieve(question)
    useful = [hit for hit in found.pronadeno if hit.slicnost > 0]

    if useful:
        context = "\n\n---\n\n".join(hit.tekst for hit in useful)
    else:
        context = "(nema odlomka sa slicnoscu vecom od 0)"

    # Augmentation: pitanje i odlomci su jedna user poruka. Model nema drugi kanal.
    user_message = f"KONTEKST:\n{context}\n\nPITANJE: {question}"

    completion = await client.chat.completions.create(
        model=model,
        temperature=0,
        max_tokens=300,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_message},
        ],
    )
    text = (completion.choices[0].message.content or "").strip()
    return ChatResponse(
        odgovor=text,
        rijeci_upita=found.rijeci_upita,
        pronadeno=found.pronadeno,
    )


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/uputstvo")
def guide():
    return FileResponse("uputstvo.html")


@app.get("/api/baza")
def database():
    """Cijela 'baza': vokabular, dimenzija i svaki vektor. Nema modela."""
    snap = STORE.snapshot()
    snap["fajl"] = KNOWLEDGE_PATH.name
    snap["top_k"] = TOP_K
    return snap


@app.get("/api/pretraga", response_model=SearchResponse)
def search(q: str = Query(min_length=1, examples=["Stari most"])):
    """Kosinusna pretraga bez generacije. Radi i kad API kljuc nije postavljen."""
    return retrieve(q)


@app.post("/api/chat", response_model=ChatResponse)
async def chat(body: ChatRequest):
    """Puni RAG: pretraga + odgovor modela."""
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        return await answer(client, model, body.poruka)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=port, reload=True)
