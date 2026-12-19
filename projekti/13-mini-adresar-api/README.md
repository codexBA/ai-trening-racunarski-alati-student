# Mini Adresar API — Function Calling s zasebnim REST servisom

## Svrha

Projekat demonstrira **function calling** s **dva odvojena servisa**:

| Servis | Port | Uloga |
|--------|------|-------|
| **Adresar API** (`api/`) | **8020** | REST servis koji čita `data/korisnici.json` |
| **AI Agent** (`agent/`) | **8021** | Chat UI, `/api/ask`, function calling petlja |

Isti pedagogijski obrazac kao [`12-mini-adresar`](../12-mini-adresar/) (monolit sa sim-API-jem), ali s **pravim HTTP** između procesa — kao [`dan4-prognoza`](../dan4-prognoza/) + Open-Meteo.

## Pedagoški cilj

- Razumjeti razdvajanje agenta i backend API-ja
- Definisati alate `lookup_person` i `list_people` s JSON schema
- Pokrenuti dva uvicorn procesa (ili Docker Compose)
- Usporediti monolit (`12-mini-adresar`) i split arhitekturu (`13-mini-adresar-api`)

## Quick Start (ručno — dva terminala)

```powershell
cd projekti\13-mini-adresar-api
copy .env.example .env
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Terminal 1 — Adresar API (prvo!):**
```powershell
cd api
uvicorn main:app --reload --port 8020
```

**Terminal 2 — AI Agent:**
```powershell
cd agent
uvicorn main:app --reload --port 8021
```

Browser: **http://localhost:8021** | Uputstvo: **http://localhost:8021/uputstvo**

## Docker (opcionalno)

```powershell
cd projekti\13-mini-adresar-api
copy .env.example .env
docker-compose up --build
```

## CLI

```powershell
# Direktni test adresar API-ja (API mora raditi na 8020)
cd api
python cli/lookup_direct.py Emin
python cli/lookup_direct.py --list

# AI agent s function calling (API + agent moraju raditi)
cd agent
python cli/adresar_agent.py
```

## API endpointi

### Adresar API (port 8020)

| Endpoint | Opis |
|----------|------|
| `GET /zdravlje` | Health check |
| `GET /osobe` | Lista svih osoba |
| `GET /osoba/{ime}` | Lookup po imenu |

Swagger: **http://localhost:8020/docs**

### AI Agent (port 8021)

| Endpoint | Opis |
|----------|------|
| `POST /api/ask` | Stateless pitanje + function calling + tool_trace |
| `GET /api/tools` | Definicija alata |
| `GET /api/config` | URL adresar API-ja (za frontend direktni test) |
| `GET /uputstvo` | HTML vodič |

Swagger: **http://localhost:8021/docs**

## Struktura projekta

```
13-mini-adresar-api/
├── agent/                 # AI asistent (port 8021)
│   ├── main.py
│   ├── tools/adresar.py   # httpx → adresar API
│   ├── static/
│   └── cli/adresar_agent.py
├── api/                   # Adresar REST servis (port 8020)
│   ├── main.py
│   ├── data_store.py
│   ├── data/korisnici.json
│   └── cli/lookup_direct.py
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── uputstvo.html
```

## Usporedba s 12-mini-adresar

| Aspekt | 12-mini-adresar | 13-mini-adresar-api |
|--------|--------------|------------------|
| Procesi | 1 (monolit) | 2 (agent + API) |
| Port | 8019 | 8020 + 8021 |
| Adresar podaci | `sim_api.py` u istom app-u | Zaseban `api/main.py` |
| Env varijabla | `SIM_API_BASE_URL` | `ADRESAR_API_BASE_URL` |

## Česte greške

- **Adresar API timeout** — pokrenite API na portu 8020 prije agenta
- **Ollama mali model ne poziva alate** — koristite DeepSeek API
- **Direktni test u browseru ne radi** — provjerite CORS i da API radi

## Zaključci

Nakon ovog projekta razumijete function calling s pravim mikroservisnim razdvajanjem. Za jednostavniji monolit vidi [`12-mini-adresar`](../12-mini-adresar/); za vanjski API vidi [`dan4-prognoza`](../dan4-prognoza/).

---

Pripremio: **doc. dr. Erkan Islamović** | AI u praksi — Primjena LLM-ova i AI alata u IT-u
