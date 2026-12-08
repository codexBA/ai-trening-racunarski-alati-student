# Instalacija — dan7-chroma-pretraga

## 1. ChromaDB (obavezno)

```powershell
cd docker\chroma
docker compose up -d
curl http://localhost:8000/api/v1/heartbeat
```

## 2. Python okruženje

```powershell
cd projekti\dan7-chroma-pretraga
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Prvi `pip install` preuzima `sentence-transformers` model (~400 MB) — može potrajati.

## 3. Konfiguracija

```powershell
copy .env.example .env
```

## 4. Pokretanje

```powershell
uvicorn main:app --reload --port 8007
```

Detalji: [uputstvo.html](uputstvo.html) i [docs/dan7.html](../../docs/dan7.html).
