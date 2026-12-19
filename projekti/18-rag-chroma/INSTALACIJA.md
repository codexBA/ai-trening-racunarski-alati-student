# Instalacija — 18-rag-chroma

## 1. ChromaDB (obavezno)

```powershell
cd docker\chroma
docker compose up -d
curl http://localhost:8000/api/v2/heartbeat
```

## 2. Python okruženje

```powershell
cd projekti\18-rag-chroma
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Prvi `pip install` skida `sentence-transformers` i prateće biblioteke. Prvi start servera može skinuti embedding model. Oba koraka mogu potrajati.

## 3. Konfiguracija

```powershell
Copy-Item .env.example .env
```

U `.env` postavite `DEEPSEEK_API_KEY` ili `LLM_PROVIDER=ollama`. `CHROMA_HOST` i `CHROMA_PORT` ostavite na `localhost` i `8000`.

## 4. Pokretanje

```powershell
python -m uvicorn main:app --reload --port 8008
```

Detalji, PDF koraci i objašnjenje koda: [uputstvo.html](uputstvo.html). Python i Mac: [docs/python-uputstvo.html](../../docs/python-uputstvo.html).
