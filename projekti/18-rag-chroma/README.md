# RAG — Chroma i embedding

RAG nad jednim TXT ili PDF dokumentom. Pretraga koristi embedding i Chroma bazu, pa nalazi odlomke sličnog značenja, ne samo iste riječi. Na startu čita `podaci/svakodnevni_zivot.txt`. PDF se učitava na http://127.0.0.1:8008/upload.

Prije Pythona pokrenite Chroma: `docker compose up -d` u `docker/chroma`.

**Port:** 8008  
**Uputstvo:** [uputstvo.html](uputstvo.html)

## Pokretanje

Iz korijena, Chroma:

```powershell
cd docker\chroma
docker compose up -d
```

Zatim iz ovog foldera:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8008
```

Otvori http://127.0.0.1:8008  
Upload PDF: http://127.0.0.1:8008/upload

CLI: `python cli/chat.py --pretraga "ista šifra svuda"` ili `python cli/chat.py --poruka "..."`

Python i Mac: [../../docs/python-uputstvo.html](../../docs/python-uputstvo.html)  
Ollama: [../../docs/ollama-uputstvo.html](../../docs/ollama-uputstvo.html)
