# Docker konfiguracije — AI u praksi

Ovaj folder sadrži **zasebne podfoldere** za svaki Docker servis koji se koristi na kursu.
Svaki folder sadrži jedan `docker-compose.yml` koji se pokreće standardnom komandom
`docker compose up -d` — bez ikakvih dodatnih parametara.

---

## Struktura foldera

```
docker/
├── ollama/          ← Samo Ollama LLM server         (port 11434)
│   └── docker-compose.yml
├── chroma/          ← Samo ChromaDB vektorska baza    (port 8000)
│   └── docker-compose.yml
└── full/            ← Ollama + ChromaDB zajedno
    └── docker-compose.yml
```

---

## Koji folder, za koje poglavlje i zašto

| Folder | Servisi | Koristi se za |
|---|---|---|
| `docker/ollama/` | Ollama | **Poglavlje 1** (tokeni, temperatura), **Poglavlje 3** (Ollama projekat) |
| `docker/chroma/` | ChromaDB | RAG / vektorizacija projekti |
| `docker/full/` | Ollama + ChromaDB | **Poglavlje 2** (Film Chat), Poglavlje 4 (Prognoza), predavački računar |

---

## Kako pokrenuti

**Važno: `cd` u odgovarajući folder, pa `docker compose up -d`.**

```powershell
# Poglavlje 1 / Poglavlje 3 — samo Ollama
cd docker/ollama
docker compose up -d

# Poglavlje 2 — Ollama + ChromaDB
cd docker/full
docker compose up -d

# Samo ChromaDB
cd docker/chroma
docker compose up -d
```

---

## A relacijska baza?

Ne treba je pokretati u Dockeru. Projekti koji rade sa SQL-om (npr. `dan7-finale/2-sql-api`) koriste **SQLite** —
baza je jedan fajl koji Python kreira automatski (modul `sqlite3` je ugrađen u Python).

---

## Zaustavljanje i čišćenje

```powershell
# Iz foldera koji je pokrenut:
docker compose down           # Zaustavi kontejnere, ČUVA volumene (podatke)
docker compose down -v        # Zaustavi + obriši volumene (NEPOVRATNO!)
docker compose logs -f        # Praćenje logova uživo
docker compose ps             # Status kontejnera u ovom composeu
```

---

## Pregled portova

| Servis | Port | URL |
|---|---|---|
| Ollama | 11434 | http://localhost:11434 |
| ChromaDB | 8000 | http://localhost:8000 |

---

Pripremio: **doc. dr. Erkan Islamović** | AI u praksi — Primjena LLM-ova i AI alata u IT-u
