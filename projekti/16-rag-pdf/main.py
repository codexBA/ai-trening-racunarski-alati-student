"""
Poglavlje 6 — RAG (keyword pretraga + LLM)

Glavni fajl koji povezuje pretragu teksta i LLM generaciju teksta preko FastAPI-ja.

Tok RAG (Retrieval-Augmented Generation) sistema:
  1. Korisnik postavi pitanje (kroz API ili web interfejs).
  2. Python (pretraga.py) pronađe relevantne odlomke iz trenutnog TXT ili PDF dokumenta koristeći keyword pretragu (Retrieval korak).
  3. LLM-u šaljemo prompt koji sadrži i kontekst (pronađene odlomke) i originalno pitanje.
  4. LLM odgovara SAMO na osnovu dostavljenog konteksta, izbjegavajući halucinacije (Generation korak).

Pokretanje: uvicorn main:app --reload --port 8006
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

# Uvozimo vlastite module za učitavanje teksta i pretragu
import dokument
from pretraga import pronadi_relevantne

UPLOAD_DIR = dokument.DOKUMENT_PATH.parent / "ucitani"
MAX_PDF_BAJTOVA = 10 * 1024 * 1024

# Učitavamo varijable iz .env fajla (kao što su API ključevi i konfiguracija)
load_dotenv()

# Broj odlomaka koji će biti proslijeđen LLM-u kao kontekst
TOP_K = 2

# Sistemski prompt (System Prompt) - instruiše LLM kako treba da se ponaša i štiti od halucinacija.
# Jako je bitno naglasiti mu da koristi SAMO proslijeđeni kontekst.
SYSTEM = (
    "Ti si asistent na univerzitetskom kursu o AI. "
    "Odgovaraj SAMO na osnovu KONTEKSTA ispod. "
    "Ako odgovor nije u kontekstu, reci: 'U dokumentu nemam tu informaciju.' "
    "Odgovaraj kratko na bosanskom (maksimalno 4 rečenice)."
)

# Kreiramo FastAPI instancu
app = FastAPI(title="Poglavlje 6 — RAG", version="1.0.0")

# Odlomci su učitani u dokument.py. Ovo je "baza" u ovom jednostavnom primjeru.


def get_llm_client():
    """
    Povezuje se na odgovarajući LLM API (DeepSeek ili lokalni Ollama)
    na osnovu konfiguracije iz .env fajla.
    """
    # Čitamo kojeg LLM provajdera želimo, podrazumijeva 'deepseek'
    provider = os.getenv("LLM_PROVIDER", "deepseek").strip().lower()

    if provider == "deepseek":
        api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        if not api_key or api_key == "sk-vas-kljuc-ovdje":
            raise RuntimeError("U .env postavite DEEPSEEK_API_KEY")
        # Inicijaliziramo OpenAI klijent sa DeepSeek API adresom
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
    Glavna RAG logika. Kombinuje pretragu (Retrieval) i generaciju odgovora (Generation).
    
    Args:
        client: Asinhroni OpenAI kompatibilni klijent.
        model: Naziv modela koji se koristi (npr. 'deepseek-chat').
        pitanje: Korisničko pitanje.
        temperatura: Parametar kreativnosti (0.0=fokusirano, veće=kreativnije).
        
    Returns:
        Tuple koji sadrži odgovor LLM-a (string) i listu pronađenih relevantnih odlomaka (za prikaz korisniku).
    """
    # 1. RETRIEVAL (Pretraga): Tražimo odlomke teksta koji najviše odgovaraju pitanju
    pronadeni = pronadi_relevantne(pitanje, dokument.DIJELOVI, top_k=TOP_K)

    # 2. PRIPREMA PROMPTA (Augmentation): Ubacujemo odlomke u prompt zajedno sa pitanjem
    if pronadeni:
        # Spajamo pronađene tekstove odvajajući ih linijama
        kontekst = "\n\n---\n\n".join(d["tekst"] for d in pronadeni)
        user_sadrzaj = f"KONTEKST:\n{kontekst}\n\nPITANJE: {pitanje}"
    else:
        # Ako pretraga nije ništa našla, eksplicitno mu to naglašavamo
        user_sadrzaj = (
            f"KONTEKST:\n(nema pronađenih odlomaka)\n\nPITANJE: {pitanje}"
        )

    # 3. GENERATION (Generacija odgovora): Pozivamo LLM
    odgovor = await client.chat.completions.create(
        model=model,
        temperature=temperatura,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_sadrzaj},
        ],
    )
    # Izdvajamo samo tekst odgovora iz dobijenog JSON odgovora
    tekst = (odgovor.choices[0].message.content or "").strip()
    return tekst, pronadeni


