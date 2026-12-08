# -*- coding: utf-8 -*-
"""Generise docs/dan5.html — Retrospektiva Poglavlja 1-4."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "docs"
REPO = ROOT.parent


def embed_code(rel_path: str, lang: str = "python") -> str:
    text = (REPO / rel_path).read_text(encoding="utf-8")
    escaped = text.replace("&", "&amp;").replace("<", "&lt;")
    return f'<pre><code class="language-{lang}">{escaped}</code></pre>'


def shell(body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="bs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Poglavlje 5 — Retrospektiva i LLM laboratorij | AI u praksi</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/javascript.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/bash.min.js"></script>
  <link rel="stylesheet" href="style.css">
</head>
<body data-page="dan5" data-prev="dan4.html" data-next="dan6.html">
  <div class="progress-bar"></div>
  <button class="sidebar-toggle" aria-label="Otvori navigaciju">&#9776;</button>
  <div class="sidebar-overlay"></div>
  <div class="page-wrapper">
    <aside class="sidebar">
      <div class="sidebar-header">
        <a href="index.html" class="logo">AI u praksi</a>
        <div class="subtitle">LLMs &amp; AI Tools in IT</div>
      </div>
      <div class="sidebar-search">
        <input type="text" placeholder="Pretraži dokumentaciju..." aria-label="Pretraga">
      </div>
      <nav class="sidebar-nav" aria-label="Sadržaj stranice"></nav>
      <nav class="sidebar-pages" aria-label="Sve stranice"></nav>
    </aside>
    <div class="main-content">
      <header class="page-header">
        <nav class="breadcrumbs" aria-label="Breadcrumb"></nav>
      </header>
      <main class="content">
{body}
        <nav class="chapter-nav">
          <a href="dan4.html" class="prev">
            <span class="nav-label">&larr; Prethodno poglavlje</span>
            <span class="nav-title">Poglavlje 4 — Function calling</span>
          </a>
          <a href="dan6.html" class="next">
            <span class="nav-label">Sljedeće poglavlje &rarr;</span>
            <span class="nav-title">Poglavlje 6 — RAG (uvod)</span>
          </a>
        </nav>
        <footer class="page-footer">
          <p>AI u praksi — Primjena LLM-ova i AI alata u IT-u · Pripremio: doc. dr. Erkan Islamović · Verzija dokumenta: 2.0</p>
        </footer>
      </main>
    </div>
  </div>
  <script src="nav.js"></script>
  <script>hljs.highlightAll();</script>
</body>
</html>"""


