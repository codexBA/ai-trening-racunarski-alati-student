# Mini — function calling

Najkraći primjer u kojem model **ne izvršava** Python. Model vrati ime funkcije i argumente. `main.py` funkciju pokrene i rezultat vrati modelu. Model iz toga napiše rečenicu.

Dvije funkcije, obje lokalne:

| Ime | Šta radi |
|-----|----------|
| `add_numbers(a, b)` | Zbir. Model nije kalkulator. |
| `current_time()` | Sat sa ovog računara. Model nema sat. |

Pitanje koje ne traži ni jedno ni drugo (npr. „Šta je funkcija u Pythonu?”) ide bez alata: jedan poziv modelu.

**Port:** 8022  
**Pun vodič:** [uputstvo.html](uputstvo.html) — kad server radi, i na http://127.0.0.1:8022/uputstvo

## Pokretanje

Iz ovog foldera, u PowerShellu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8022
```

U `.env` stavite `DEEPSEEK_API_KEY`. Za ovaj mini projekat DeepSeek je pouzdaniji od malog Ollama modela: mali model često ne vrati `tool_calls`, pa se funkcija nikad ne pozove.

- Web: http://127.0.0.1:8022
- Swagger: http://127.0.0.1:8022/docs
- Funkcija bez modela: http://127.0.0.1:8022/api/saberi?a=2&b=3
- Konzola: `python cli/chat.py`

## Rute

| Metoda | Putanja | Šta radi |
|--------|---------|----------|
| GET | `/` | Tri koraka na stranici |
| GET | `/api/saberi` | `add_numbers` bez modela |
| GET | `/api/vrijeme` | `current_time` bez modela |
| POST | `/api/chat` | Model odluči, Python izvrši, model napiše rečenicu |

Dalje od ovoga, kad alat zove drugi servis: `12-mini-adresar` i `dan4-prognoza`.