# Pydantic modeli za validaciju JSON ulaza i izlaza FastAPI endpointa
class ChatRequest(BaseModel):
    # Korisnik mora poslati barem 1 karakter u poruci
    poruka: str = Field(min_length=1) # Field ovdje sluzi da provjeri da li je poruka validna (ima bar 1 karakter)
    # Temperatura se ograničava na razumne granice za QA taskove (0.0 do 1.5)
    # Field ovdje sluzi da provjeri da li je temperatura validna (od 0.0 do 1.5) i le znaci less then or equal to, 
    # ge znaci greater than or equal to 
    temperatura: float = Field(default=0.3, ge=0.0, le=1.5)    


class ChatResponse(BaseModel):
    odgovor: str
    pronadeni_dijelovi: list[dict]


@app.get("/")
async def root():
    """Servira početnu HTML stranicu (frontend)."""
    return FileResponse("static/index.html")


@app.get("/upload")
async def upload_stranica():
    """Stranica za upload PDF-a. Koristi isti API za pretragu i chat."""
    return FileResponse("static/upload.html")


@app.get("/api/info")
async def info():
    """
    Vraća osnovne informacije o RAG sistemu korisne za debagovanje.
    Npr: koji fajl se čita i na koliko dijelova je podijeljen.
    """
    return {
        "dokument": dokument.DOKUMENT_PATH.name,
        "broj_dijelova": len(dokument.DIJELOVI),
        "top_k": TOP_K,
    }


@app.post("/api/upload")
async def upload_pdf(fajl: UploadFile = File(...)):
    """
    Prima PDF iz browsera, sačuva ga u podaci/ucitani/ i učita odlomke.
    Poslije toga /api/pretraga i /api/chat rade nad tim PDF-om.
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
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "dokument": dokument.DOKUMENT_PATH.name,
        "broj_dijelova": len(dokument.DIJELOVI),
        "top_k": TOP_K,
    }


@app.get("/api/pretraga")
async def pretraga(q: str = Query(..., min_length=1)):
    """
    Ovaj endpoint omogućava samo pretragu teksta, bez poziva LLM-a.
    Koristan je za testiranje algoritma pretrage (da li nam se uopšte vraćaju pravi rezultati?).
    """
    pronadeni = pronadi_relevantne(q, dokument.DIJELOVI, top_k=TOP_K)
    return {"upit": q, "pronadeni_dijelovi": pronadeni}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(zahtjev: ChatRequest):
    """
    Glavni RAG endpoint. Prima zahtjev sa pitanjem, delegira rad 'pitaj_rag' funkciji,
    i vraća rezultat.
    """
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        # Status code 503 označava 'Service Unavailable' (npr. neispravan API ključ)
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        odgovor, pronadeni = await pitaj_rag(
            client, model, zahtjev.poruka, zahtjev.temperatura
        )
    except Exception as exc:
        # Status code 502 označava 'Bad Gateway' (greška u komunikaciji sa LLM API serverom)
        raise HTTPException(status_code=502, detail=f"LLM greška: {exc}") from exc

    return ChatResponse(odgovor=odgovor, pronadeni_dijelovi=pronadeni)
