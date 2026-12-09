# Python, Ollama i DeepSeek — kratko uputstvo

Kratki vodič za pripremu rada: Python, virtualno okruženje (`venv`), lokalni Ollama server i DeepSeek API. Komande su za **Windows PowerShell**.

Većina primjera čita `.env` u folderu iz kojeg pokrećete server. Ako je `DEEPSEEK_API_KEY` popunjen, ide DeepSeek (`deepseek-chat`). Ako ključa nema, ili je ostavljen placeholder `sk-vas-kljuc-ovdje`, ide lokalna Ollama. `.env` ne commitujte.

## Python

Provjera da je Python na PATH-u:

```powershell
python --version
```

Ako komanda ne radi, preuzmite Python 3.11 ili noviji sa [python.org/downloads](https://www.python.org/downloads/) i pri instalaciji uključite **Add python.exe to PATH**.

## Virtualno okruženje (venv)

`venv` drži pakete jednog projekta odvojene od ostatka sistema. Kreirajte ga u folderu projekta.

**Kreiranje:**

```powershell
cd putanja\do\foldera\projekta
python -m venv venv
```

Nastaje folder `venv`. Njega ne commitujte.

**Aktivacija (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

U promptu se pojavi `(venv)`. Ako PowerShell blokira skriptu:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Aktivacija (Command Prompt):**

```bat
venv\Scripts\activate.bat
```

**Deaktivacija** (u istom terminalu, dok je `(venv)` uključen):

```powershell
deactivate
```

Nakon toga prompt više nema `(venv)`. Okruženje ostaje na disku; sljedeći put ga samo ponovo aktivirajte.

**Paketi** (dok je venv aktivan):

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Docker Desktop

Za lokalni rad preuzmite **Docker Desktop** sa [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/) i ostavite ga pokrenutog (ikona kita u system trayu). Provjera:

```powershell
docker --version
docker compose version
```

Docker treba za Chroma bazu (`docker\chroma`, projekat `dan7-chroma-pretraga`) i za opciono pokretanje `mini-adresar` i `mini-adresar-api`. Ollama može i kao obična Windows instalacija, bez Dockera. Compose fajlovi su u `docker\` (ollama, chroma, oba zajedno). Iz odgovarajućeg foldera:

```powershell
docker compose up -d
```

## Ollama

Ollama pokreće jezičke modele lokalno, na vašem računaru.

1. Preuzmite installer sa [ollama.com/download](https://ollama.com/download/windows).
2. Pokrenite `OllamaSetup.exe` i završite instalaciju. Ollama ostaje u system trayu.
3. Zatvorite i ponovo otvorite terminal, pa provjerite:

```powershell
ollama --version
```

4. Preuzmite model koji primjeri očekuju u `.env` (`OLLAMA_MODEL_SMALL` ili `OLLAMA_MODEL`). Prvi put traje duže:

```powershell
ollama pull llama3.2:1b
```

5. Probni razgovor u terminalu:

```powershell
ollama run llama3.2:1b
```

Izađite sa `/bye`. Server sluša na `http://localhost:11434`. Lista preuzetih modela:

```powershell
ollama list
```

## DeepSeek API

DeepSeek je cloud model. Isti Python kod (OpenAI SDK) zove `https://api.deepseek.com/v1` i model `deepseek-chat`. Ključ je lični i plaća se po potrošnji na DeepSeek nalogu.

1. Napravite nalog na [platform.deepseek.com](https://platform.deepseek.com/) i otvorite **API keys**.
2. Kreirajte ključ. Prikazuje se jednom; kopirajte ga odmah.
3. U folderu projekta kopirajte primjer i otvorite `.env`:

```powershell
Copy-Item .env.example .env
notepad .env
```

4. Zalijepite ključ, bez navodnika i bez razmaka oko `=`:

```text
DEEPSEEK_API_KEY=sk-...
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL_SMALL=llama3.2:1b
```

5. Sačuvajte fajl i ponovo pokrenite `uvicorn`. Promjena `.env` ne ulazi u već pokrenut proces.

Provjera iz korijena repozitorija (Swagger na http://127.0.0.1:8017/docs). Odgovor u polju `model` treba biti `deepseek-chat`:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python simple_chat.py
```

## Poređenje DeepSeek i Ollame

Ista vježba, dva pokretanja.

**DeepSeek.** U `.env` ostavite pravi `DEEPSEEK_API_KEY`. U projektima koji imaju `LLM_PROVIDER` (`mini-rag`, `mini-function-calling`) stavite:

```text
LLM_PROVIDER=deepseek
```

**Ollama.** Ugasite server (`Ctrl+C`). U većini mini projekata obrišite vrijednost ključa (`DEEPSEEK_API_KEY=`) ili je vratite na `sk-vas-kljuc-ovdje`, pa ponovo pokrenite `uvicorn`. Ollama mora raditi i model `llama3.2:1b` mora biti preuzet. U `mini-rag` i `mini-function-calling` umjesto brisanja ključa stavite:

```text
LLM_PROVIDER=ollama
```

Uporedite isti upit: dužinu odgovora, jezik i da li je zadatak uopšte urađen. Kod function callinga (adresar, mini-function-calling) mali lokalni model često ne vrati poziv alata, pa funkcija nikad ne krene. Za te vježbe DeepSeek je pouzdaniji.

Ako Ollama radi u Dockeru, a aplikacija na računaru, `OLLAMA_BASE_URL` ostaje `http://localhost:11434`. Ako je aplikacija u Dockeru, a Ollama na Windowsu, u `.env` tog kontejnera stavite `http://host.docker.internal:11434`.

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

Pokretanje iz korijena, dok je venv aktivan i `.env` popunjen:

```powershell
python simple_chat.py
```

Ili šaljivi asistent:

```powershell
python -m uvicorn main:app --reload --port 8017
```

Otvori http://127.0.0.1:8017/docs za `simple_chat.py`, odnosno http://127.0.0.1:8017 za `main.py`. Ugasite jedan prije drugog: dijele isti port.

Sljedeći korak bez modela, samo Python rute (bilješke u memoriji), je `projekti\predvjezba-python-api` na portu 8090.

## Sadržaj `projekti/`

Svaki folder je zasebna vježba. U njemu su `main.py`, `requirements.txt`, `.env.example` i `uputstvo.html` (šta radi i kako se pokreće). Uđite u folder, napravite venv, kopirajte `.env`, pokrenite navedeni port.

| Folder | Šta radi | Port |
|--------|----------|------|
| `predvjezba-python-api` | FastAPI bez modela. Bilješke u memoriji, Swagger. | 8090 |
| `mini-prevodilac` | Prevod preko system prompta. | 8010 |
| `mini-pogodi-prompt` | Igra: pogoditi skriveni prompt. | 8011 |
| `mini-kviz` | Kviz o gradovima BiH, model ocijeni odgovor. | 8012 |
| `mini-lazov` | Dvije istine i jedna laž. | 8013 |
| `mini-debata` | Kritika, kompliment i debata dva grada. | 8014 |
| `mini-asocijacije` | Tabla asocijacija o BiH. | 8015 |
| `mini-detektiv` | Misterija, pitanja da/ne, više poruka. | 8016 |
| `mini-adresar` | Function calling nad lokalnim adresarom (jedan proces). Docker opciono. | 8019 |
| `mini-adresar-api` | Isti adresar u dva procesa: API 8020 i agent 8021. Docker opciono. | 8021 |
| `mini-function-calling` | Model vrati ime funkcije, Python je izvrši. `LLM_PROVIDER` u `.env`. | 8022 |
| `mini-rag` | Pretraga odlomaka, pa odgovor modela. Baza je lista u memoriji. | 8023 |
| `dan7-chroma-pretraga` | Semantička pretraga u Chroma bazi. Prvo `docker compose up -d` u `docker\chroma`. Nema jezičkog modela. | 8007 |
