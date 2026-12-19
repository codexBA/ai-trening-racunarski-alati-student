"""
Poglavlje 6 — RAG Prošireni (multi-dokument + normalizirani bodovi)

Proširenje dan6-rag projekta:
  - Učitava opšte .txt i .pdf fajlove iz podaci/
  - Svaki odlomak nosi ime izvornog dokumenta
  - Bodovi su normalizirani (0.0–1.0) umjesto sirovog broja riječi
  - System prompt traži navođenje izvora u odgovoru

Glavni fajl koji povezuje pretragu teksta i LLM generaciju teksta preko FastAPI-ja.

Pokretanje: uvicorn main:app --reload --port 8016
"""

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

# Uvozimo vlastite module za učitavanje teksta i pretragu
from dokument import DIJELOVI
from pretraga import pronadi_relevantne

# Učitavamo varijable iz .env fajla (kao što su API ključevi i konfiguracija)
load_dotenv()

# Broj odlomaka koji će biti proslijeđen LLM-u kao kontekst
TOP_K = 3

# Sistemski prompt (System Prompt) - instruiše LLM kako treba da se ponaša.
# U proširenoj verziji izričito tražimo od LLM-a da navede IZVOR informacije.
SYSTEM = (
    "Ti si asistent na univerzitetskom kursu o AI. "
    "Odgovaraj SAMO na osnovu KONTEKSTA ispod. "
    "Ako odgovor nije u kontekstu, reci: 'U dokumentu nemam tu informaciju.' "
    "Na kraju odgovora navedi iz kojeg dokumenta je informacija (npr. svakodnevni_zivot.txt). "
    "Odgovaraj kratko na bosanskom (maksimalno 4 rečenice)."
)

# Kreiramo FastAPI instancu
app = FastAPI(title="Poglavlje 6 — RAG Prošireni", version="2.0.0")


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
        client = AsyncOpenAI(
            api_key=api_key, base_url="https://api.deepseek.com/v1"
        )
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
    RAG: pretraga → kontekst s izvorima → jedan LLM poziv.
    
    Args:
        client: Asinhroni OpenAI kompatibilni klijent.
        model: Naziv modela koji se koristi (npr. 'deepseek-chat').
        pitanje: Korisničko pitanje.
        temperatura: Parametar kreativnosti (0.0=fokusirano, veće=kreativnije).
        
    Returns:
        Tuple koji sadrži odgovor LLM-a (string) i listu pronađenih relevantnih odlomaka (za prikaz korisniku).
    """
    # 1. RETRIEVAL (Pretraga): Tražimo odlomke teksta koji najviše odgovaraju pitanju
    pronadeni = pronadi_relevantne(pitanje, DIJELOVI, top_k=TOP_K)

    # 2. PRIPREMA PROMPTA (Augmentation): Ubacujemo odlomke u prompt zajedno sa pitanjem
    if pronadeni:
        # Spajamo pronađene tekstove odvajajući ih linijama
        # Uz sam tekst sada LLM-u prosljeđujemo i naziv izvora te broj bodova!
        kontekst = "\n\n---\n\n".join(
            f"[Izvor: {d['izvor']}, bod: {d['bod']}]\n{d['tekst']}"
            for d in pronadeni
        )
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
    poruka: str = Field(min_length=1)
    # Temperatura se ograničava na razumne granice za QA taskove (0.0 do 1.5)
    temperatura: float = Field(default=0.3, ge=0.0, le=1.5)


class ChatResponse(BaseModel):
    odgovor: str
    pronadeni_dijelovi: list[dict]
    # Dodan podatak u odgovoru kako bi klijent znao po koliko fajlova smo pretraživali
    broj_dokumenata: int


@app.get("/")
async def root():
    """Servira početnu HTML stranicu (frontend)."""
    return FileResponse("static/index.html")


@app.get("/api/info")
async def info():
    """
    Vraća osnovne informacije o RAG sistemu korisne za debagovanje.
    Npr: koji fajlovi se čitaju i na koliko dijelova su podijeljeni.
    """
    # Izdvajamo set svih jedinstvenih izvora
    izvori = sorted({d["izvor"] for d in DIJELOVI})
    return {
        "dokumenti": izvori,
        "broj_dijelova": len(DIJELOVI),
        "top_k": TOP_K,
    }


@app.get("/api/pretraga")
async def pretraga(q: str = Query(..., min_length=1)):
    """
    Samo retrieval — bez LLM poziva.
    Ovaj endpoint omogućava samo pretragu teksta, koristan je za testiranje algoritma pretrage.
    """
    pronadeni = pronadi_relevantne(q, DIJELOVI, top_k=TOP_K)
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

    # Izdvajamo ukupan broj dokumenata koje naša baza poznaje
    izvori = sorted({d["izvor"] for d in DIJELOVI})
    return ChatResponse(
        odgovor=odgovor,
        pronadeni_dijelovi=pronadeni,
        broj_dokumenata=len(izvori),
    )
