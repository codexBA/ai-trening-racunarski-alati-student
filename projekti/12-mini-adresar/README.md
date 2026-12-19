# Mini Adresar — Function Calling s lokalnim sim-API-jem

## Svrha

Mali projekat koji demonstrira **function calling** s **simuliranim vanjskim API-jem**: AI odgovara na pitanja poput *"Gdje radi Emin?"* ili *"Gdje živi Amra?"* pozivajući HTTP alate koji čitaju podatke iz lokalnog JSON adresara.

Komplement [`dan4-prognoza`](../dan4-prognoza/) — isti tool-use pattern, ali bez interneta (Open-Meteo zamijenjen lokalnim sim-API-jem).

## Pedagoški cilj

- Razumjeti da LLM ne čita JSON direktno — alat poziva HTTP API
- Definisati alate `lookup_person` i `list_people` s JSON schema
- Implementirati stateless chat (bez historije na serveru)
- Usporediti sim-API (`localhost/sim-api`) s pravim vanjskim API-jem u dan4

## Dva klijenta

| Klijent | Lokacija | Namjena |
|---------|----------|---------|
| **Web** | port **8019** | Chat UI, tool trace, direktni test sim-API |
| **CLI Agent** | `cli/adresar_agent.py` | Terminal chat s `[TOOL CALL]` trace-om |
| **CLI Direct** | `cli/lookup_direct.py` | Test sim-API bez AI |

Vodič (teorija Poglavlja 4 + walkthrough koda): [uputstvo.html](uputstvo.html)

## Quick Start

```powershell
cd projekti\12-mini-adresar
copy .env.example .env
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8019
```

Browser: **http://localhost:8019**

## CLI

```powershell
# Direktni sim-API (server mora raditi)
python cli/lookup_direct.py Emin
python cli/lookup_direct.py --list

# AI agent s function calling
python cli/adresar_agent.py
```

## API

| Endpoint | Opis |
|----------|------|
| `POST /api/ask` | Stateless pitanje + function calling + tool_trace |
| `GET /api/tools` | Definicija alata |
| `GET /sim-api/osoba/{ime}` | Simulirani vanjski API — lookup |
| `GET /sim-api/osobe` | Lista svih osoba |
| `GET /sim-api/zdravlje` | Health check |

## Struktura projekta

```
12-mini-adresar/
├── main.py              # FastAPI + TOOLS + run_tool_loop
├── sim_api.py           # Simulirani vanjski API rute
├── data_store.py        # JSON učitavanje i pretraga
├── data/korisnici.json  # 10 fiktivnih osoba
├── tools/adresar.py     # httpx → sim-api + execute_tool()
├── cli/                 # Agent i direktni lookup
├── static/              # Stateless chat UI
├── notebooks/           # Jupyter walkthrough
└── uputstvo.html        # Detaljno uputstvo
```

## Ključni koncepti

- **Sim-API** — HTTP rute unutar iste aplikacije koje simuliraju vanjski servis
- **Stateless chat** — svaki `/api/ask` šalje samo `system + user` (kao dan2-saljivi-asistent)
- **tool_trace** — vidljiv trag koji alate je AI pozvao

## Česte greške

- **Ollama mali model ne poziva alate** — koristite DeepSeek API
- **Sim-API timeout u CLI** — pokrenite `uvicorn` na portu 8019 prije `lookup_direct.py`
- **AI izmišlja podatke** — provjerite system prompt i da li je `tool_trace` prazan

## Zaključci

Nakon ovog projekta razumijete function calling bez ovisnosti o internetu. Sljedeći korak: [`dan4-prognoza`](../dan4-prognoza/) s pravim Open-Meteo API-jem (isti stateless `/api/ask` obrazac).

---

Pripremio: **doc. dr. Erkan Islamović** | AI u praksi — Primjena LLM-ova i AI alata u IT-u
