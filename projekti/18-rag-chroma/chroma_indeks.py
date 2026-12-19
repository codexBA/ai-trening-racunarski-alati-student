"""
Chroma indeks i semantička pretraga.

Šta je embedding?
  Embedding model pretvori rečenicu u listu brojeva (vektor).
  Rečenice sličnog značenja dobiju slične vektore.
  Zato upit "ista šifra svuda" može naći odlomak u kojem piše "lozinka",
  iako te dvije fraze nemaju iste riječi.

Šta je Chroma?
  Chroma je baza koja čuva te vektore i na upit vrati najbliže odlomke.
  U ovom kursu Chroma radi u Dockeru na portu 8000.
  Python klijent lokalno računa embedding, a Chroma čuva i poredi vektore.

Razlika od 16-rag-pdf:
  16 broji iste riječi. Ovdje se poredi značenje.
"""

import os

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

# Posebno ime kolekcije, da se ne pomiješa sa projektom 15 (bih_resursi).
KOLEKCIJA_IME = "rag_chroma_18"

# Multilingual model: radi i za bosanski/hrvatski/srpski, ne samo engleski.
# Prvi put se skida sa interneta; kasnije ostaje na disku.
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

# Keš: model i kolekcija se prave jednom, ne pri svakom upitu.
_embedding_fn: SentenceTransformerEmbeddingFunction | None = None
_kolekcija = None


def get_embedding_function() -> SentenceTransformerEmbeddingFunction:
    """Vrati embedding model. Prvi poziv može potrajati dok se model učita."""
    global _embedding_fn
    if _embedding_fn is None:
        _embedding_fn = SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL)
    return _embedding_fn


def get_client() -> chromadb.HttpClient:
    """Poveži se na Chroma u Dockeru. Ako Docker nije pokrenut, javi jasnu grešku."""
    host = os.getenv("CHROMA_HOST", "localhost")
    port = int(os.getenv("CHROMA_PORT", "8000"))
    try:
        client = chromadb.HttpClient(host=host, port=port)
        client.heartbeat()
        return client
    except Exception as exc:
        raise RuntimeError(
            f"ChromaDB nije dostupan na {host}:{port}. "
            f"Pokrenite: cd docker/chroma && docker compose up -d"
        ) from exc


def get_kolekcija():
    """Vrati kolekciju. Ako ne postoji, Chroma je kreira."""
    global _kolekcija
    if _kolekcija is None:
        client = get_client()
        _kolekcija = client.get_or_create_collection(
            name=KOLEKCIJA_IME,
            embedding_function=get_embedding_function(),
        )
    return _kolekcija


def indeksiraj(dijelovi: list[str]) -> int:
    """
    Obriši staru kolekciju i upiši nove odlomke.
    Brisanje je bitno: ako novi PDF ima manje odlomaka, stari odlomci
    ne smiju ostati u bazi i pojaviti se u pretrazi.
    """
    global _kolekcija
    client = get_client()
    try:
        client.delete_collection(KOLEKCIJA_IME)
    except Exception:
        # Kolekcija možda još ne postoji — to nije greška za studente.
        pass
    _kolekcija = None

    col = get_kolekcija()
    ids = [str(i) for i in range(len(dijelovi))]
    # upsert: klijent lokalno napravi embedding za svaki odlomak,
    # zatim tekst + vektor pošalje Chromi.
    col.upsert(ids=ids, documents=dijelovi)
    return len(dijelovi)


def pretrazi(upit: str, top_k: int = 3) -> list[dict]:
    """
    Semantička pretraga.
    upit se pretvori u vektor, Chroma vrati top_k najbližih odlomaka.
    udaljenost: manja vrijednost znači sličnije značenje.
    """
    col = get_kolekcija()
    # Ako je kolekcija prazna, n_results ne smije biti veći od broja zapisa.
    broj = col.count()
    if broj == 0:
        return []
    n_results = min(top_k, broj)
    rez = col.query(query_texts=[upit], n_results=n_results)

    pronadeni: list[dict] = []
    docs = rez.get("documents", [[]])[0]
    distances = rez.get("distances", [[]])[0]
    for tekst, udaljenost in zip(docs, distances):
        pronadeni.append({
            "tekst": tekst,
            "udaljenost": round(float(udaljenost), 4),
        })
    return pronadeni
