# Šaljivi asistent

Chat s nekoliko persona. System prompt mijenja stil odgovora, temperatura mijenja kreativnost. Razgovor se ne pamti: svaki poziv šalje samo personu i trenutnu poruku.

**Port:** 8017  
**Uputstvo:** [uputstvo.html](uputstvo.html)

## Pokretanje

Iz ovog foldera, u PowerShellu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8017
```

Otvori http://127.0.0.1:8017

Isti chat iz terminala, dok server radi: `python test_cli.py`

Python i Mac: [../../docs/python-uputstvo.html](../../docs/python-uputstvo.html)  
Ollama: [../../docs/ollama-uputstvo.html](../../docs/ollama-uputstvo.html)
