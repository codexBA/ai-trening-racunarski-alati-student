"""
Projekat 18 — RAG sa Chromom i embeddingom.

Isti RAG tok kao u 16-rag-pdf:
  Retrieval → Augmentation → Generation

Razlika je samo u Retrieval koraku:
  16 broji iste riječi.
  18 pretvori pitanje i odlomke u vektore i u Chromi traži slično značenje.

Tok pri startu:
  1. dokument.py učita TXT ili PDF i napravi odlomke
  2. chroma_indeks.py odlomke pretvori u vektore i spremi u Chroma
  3. student pita, Chroma vrati slične odlomke, LLM napiše odgovor

Pokretanje: uvicorn main:app --reload --port 8008
Preduslov: docker/chroma na portu 8000
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

import dokument
from chroma_indeks import indeksiraj, pretrazi

UPLOAD_DIR = dokument.DOKUMENT_PATH.parent / "ucitani"
MAX_PDF_BAJTOVA = 10 * 1024 * 1024

load_dotenv()

# Koliko odlomaka ide u prompt. Više odlomaka = više konteksta, ali i više šuma.
TOP_K = 3

SYSTEM = (
    "Ti si asistent na univerzitetskom kursu o AI. "
    "Odgovaraj SAMO na osnovu KONTEKSTA ispod. "
    "Ako odgovor nije u kontekstu, reci: 'U dokumentu nemam tu informaciju.' "
    "Odgovaraj kratko na bosanskom (maksimalno 4 rečenice)."
)


def indeksiraj_trenutni_dokument() -> int:
    """Uzmi odlomke iz memorije i ponovo ih upiši u Chroma."""
    return indeksiraj(dokument.DIJELOVI)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pri pokretanju servera indeksiraj podrazumijevani dokument."""
    print(f"Indeksiranje {len(dokument.DIJELOVI)} odlomaka u Chroma...")
    broj = indeksiraj_trenutni_dokument()
    print(f"Gotovo — {broj} odlomaka u kolekciji.")
    yield


app = FastAPI(title="Projekat 18 — RAG Chroma", version="1.0.0", lifespan=lifespan)


def get_llm_client():
    """DeepSeek ili Ollama, zavisno od .env. Isti obrazac kao u 16-rag-pdf."""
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


async def pitaj_rag(
    client, model: str, pitanje: str, temperatura: float
) -> tuple[str, list[dict]]:
    """
    Cijeli RAG korak:
      1. Retrieval — Chroma vrati slične odlomke
      2. Augmentation — odlomci uđu u prompt
      3. Generation — LLM odgovori samo iz tog konteksta
    """
    pronadeni = pretrazi(pitanje, top_k=TOP_K)

    if pronadeni:
        kontekst = "\n\n---\n\n".join(d["tekst"] for d in pronadeni)
        user_sadrzaj = f"KONTEKST:\n{kontekst}\n\nPITANJE: {pitanje}"
    else:
        user_sadrzaj = f"KONTEKST:\n(nema pronađenih odlomaka)\n\nPITANJE: {pitanje}"

    odgovor = await client.chat.completions.create(
        model=model,
        temperature=temperatura,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_sadrzaj},
        ],
    )
    tekst = (odgovor.choices[0].message.content or "").strip()
    return tekst, pronadeni


class ChatRequest(BaseModel):
    poruka: str = Field(min_length=1)
    temperatura: float = Field(default=0.3, ge=0.0, le=1.5)


class ChatResponse(BaseModel):
    odgovor: str
    pronadeni_dijelovi: list[dict]


@app.get("/")
async def root():
    """Početna stranica."""
    return FileResponse("static/index.html")


@app.get("/upload")
async def upload_stranica():
    """Upload PDF-a. Poslije uploada isti /api/pretraga i /api/chat."""
    return FileResponse("static/upload.html")


@app.get("/api/info")
async def info():
    """Ime dokumenta i broj odlomaka — provjera da se fajl učitao."""
    return {
        "dokument": dokument.DOKUMENT_PATH.name,
        "broj_dijelova": len(dokument.DIJELOVI),
        "top_k": TOP_K,
        "pretraga": "chroma-embedding",
    }


@app.post("/api/upload")
async def upload_pdf(fajl: UploadFile = File(...)):
    """
    Primi PDF, sačuvaj u podaci/ucitani/, napravi odlomke,
    zatim obriši staru Chroma kolekciju i indeksiraj nove odlomke.
    """
    ime = Path(fajl.filename or "").name
    if not ime.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Pošaljite fajl sa nastavkom .pdf")

    sadrzaj = await fajl.read()
    if not sadrzaj:
        raise HTTPException(status_code=400, detail="Fajl je prazan")
    if len(sadrzaj) > MAX_PDF_BAJTOVA:
        raise HTTPException(status_code=400, detail="PDF je veći od 10 MB")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    odrediste = UPLOAD_DIR / ime
    odrediste.write_bytes(sadrzaj)

    try:
        dokument.postavi_dokument(odrediste)
        indeksiraj_trenutni_dokument()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "dokument": dokument.DOKUMENT_PATH.name,
        "broj_dijelova": len(dokument.DIJELOVI),
        "top_k": TOP_K,
    }


@app.get("/api/pretraga")
async def pretraga(q: str = Query(..., min_length=1)):
    """Samo retrieval, bez LLM-a. Radi i bez API ključa, ali treba Chroma."""
    try:
        pronadeni = pretrazi(q, top_k=TOP_K)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Chroma greška: {exc}") from exc
    return {"upit": q, "pronadeni_dijelovi": pronadeni}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(zahtjev: ChatRequest):
    """Puni RAG: Chroma pretraga + odgovor modela."""
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        odgovor, pronadeni = await pitaj_rag(
            client, model, zahtjev.poruka, zahtjev.temperatura
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM greška: {exc}") from exc

    return ChatResponse(odgovor=odgovor, pronadeni_dijelovi=pronadeni)