def main():
    body = """
        <div class="day-header">
          <h1>Poglavlje 5 — Retrospektiva i LLM laboratorij</h1>
          <p class="subtitle">Ponovimo Poglavlja 1–4, razumijemo cjelinu, testiramo DeepSeek i Ollama — prije RAG-a</p>
          <div class="day-meta">
            <span>&#x1F4C5; Trajanje: 7-8 sati</span>
            <span>&#x1F4BB; Projekt: dan5-retrospektiva</span>
            <span>&#x1F310; Port: 8005</span>
            <span>&#x1F3AF; Nivo: Sinteza + test</span>
          </div>
        </div>

        <div class="info-box tip">
          <div class="info-box-title">Ciljevi učenja</div>
          <ul>
            <li>Ponoviti šta su LLM, tokeni, temperatura i context window (Poglavlje 1)</li>
            <li>Razumjeti Chat API, system prompt i <strong>stateless</strong> pozive (Poglavlje 2)</li>
            <li>Objasniti Docker, Ollama i razliku cloud vs lokalno (Poglavlje 3)</li>
            <li>Sažeti function calling: AI bira alat, Python izvršava (Poglavlje 4)</li>
            <li>Izgraditi najjednostavniji LLM klijent — samo system + user, bez historije</li>
            <li>Usporediti DeepSeek i Ollama na istom promptu</li>
            <li>Koristiti web i tri CLI alata</li>
            <li>Pripremiti se za RAG (Poglavlje 6) — razumjeti zašto nam treba pretraga dokumenata</li>
          </ul>
        </div>

        <div class="info-box warning">
          <div class="info-box-title">Web + konzola</div>
          <p>Projekt <code>dan5-retrospektiva</code> ima web UI i CLI: <code>chat_direct.py</code>,
          <code>compare_models.py</code>, <code>api_client.py</code>. Detaljni korak-po-korak vodič:
          <a href="../projekti/dan5-retrospektiva/uputstvo.html">uputstvo.html</a>.</p>
        </div>

        <section id="mapa-dana">
          <h2>Mapa dana</h2>
          <p>Poglavlje 5 nije novi koncept — to je <strong>retrospektiva</strong>. Jutro: teorija i dijagrami.
          Popodne: gradimo <em>AI Arhivar Kursa</em> koji spaja sve u jedan stateless klijent.</p>

          <div class="ascii-diagram">
            PUT NASTAVE — Poglavlja 0 do 4 (šta danas ponavljamo)

            Poglavlje 0 ──► Setup: Python, VS Code, Docker, Git
            Poglavlje 1 ──► Tokeni, temperatura, trošak, context window
            Poglavlje 2 ──► Chat API, system prompt, JSON, stateless vs historija
            Poglavlje 3 ──► Docker + Ollama, lokalni LLM, cloud vs lokalno
            Poglavlje 4 ──► Function calling, alati, vanjski API (Open-Meteo)
                    │
                    ▼
            Poglavlje 5 ──► RETROSPEKTIVA + najjednostavniji LLM klijent (port 8005)
                    │
                    ▼
            Poglavlje 6 ──► RAG uvod (embeddings, jednostavan primjer)
          </div>

          <div class="table-wrapper"><table>
            <thead><tr><th>Poglavlje</th><th>Ključni koncept</th><th>Preset u projektu</th></tr></thead>
            <tbody>
              <tr><td>1</td><td>Tokeni, temperatura</td><td><code>token_grof</code></td></tr>
              <tr><td>2</td><td>Chat API, stateless</td><td><code>chat_arhivar</code></td></tr>
              <tr><td>3</td><td>Docker, Ollama</td><td><code>duh_dockera</code></td></tr>
              <tr><td>4</td><td>Function calling</td><td><code>agent_kisa</code></td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="satnica">
          <h2>Plan poglavlja</h2>
          <div class="table-wrapper"><table class="schedule-table">
            <thead><tr><th>Trajanje</th><th>Aktivnost</th><th>Sekcija</th></tr></thead>
            <tbody>
              <tr><td>15 min</td><td>Dobrodošlica, ciljevi Poglavlja 5</td><td>—</td></tr>
              <tr><td>45 min</td><td>Velika slika: od LLM-a do agenta</td><td><a href="#teorija-velika-slika">Teorija</a></td></tr>
              <tr><td>60 min</td><td>Recap Poglavlja 1–2: tokeni i chat</td><td><a href="#teorija-dan1">Poglavlje 1</a>, <a href="#teorija-dan2">Poglavlje 2</a></td></tr>
              <tr><td>60 min</td><td>Recap Poglavlja 3–4: Ollama i alati</td><td><a href="#teorija-dan3">Poglavlje 3</a>, <a href="#teorija-dan4">Poglavlje 4</a></td></tr>
              <tr><td>10 min</td><td>Demo gotovog projekta</td><td><a href="#blok1">Blok 1</a></td></tr>
              <tr><td>120 min</td><td>Gradnja projekta (web + backend)</td><td><a href="#blok3">Blok 3</a></td></tr>
              <tr><td>45 min</td><td>Notebook + CLI usporedba</td><td><a href="#blok4">Blok 4</a></td></tr>
              <tr><td>20 min</td><td>Diskusija + preview RAG (Poglavlje 6)</td><td><a href="#blok6">Blok 6</a></td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="blok0-preduslovi">
          <h2>Blok 0 — Preduslovi</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">0</span><h3>Provjera okruženja</h3></div>
            <pre><code class="language-bash">python --version
docker ps
curl http://localhost:11434/api/tags
cd projekti\\dan5-retrospektiva
copy .env.example .env</code></pre>
            <div class="checkpoint-box"><strong>Checkpoint:</strong> Ollama kontejner radi, <code>DEEPSEEK_API_KEY</code> u .env (opcionalno).</div>
          </div>
        </section>

        <section id="teorija-velika-slika">
          <h2>Teorija — Velika slika</h2>
          <p><strong>Šta je LLM?</strong> Large Language Model predviđa sljedeći token (riječ/dio riječi) na osnovu
          prethodnog teksta. ChatGPT, DeepSeek i Llama su sve varijante istog principa — različita veličina i treniranje.</p>
          <div class="concept-box-dark">
            <p><strong>Analogija:</strong> LLM je autocomplet na steroidima. Vi mu date kontekst (system + user poruke),
            on generiše nastavak. Nema “razmišljanja” u ljudskom smislu — statistička predikcija teksta.</p>
          </div>
          <div class="ascii-diagram">
            TOK PODATAKA — od korisnika do odgovora

            Korisnik → Frontend/CLI → FastAPI (main.py) → OpenAI SDK
                                                    │
                                    ┌───────────────┴───────────────┐
                                    ▼                               ▼
                              DeepSeek API                    Ollama :11434
                              (cloud, API ključ)              (Docker, lokalno)
          </div>
        </section>

        <section id="teorija-dan1">
          <h2>Teorija — Recap Poglavlja 1 (tokeni)</h2>
          <ul>
            <li><strong>Token</strong> — jedinica teksta (~4 znaka na engleskom, više na bosanskom)</li>
            <li><strong>Temperatura</strong> — 0 = predvidivo, 1+ = kreativno</li>
            <li><strong>Context window</strong> — max tokena u jednom pozivu</li>
            <li><strong>Trošak</strong> — cloud naplaćuje input + output tokene</li>
          </ul>
          <p>Projekat: <code>dan1-tokeni</code> (port 8001).</p>
        </section>

        <section id="teorija-dan2">
          <h2>Teorija — Recap Poglavlja 2 (chat)</h2>
          <p>Chat API koristi niz <code>messages</code> s ulogama:</p>
          <ul>
            <li><code>system</code> — instrukcije (persona, pravila)</li>
            <li><code>user</code> — pitanje korisnika</li>
            <li><code>assistant</code> — odgovori modela (u historiji)</li>
          </ul>
          <div class="concept-box-dark">
            <p><strong>Stateless:</strong> Model nema memoriju. Svaki HTTP zahtjev je nezavisan.
            Ako želite “pamćenje”, vi morate ponovo poslati cijelu historiju — što troši tokene.</p>
          </div>
          <p>Projekti: <code>dan2-film-chat</code> (s historijom), <code>dan2-saljivi-asistent</code> (bez historije).</p>
        </section>

        <section id="teorija-dan3">
          <h2>Teorija — Recap Poglavlja 3 (Ollama i Docker)</h2>
          <p><strong>Docker</strong> pakuje aplikaciju u kontejner — izolovan proces s vlastitim fajlovima.
          <strong>Ollama</strong> u kontejneru služi lokalni LLM na portu 11434.</p>
          <div class="table-wrapper"><table>
            <thead><tr><th>Aspekt</th><th>DeepSeek (cloud)</th><th>Ollama (lokalno)</th></tr></thead>
            <tbody>
              <tr><td>Podaci</td><td>Idu na vanjski server</td><td>Ostaju na vašem računaru</td></tr>
              <tr><td>Brzina</td><td>Ovisi o internetu</td><td>Ovisi o CPU/RAM</td></tr>
              <tr><td>Kvalitet</td><td>Veći modeli</td><td>Manji modeli na laptopu</td></tr>
              <tr><td>GDPR</td><td>Ugovor s provajderom</td><td>Potpuna kontrola</td></tr>
              <tr><td>Cijena</td><td>Po tokenima</td><td>Besplatno (hardver)</td></tr>
            </tbody>
          </table></div>
          <p>Projekat: <code>dan3-ollama</code> (port 8003).</p>
        </section>

        <section id="teorija-dan4">
          <h2>Teorija — Recap Poglavlja 4 (function calling)</h2>
          <p>Model <strong>ne izvršava</strong> kod — vraća <code>tool_calls</code> s imenom alata i argumentima.
          Python izvršava funkciju i vraća rezultat modelu za finalni odgovor.</p>
          <div class="ascii-diagram">
            FUNCTION CALLING (pojednostavljeno)

            User pitanje → LLM → tool_call(get_weather, city=Sarajevo)
                              → Python poziva Open-Meteo API
                              → rezultat natrag LLM-u → korisniku čitljiv odgovor
          </div>
          <p>Projekat: <code>dan4-prognoza</code> (port 8004).</p>
        </section>

        <section id="blok1">
          <h2>Blok 1 — Demo gotovog projekta</h2>
          <pre><code class="language-bash">cd projekti\\dan5-retrospektiva
uvicorn main:app --reload --port 8005</code></pre>
          <p>Otvorite <a href="http://localhost:8005">http://localhost:8005</a>. Isprobajte preset <code>duh_dockera</code>,
          pošaljite pitanje, zatim “Usporedi” za DeepSeek vs Ollama.</p>
        </section>

        <section id="blok3">
          <h2>Blok 3 — Gradnja projekata</h2>

          <div class="info-box tip">
            <div class="info-box-title">Projekat A1 — osnovni chat (8055)</div>
            <p><a href="../projekti/dan5-osnovni-chat/uputstvo.html">dan5-osnovni-chat</a></p>
          </div>

          <div class="info-box tip">
            <div class="info-box-title">Projekat A2 — chat + Python funkcija (8056)</div>
            <p>Isti chat, plus <code>zaposlenici.py</code> — podaci se proslijede modelu prije odgovora.
            <a href="../projekti/dan5-osnovni-chat-funkcije/uputstvo.html">uputstvo funkcije</a>.</p>
            <pre><code class="language-bash">cd projekti\\dan5-osnovni-chat-funkcije
uvicorn main:app --reload --port 8056
python cli/chat.py --demo</code></pre>
          </div>

          <div class="info-box warning">
            <div class="info-box-title">Projekat B — retrospektiva (8005)</div>
            <p><code>dan5-retrospektiva</code> — usporedba DeepSeek/Ollama, preset persone.
            <a href="../projekti/dan5-retrospektiva/uputstvo.html">uputstvo retrospektiva</a>.</p>
          </div>

          <p>U nastavku sažetak Projekta B (retrospektiva).</p>

          <div class="step-card">
            <div class="step-header"><span class="step-number">1</span><h3>Struktura projekta</h3></div>
            <pre><code class="language-bash">projekti/dan5-retrospektiva/
├── main.py
├── requirements.txt
├── .env
├── cli/
├── static/index.html
└── notebooks/</code></pre>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">2</span><h3>Virtualno okruženje</h3></div>
            <pre><code class="language-bash">python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt</code></pre>
            <div class="expected-output"><pre>Successfully installed fastapi uvicorn openai ...</pre></div>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">3</span><h3>.env fajl</h3></div>
            <pre><code class="language-bash">DEEPSEEK_API_KEY=sk-...
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL_SMALL=llama3.2:1b</code></pre>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">4</span><h3>main.py — stateless chat</h3></div>
            <p>Ključni dio — uvijek samo 2 poruke:</p>
            """ + embed_code("projekti/dan5-retrospektiva/main.py") + """
            <div class="checkpoint-box"><strong>Checkpoint:</strong> <code>POST /api/chat</code> radi,
            <code>/docs</code> prikazuje Swagger.</div>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">5</span><h3>Frontend</h3></div>
            <p><code>static/index.html</code> — textarea za system prompt, jedan odgovor (bez historije), compare panel.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">6</span><h3>CLI</h3></div>
            <pre><code class="language-bash">python cli/chat_direct.py --prompt "Šta je token?"
python cli/compare_models.py "Objasni Docker"
python cli/api_client.py</code></pre>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">7</span><h3>Test checklist</h3></div>
            <ul>
              <li>Status panel: Ollama zeleno</li>
              <li>Svaki preset radi</li>
              <li>Compare prikazuje oba modela</li>
              <li>Novi zahtjev ne šalje stare poruke (DevTools → Network → payload)</li>
            </ul>
          </div>
        </section>

        <section id="blok4">
          <h2>Blok 4 — Jupyter notebook</h2>
          <p>Notebook: <code>projekti/dan5-retrospektiva/notebooks/dan5_retrospektiva.ipynb</code></p>
          <div class="step-card">
            <div class="step-header"><span class="step-number">1</span><h3>KORAK 1 — SDK poziv</h3></div>
            <pre><code class="language-python">from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv("../.env")
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")
r = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "Ti si arhivar. Kratko na bosanskom."},
        {"role": "user", "content": "Šta je LLM?"},
    ],
)
print(r.choices[0].message.content)</code></pre>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">2</span><h3>KORAK 2 — Ollama lokalno</h3></div>
            <pre><code class="language-python">ol = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
r2 = ol.chat.completions.create(
    model="llama3.2:1b",
    messages=[{"role": "user", "content": "Jedna rečenica: šta je Ollama?"}],
)
print(r2.choices[0].message.content)</code></pre>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">3</span><h3>KORAK 3 — curl test API-ja</h3></div>
            <pre><code class="language-bash">curl http://localhost:8005/api/status
curl -X POST http://localhost:8005/api/chat -H "Content-Type: application/json" ^
  -d "{\\"system_prompt\\":\\"Kratko na bosanskom.\\",\\"poruka\\":\\"Šta je token?\\"}"</code></pre>
          </div>
        </section>

        <section id="blok5">
          <h2>Blok 5 — Vježbe u učionici</h2>
          <div class="exercise-box"><h4>5.1 — Svi presetovi</h4>
          <p>Po jedno pitanje svakoj personi (token_grof, chat_arhivar, duh_dockera, agent_kisa).
          Zapišite koja persona najbolje objašnjava koncept.</p></div>
          <div class="exercise-box"><h4>5.2 — Usporedba brzine</h4>
          <p>Isti prompt na DeepSeek i Ollama — zabilježite ms i kvalitet odgovora.</p></div>
          <div class="exercise-box"><h4>5.3 — Stateless dokaz</h4>
          <p>Pošaljite “Zovem se Amira”. Zatim “Kako se zovem?” — model ne zna jer nema historije.</p></div>
          <div class="exercise-box"><h4>5.4 — Vlastiti system prompt</h4>
          <p>Napišite prompt za “AI kolegu iz kantine” i testirajte u web UI.</p></div>
          <div class="exercise-box"><h4>5.5 — CLI bez servera</h4>
          <p><code>python cli/chat_direct.py --provider ollama --prompt "..."</code></p></div>
        </section>

        <section id="blok6">
          <h2>Blok 6 — Diskusija i preview Poglavlja 6</h2>
          <div class="info-box tip">
            <div class="info-box-title">Sljedeći korak — RAG (Poglavlje 6)</div>
            <p>Function calling (Poglavlje 4) dohvaća <em>live</em> podatke (vrijeme, API).
            <strong>RAG</strong> dohvaća <em>vaše dokumente</em> (PDF, pravilnike) prije odgovora.
            Poglavlje 6 uvodi embeddings, vektorske baze (Chroma Docker) i keyword RAG demo.</p>
            <p>Kurikulum: <a href="dan6.html">docs/dan6.html</a> ·
            Praksa: <a href="../projekti/dan6-rag/uputstvo.html">dan6-rag/uputstvo.html</a> (port 8006).</p>
          </div>
          <p>Pitanja za diskusiju:</p>
          <ul>
            <li>Kada biste na fakultetu ili u firmi koristili cloud, a kada lokalni model?</li>
            <li>Zašto stateless dizajn štedi tokene?</li>
            <li>Šta nedostaje našem Arhivaru da postane agent kao dan4-prognoza?</li>
          </ul>
        </section>

        <section id="kod-objasnjenja">
          <h2>Kod — ključni dijelovi</h2>
          <h3>get_client_for_provider</h3>
          <p>Bira DeepSeek, Ollama ili auto (DeepSeek ako ima ključ).</p>
          <h3>_jedan_poziv</h3>
          <p>Zajednička funkcija za chat i compare — uvijek system + user.</p>
          <h3>PRESETS</h3>
          <p>Rječnik system promptova vezanih za dane 1–4.</p>
        </section>

        <section id="troubleshooting">
          <h2>Troubleshooting</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Problem</th><th>Uzrok</th><th>Rješenje</th></tr></thead>
            <tbody>
              <tr><td>Ollama offline</td><td>Docker nije pokrenut</td><td><code>cd docker/ollama && docker compose up -d</code></td></tr>
              <tr><td>DeepSeek greška 401</td><td>Pogrešan API ključ</td><td>Provjerite .env</td></tr>
              <tr><td>Port 8005 zauzet</td><td>Drugi proces</td><td><code>netstat -ano | findstr :8005</code></td></tr>
              <tr><td>Model ne pamti ime</td><td>Stateless dizajn</td><td>Očekivano — nije bug</td></tr>
              <tr><td>Ollama spor</td><td>Mali RAM</td><td>Koristite llama3.2:1b</td></tr>
              <tr><td>ModuleNotFoundError</td><td>venv nije aktivan</td><td><code>.\\venv\\Scripts\\Activate.ps1</code></td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="vjezbe">
          <h2>Zadaci za kod kuće</h2>
          <div class="exercise-box"><h4>1 — Tablica retrospektive</h4>
          <p>Napravite tabelu: Dan | Koncept | Projekt | Port. Popunite za dane 1–5.</p>
          <p><strong>Rješenje:</strong> Poglavlje 1 tokeni 8001, Poglavlje 2 chat 8002, Poglavlje 3 Ollama 8003, Poglavlje 4 tools 8004, Poglavlje 5 arhivar 8005.</p></div>
          <div class="exercise-box"><h4>2 — Novi preset</h4>
          <p>Dodajte <code>rag_prorok</code> u PRESETS koji najavljuje Poglavlje 6.</p>
          <p><strong>Rješenje:</strong> Dodajte ključ u PRESETS dict u main.py i option u frontend select.</p></div>
          <div class="exercise-box"><h4>3 — Temperatura eksperiment</h4>
          <p>Isti prompt s temp 0.0, 0.7, 1.2 — usporedite odgovore.</p></div>
          <div class="exercise-box"><h4>4 — Dijagram na papiru</h4>
          <p>Nacrtajte put od browsera do Ollama kontejnera bez gledanja u materijale.</p></div>
          <div class="exercise-box"><h4>5 — Priprema za RAG</h4>
          <p>Pročitajte što je embedding u 3 rečenice vlastitim riječima.</p></div>
        </section>

        <section id="pojmovnik">
          <h2>Pojmovnik</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Pojam</th><th>Objašnjenje</th></tr></thead>
            <tbody>
              <tr><td>LLM</td><td>Model koji predviđa sljedeći token teksta</td></tr>
              <tr><td>Token</td><td>Jedinica teksta za model i naplatu</td></tr>
              <tr><td>System prompt</td><td>Skrivena instrukcija koja mijenja ponašanje</td></tr>
              <tr><td>Stateless</td><td>Svaki zahtjev bez prethodne historije</td></tr>
              <tr><td>Docker</td><td>Kontejner za izolovanu aplikaciju</td></tr>
              <tr><td>Ollama</td><td>Server za lokalne LLM modele</td></tr>
              <tr><td>Function calling</td><td>Model vraća zahtjev za izvršenje alata</td></tr>
              <tr><td>Provider</td><td>Izvor modela: cloud (DeepSeek) ili lokalno (Ollama)</td></tr>
              <tr><td>RAG</td><td>Pretraga dokumenata prije generisanja odgovora (Poglavlje 6)</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="docker-recap">
          <h2>Docker i Ollama — brzi recap</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">D1</span><h3>Pokretanje Ollama kontejnera</h3></div>
            <pre><code class="language-bash">cd docker\\ollama
docker compose up -d
docker ps
docker exec ai-trening-ollama ollama pull llama3.2:1b
curl http://localhost:11434/api/tags</code></pre>
            <div class="checkpoint-box"><strong>Checkpoint:</strong> JSON lista modela u terminalu.</div>
          </div>
          <div class="concept-box-dark">
            <p><strong>Zašto Docker?</strong> Ollama i ChromaDB dijele isti princip — izolovan servis
            s fiksnim portom. Poglavlje 3 ste naučili kontejner; Poglavlje 5 ga samo ponovo koristimo bez novih koncepata.</p>
          </div>
        </section>

        <section id="faq-dan5">
          <h2>Česta pitanja (FAQ)</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Pitanje</th><th>Odgovor</th></tr></thead>
            <tbody>
              <tr><td>Zašto nema historije?</td><td>Da jasno pokažemo da model ne pamti — svaki zahtjev je nov.</td></tr>
              <tr><td>Mogu li dodati memoriju?</td><td>Da — šaljete <code>assistant</code> poruke iz prošlosti (kao dan2-film-chat).</td></tr>
              <tr><td>Šta ako nemam DeepSeek?</td><td>Provider <code>ollama</code> ili <code>auto</code> koristi lokalni model.</td></tr>
              <tr><td>Razlika od dan3-ollama?</td><td>Poglavlje 3 ima streaming i chat historiju u UI; Poglavlje 5 je minimalnije — retrospektiva.</td></tr>
              <tr><td>Šta dolazi u Poglavlju 6?</td><td>RAG — AI čita vaše dokumente prije odgovora (embeddings).</td></tr>
              <tr><td>Koji port?</td><td><strong>8005</strong> — konvencija Poglavlja 1–7.</td></tr>
              <tr><td>Gdje je puni vodič?</td><td><a href="../projekti/dan5-retrospektiva/uputstvo.html">uputstvo.html</a> (~1500 linija).</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="mapa-projekta">
          <h2>Mapa projekta dan5-retrospektiva</h2>
          <div class="ascii-diagram">
            ARHITEKTURA (port 8005)

            ┌─────────────┐     ┌──────────────────┐
            │ Web UI      │     │ CLI              │
            │ index.html  │     │ chat_direct      │
            │             │     │ compare_models   │
            │             │     │ api_client       │
            └──────┬──────┘     └────────┬─────────┘
                   │ HTTP               │ HTTP / SDK
                   ▼                    ▼
            ┌──────────────────────────────────────┐
            │ main.py — FastAPI                    │
            │ GET /api/status, /api/presets        │
            │ POST /api/chat (stateless)           │
            │ POST /api/compare                    │
            └──────────────┬───────────────────────┘
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
        DeepSeek API              Ollama :11434
          </div>
          <div class="table-wrapper"><table>
            <thead><tr><th>Preset</th><th>Poglavlje</th><th>Persona</th></tr></thead>
            <tbody>
              <tr><td><code>token_grof</code></td><td>1</td><td>Grof koji broji tokene</td></tr>
              <tr><td><code>chat_arhivar</code></td><td>2</td><td>Arhivar — stateless</td></tr>
              <tr><td><code>duh_dockera</code></td><td>3</td><td>Duh iz kontejnera</td></tr>
              <tr><td><code>agent_kisa</code></td><td>4</td><td>Meteorolog-agent</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="sažetak">
          <h2>Sažetak dana</h2>
          <div class="table-wrapper"><table>
            <tbody>
              <tr><td>Projekt</td><td><code>dan5-retrospektiva</code> port 8005</td></tr>
              <tr><td>Ključna lekcija</td><td>Stateless chat = system + user, bez memorije</td></tr>
              <tr><td>Test</td><td>DeepSeek vs Ollama na istom promptu</td></tr>
              <tr><td>Sljedeće poglavlje</td><td><a href="dan6.html">Poglavlje 6 — RAG uvod</a></td></tr>
            </tbody>
          </table></div>
        </section>
"""
    out = ROOT / "dan5.html"
    out.write_text(shell(body), encoding="utf-8")
    lines = len(out.read_text(encoding="utf-8").splitlines())
    print(f"Wrote {out} ({lines} lines)")


if __name__ == "__main__":
    main()
