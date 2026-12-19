# Instalacija — 16-rag-pdf

## 1. Python okruženje

```powershell
cd projekti\16-rag-pdf
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Konfiguracija

```powershell
Copy-Item .env.example .env
```

U `.env` postavite `DEEPSEEK_API_KEY` ili `LLM_PROVIDER=ollama`.

## 3. Pokretanje

```powershell
python -m uvicorn main:app --reload --port 8006
```

Detalji i PDF koraci: [uputstvo.html](uputstvo.html). Python i Mac: [docs/python-uputstvo.html](../../docs/python-uputstvo.html).
