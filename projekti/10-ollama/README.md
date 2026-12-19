# Ollama

Chat s lokalnim modelom. Stranica pokazuje status Ollame, vodi razgovor s historijom, može uporediti DeepSeek i Ollamu, i prikazuje odgovor token po token.

Chat radi bez DeepSeek ključa. Ključ treba samo za usporedbu.

**Port:** 8003  
**Uputstvo:** [uputstvo.html](uputstvo.html)

## Preduslov

Ollama mora raditi i model `llama3.2:1b` mora biti preuzet. Koraci: [../../docs/ollama-uputstvo.html](../../docs/ollama-uputstvo.html)

```powershell
ollama pull llama3.2:1b
```

## Pokretanje

Iz ovog foldera, u PowerShellu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8003
```

Otvori http://127.0.0.1:8003

CLI: `python cli/ollama_chat.py`

Python i Mac: [../../docs/python-uputstvo.html](../../docs/python-uputstvo.html)
