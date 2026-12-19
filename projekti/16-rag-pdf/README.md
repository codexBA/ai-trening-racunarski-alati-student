# RAG — TXT ili PDF

Keyword RAG nad jednim dokumentom. Na startu čita `podaci/svakodnevni_zivot.txt`. PDF se učitava stranicom http://127.0.0.1:8006/upload ili izmjenom putanje u `dokument.py`.

**Port:** 8006  
**Uputstvo:** [uputstvo.html](uputstvo.html)

## Pokretanje

Iz ovog foldera, u PowerShellu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8006
```

Otvori http://127.0.0.1:8006  
Upload PDF: http://127.0.0.1:8006/upload

CLI: `python cli/chat.py --pretraga "biblioteka"` ili `python cli/chat.py --poruka "..."`

Python i Mac: [../../docs/python-uputstvo.html](../../docs/python-uputstvo.html)  
Ollama: [../../docs/ollama-uputstvo.html](../../docs/ollama-uputstvo.html)
