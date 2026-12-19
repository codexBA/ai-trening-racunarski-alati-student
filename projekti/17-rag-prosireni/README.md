# RAG prošireni

RAG nad opštim `.txt` i `.pdf` fajlovima iz `podaci/` (`svakodnevni_zivot.txt`, `internet_osnove.txt`, `digitalni_alati.pdf`). Uz odlomak ide izvor, bod je od 0 do 1, a model treba navesti dokument iz kojeg je odgovor.

**Port:** 8016  
**Uputstvo:** [uputstvo.html](uputstvo.html)

## Pokretanje

Iz ovog foldera, u PowerShellu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8016
```

Otvori http://127.0.0.1:8016

CLI: `python cli/chat.py --pretraga "backup"`  
Evaluacija pretrage: `python evaluacija.py`

Python i Mac: [../../docs/python-uputstvo.html](../../docs/python-uputstvo.html)  
Ollama: [../../docs/ollama-uputstvo.html](../../docs/ollama-uputstvo.html)
