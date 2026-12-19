# Python, Ollama i DeepSeek — studentski primjeri

Kratki vodič kroz repozitorij: uvodni primjeri u korijenu i vježbe u `projekti/`. Folderi u `projekti/` imaju prefiks `1-`, `2-`, … od najjednostavnijeg do najkompleksnijeg.

Priprema računara:

- [docs/python-uputstvo.html](docs/python-uputstvo.html) — šta je Python, šta je venv, pokretanje na Windowsu i na Macu
- [docs/ollama-uputstvo.html](docs/ollama-uputstvo.html) — šta je Ollama i kako je pokrenuti na Windowsu i na Macu

Većina primjera čita `.env` u folderu iz kojeg pokrećete server. Ako je `DEEPSEEK_API_KEY` popunjen, ide DeepSeek (`deepseek-chat`). Ako ključa nema, ili je ostavljen placeholder `sk-vas-kljuc-ovdje`, ide lokalna Ollama. `.env` ne commitujte.

## DeepSeek API

DeepSeek je cloud model. Isti Python kod (OpenAI SDK) zove `https://api.deepseek.com/v1` i model `deepseek-chat`. Ključ je lični i plaća se po potrošnji na DeepSeek nalogu.

1. Napravite nalog na [platform.deepseek.com](https://platform.deepseek.com/) i otvorite **API keys**.
2. Kreirajte ključ. Prikazuje se jednom; kopirajte ga odmah.
3. U folderu projekta kopirajte primjer i otvorite `.env` (Windows: `Copy-Item .env.example .env`, Mac: `cp .env.example .env`).
4. Zalijepite ključ, bez navodnika i bez razmaka oko `=`:

```text
DEEPSEEK_API_KEY=sk-...
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL_SMALL=llama3.2:1b
```

5. Sačuvajte fajl i ponovo pokrenite server. Promjena `.env` ne ulazi u već pokrenut proces.

## Poređenje DeepSeek i Ollame

Ista vježba, dva pokretanja.

**DeepSeek.** U `.env` ostavite pravi `DEEPSEEK_API_KEY`. U projektima koji imaju `LLM_PROVIDER` (`14-mini-rag`, `11-mini-function-calling`) stavite:

```text
LLM_PROVIDER=deepseek
```

**Ollama.** Ugasite server (`Ctrl+C`). U većini mini projekata obrišite vrijednost ključa (`DEEPSEEK_API_KEY=`) ili je vratite na `sk-vas-kljuc-ovdje`, pa ponovo pokrenite server. Ollama mora raditi i model `llama3.2:1b` mora biti preuzet. U `14-mini-rag` i `11-mini-function-calling` umjesto brisanja ključa stavite:

```text
LLM_PROVIDER=ollama
```

Uporedite isti upit: dužinu odgovora, jezik i da li je zadatak uopšte urađen. Kod function callinga (adresar, `11-mini-function-calling`) mali lokalni model često ne vrati poziv alata, pa funkcija nikad ne krene. Za te vježbe DeepSeek je pouzdaniji.

## Docker

Docker treba za Chroma bazu (`docker\chroma`, projekti `15-chroma-pretraga` i `18-rag-chroma`) i za opciono pokretanje `12-mini-adresar`, `13-mini-adresar-api` i `10-ollama`. Ollama može i kao obična desktop instalacija, bez Dockera. Compose fajlovi su u `docker\` (ollama, chroma, oba zajedno). Iz odgovarajućeg foldera:

```powershell
docker compose up -d
```

Na Macu ista naredba, sa `cd docker/chroma`.

## Koji API i zašto

U ovim primjerima postoje dva sloja.

**Naš API** piše se u Pythonu bibliotekom **FastAPI**. **Uvicorn** ga drži na portu. Student ga otvori u browseru ili na `/docs` (Swagger) i pošalje JSON. FastAPI je izabran jer je kratak: jedna funkcija je jedna ruta, a Swagger se napravi sam.

**API modela** je Chat Completions, isti oblik kao OpenAI. Zove ga Python paket `openai`. Mijenja se samo adresa i ključ:

| Backend | Adresa | Model | Kada |
|---------|--------|--------|------|
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | kad je `DEEPSEEK_API_KEY` popunjen |
| Ollama | `http://localhost:11434/v1` | `llama3.2:1b` | kad ključa nema |

Jedan kod, dva servera. Zato se isti upit može uporediti.

## Korijen — uvod u Python i API

Fajlovi u korijenu repozitorija su prvi primjer, prije foldera `projekti/`. Nema igre ni alata: jedna poruka uđe, odgovor modela izađe.

| Fajl | Šta radi | Port |
|------|----------|------|
| `simple_chat.py` | Najkraći chat. Jedna POST ruta `/chat`. Odgovor kaže i koji je `model` korišten. | 8017, Swagger `/docs` |
| `main.py` | Šaljivi asistent: nekoliko persona (system prompt) i temperatura. Stranica u browseru. | 8017 |

Pokretanje iz korijena, dok je venv aktivan i `.env` popunjen. Windows i Mac naredbe su u [docs/python-uputstvo.html](docs/python-uputstvo.html).

Otvori http://127.0.0.1:8017/docs za `simple_chat.py`, odnosno http://127.0.0.1:8017 za `main.py`. Ugasite jedan prije drugog: dijele isti port.

Sljedeći korak bez modela, samo Python rute (bilješke u memoriji), je `projekti\1-predvjezba-python-api` na portu 8090.

## Sadržaj `projekti/`

Svaki folder je zasebna vježba. U njemu su `main.py`, `requirements.txt`, `.env.example` i `uputstvo.html` (šta radi i kako se pokreće). Uđite u folder, napravite venv, kopirajte `.env`, pokrenite navedeni port.

| Folder | Šta radi | Port |
|--------|----------|------|
| `1-predvjezba-python-api` | FastAPI bez modela. Bilješke u memoriji, Swagger. | 8090 |
| `2-saljivi-asistent` | Chat s personama i temperaturom. Bez historije. | 8017 |
| `3-mini-prevodilac` | Prevod preko system prompta. | 8010 |
| `4-mini-pogodi-prompt` | Igra: pogoditi skriveni prompt. | 8011 |
| `5-mini-kviz` | Kviz o gradovima BiH, model ocijeni odgovor. | 8012 |
| `6-mini-lazov` | Dvije istine i jedna laž. | 8013 |
| `7-mini-debata` | Kritika, kompliment i debata dva grada. | 8014 |
| `8-mini-asocijacije` | Tabla asocijacija o BiH. | 8015 |
| `9-mini-detektiv` | Misterija, pitanja da/ne, više poruka. | 8016 |
| `10-ollama` | Lokalni model: chat s historijom, usporedba, streaming. | 8003 |
| `11-mini-function-calling` | Model vrati ime funkcije, Python je izvrši. `LLM_PROVIDER` u `.env`. | 8022 |
| `12-mini-adresar` | Function calling nad lokalnim adresarom (jedan proces). Docker opciono. | 8019 |
| `13-mini-adresar-api` | Isti adresar u dva procesa: API 8020 i agent 8021. Docker opciono. | 8021 |
| `14-mini-rag` | Pretraga odlomaka, pa odgovor modela. Baza je lista u memoriji. | 8023 |
| `15-chroma-pretraga` | Semantička pretraga u Chroma bazi. Prvo `docker compose up -d` u `docker\chroma`. Nema jezičkog modela. | 8007 |
| `16-rag-pdf` | Keyword RAG nad jednim TXT ili PDF dokumentom. PDF se može uploadovati na `/upload`. | 8006 |
| `17-rag-prosireni` | RAG nad opštim `.txt` i `.pdf` fajlovima u `podaci/`, s izvorom i normaliziranim bodom. | 8016 |
| `18-rag-chroma` | RAG nad jednim TXT ili PDF, sa Chroma embedding pretragom. Prvo `docker compose up -d` u `docker\chroma`. PDF upload na `/upload`. | 8008 |
