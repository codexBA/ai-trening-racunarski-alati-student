# Poglavlje 7 — Projekat 1: Chroma semantička pretraga

Semantička pretraga nad `podaci/bih_resursi.txt` — ChromaDB + multilingual embeddings. **Bez LLM-a.**

## Preduslov: ChromaDB (Docker)

```powershell
cd docker\chroma
docker compose up -d
curl http://localhost:8000/api/v1/heartbeat
```

## Brzi start

```powershell
cd projekti\dan7-chroma-pretraga
copy .env.example .env
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8007
```

Web: http://localhost:8007  
CLI: `python cli/pretraga.py "elektrane na vodi"`

## Dokumentacija

- **Puni vodič:** [uputstvo.html](uputstvo.html)
- **Kurikulum dana:** [docs/dan7.html](../../docs/dan7.html)

## Šta radi

1. **Chunking** — `dokument.py` dijeli tekst na paragrafe
2. **Indeksiranje** — `chroma_indeks.py` vektorizira i sprema u Chroma (HttpClient)
3. **Pretraga** — upit se pretvara u vektor; Chroma vraća najsličnije odlomke

## Web + CLI

| Klijent | Svrha |
|---------|--------|
| `static/index.html` | Web pretraga s prikazom udaljenosti |
| `cli/pretraga.py` | Terminal bez browsera |

## Port

**8007** (ChromaDB: **8000**)

## Sljedeći korak

[dan7-rag-chroma](../dan7-rag-chroma/) — isti Chroma sloj + LLM (puni RAG).

---

Pripremio: **doc. dr. Erkan Islamović** | AI u praksi — Primjena LLM-ova i AI alata u IT-u
