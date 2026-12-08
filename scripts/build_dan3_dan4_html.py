# -*- coding: utf-8 -*-
"""Generise docs/dan3.html i docs/dan4.html prema standardima nastave."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "docs"
REPO = ROOT.parent


def embed_code(rel_path: str, lang: str = "python") -> str:
    """Ugradi cijeli source fajl u HTML code block."""
    text = (REPO / rel_path).read_text(encoding="utf-8")
    escaped = text.replace("&", "&amp;").replace("<", "&lt;")
    return f'<pre><code class="language-{lang}">{escaped}</code></pre>'


def faq_block(items: list[tuple[str, str]]) -> str:
    parts = ['<div class="table-wrapper"><table><thead><tr><th>Pitanje</th><th>Odgovor</th></tr></thead><tbody>']
    for q, a in items:
        parts.append(f"<tr><td>{q}</td><td>{a}</td></tr>")
    parts.append("</tbody></table></div>")
    return "\n".join(parts)


def shell(title: str, page: str, prev_file: str, prev_title: str, next_file: str, next_title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="bs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} | AI u praksi</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/javascript.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/json.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/bash.min.js"></script>
  <link rel="stylesheet" href="style.css">
</head>
<body data-page="{page}" data-prev="{prev_file}" data-next="{next_file}">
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
          <a href="{prev_file}" class="prev">
            <span class="nav-label">&larr; Prethodno poglavlje</span>
            <span class="nav-title">{prev_title}</span>
          </a>
          <a href="{next_file}" class="next">
            <span class="nav-label">Sljedeće poglavlje &rarr;</span>
            <span class="nav-title">{next_title}</span>
          </a>
        </nav>
        <footer class="page-footer">
          <p>AI u praksi — Primjena LLM-ova i AI alata u IT-u · Pripremio: doc. dr. Erkan Islamović · Verzija dokumenta: 2.0</p>
        </footer>
      </main>
    </div>
  </div>
  <script src="nav.js"></script>
</body>
</html>
"""


def step_card(n: int, title: str, inner: str) -> str:
    return f"""
          <div class="step-card">
            <div class="step-header"><span class="step-number">{n}</span><h3>{title}</h3></div>
            {inner}
          </div>"""


def dan3_body() -> str:
    steps = []
    step_defs = [
        (1, "Pokrenite Ollama iz root repozitorija",
         """<p>Iz root foldera repozitorija pokrenite Ollama Docker servis:</p>
<pre><code class="language-powershell">cd X:\\Projects\\GitHub\\AI-Training
docker compose up -d ollama
docker ps</code></pre>
            <div class="expected-output">ai-trening-ollama   Up   0.0.0.0:11434-&gt;11434/tcp</div>
            <div class="checkpoint-box"><strong>Kontrolna tačka:</strong> Kontejner <code>ai-trening-ollama</code> je <strong>Up</strong>.</div>"""),
        (2, "Provjera RAM-a i izbor modela",
         """<p>Otvorite Task Manager (<code>Ctrl+Shift+Esc</code>) → Performance → Memory.</p>
            <div class="table-wrapper"><table><thead><tr><th>Slobodni RAM</th><th>Model</th><th>Komanda</th></tr></thead>
            <tbody>
              <tr><td>&lt; 4 GB</td><td>llama3.2:1b</td><td><code>docker exec ai-trening-ollama ollama pull llama3.2:1b</code></td></tr>
              <tr><td>4–8 GB</td><td>llama3.2:3b</td><td><code>docker exec ai-trening-ollama ollama pull llama3.2:3b</code></td></tr>
              <tr><td>&gt; 8 GB</td><td>llama3.1:8b</td><td><code>docker exec ai-trening-ollama ollama pull llama3.1:8b</code></td></tr>
            </tbody></table></div>
            <div class="checkpoint-box"><strong>Kontrolna tačka:</strong> Znate koji model preuzimati za vaš RAM.</div>"""),
        (3, "Preuzmite model",
         """<pre><code class="language-powershell">docker exec ai-trening-ollama ollama pull llama3.2:1b
docker exec ai-trening-ollama ollama list</code></pre>
            <div class="expected-output">NAME            ID        SIZE
llama3.2:1b     ...       1.3 GB</div>"""),
        (4, "Navigacija u dan3-ollama",
         """<pre><code class="language-powershell">cd projekti\\dan3-ollama
dir</code></pre>
            <p>Trebate vidjeti: <code>main.py</code>, <code>static/</code>, <code>cli/</code>, <code>requirements.txt</code></p>"""),
        (5, "Virtualno okruženje i zavisnosti",
         """<pre><code class="language-powershell">python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt</code></pre>
            <div class="checkpoint-box"><strong>Kontrolna tačka:</strong> <code>(venv)</code> u promptu, <code>pip list</code> pokazuje psutil i fastapi.</div>"""),
        (6, "Kreirajte .env",
         """<pre><code class="language-powershell">copy .env.example .env</code></pre>
            <p>Uredite <code>.env</code> — <code>DEEPSEEK_API_KEY</code> je opciono (samo za usporedbu).</p>"""),
        (7, "Pokrenite FastAPI na portu 8003",
         """<pre><code class="language-powershell">uvicorn main:app --reload --port 8003</code></pre>
            <div class="expected-output">INFO: Uvicorn running on http://127.0.0.1:8003</div>"""),
        (8, "Test u browseru",
         """<p>Otvorite <code>http://localhost:8003</code>. Status panel treba pokazati <strong>Online</strong>.</p>
            <p>Pošaljite chat poruku — odgovor dolazi s lokalnog Ollama servera.</p>"""),
        (9, "curl test API-ja",
         """<pre><code class="language-powershell">curl http://localhost:8003/api/status
curl -X POST http://localhost:8003/api/chat -H "Content-Type: application/json" -d "{\\"poruke\\":[{\\"role\\":\\"user\\",\\"content\\":\\"Zdravo\\"}]}"</code></pre>"""),
        (10, "Usporedba i streaming",
         """<p>U web UI kliknite <strong>Usporedi</strong> — isti prompt na DeepSeek i Ollama.</p>
            <p>Kliknite <strong>Pokreni stream</strong> — tokeni se pojavljuju jedan po jedan.</p>
            <div class="checkpoint-box"><strong>Kontrolna tačka:</strong> Chat, usporedba i streaming rade.</div>"""),
        (11, "Offline demo (wow moment)",
         """<p>Isključite WiFi. Chat s Ollama i dalje radi — podaci ne napuštaju računar.</p>
            <div class="info-box tip"><div class="info-box-title">Pedagoški moment</div>
            <p>„Vaši porezi i interni dokumenti ne odlaze na kineski cloud server.“</p></div>"""),
        (12, "Docker alternativa",
         """<pre><code class="language-powershell">docker compose up --build</code></pre>
            <p>Browser: <code>http://localhost:8003</code>. Ollama mora biti dostupan na hostu (<code>host.docker.internal:11434</code>).</p>"""),
    ]
    for n, title, inner in step_defs:
        steps.append(step_card(n, title, inner))

    blok3 = "\n".join(steps)

    return f"""
        <div class="day-header">
          <h1>Poglavlje 3 — Ollama: lokalni LLM server</h1>
          <p class="subtitle">Privatnost podataka, offline rad, kvantizacija, usporedba cloud vs lokalno</p>
          <div class="day-meta">
            <span>&#x1F4C5; Trajanje: 7-8 sati</span>
            <span>&#x1F4BB; Projekt: dan3-ollama</span>
            <span>&#x1F310; Port: 8003</span>
            <span>&#x1F3AF; Nivo: Lokalni LLM</span>
          </div>
        </div>

        <div class="info-box tip">
          <div class="info-box-title">Ciljevi učenja</div>
          <ul>
            <li>Razumjeti zašto fakulteti, bolnice i banke koriste lokalne LLM modele (GDPR, tajnost)</li>
            <li>Pokrenuti Ollama u Dockeru i preuzeti model prema dostupnom RAM-u</li>
            <li>Chatovati isključivo lokalno — bez slanja podataka u cloud</li>
            <li>Usporediti kvalitet i brzinu DeepSeek vs Ollama na bosanskom</li>
            <li>Koristiti OpenAI-kompatibilan API (<code>/v1/chat/completions</code>) i streaming</li>
            <li>Pokrenuti web (<code>static/</code>) i CLI (<code>cli/</code>) klijente</li>
          </ul>
        </div>

        <div class="info-box warning">
          <div class="info-box-title">Web + konzola (standard cijelog kursa)</div>
          <p>Projekt <code>dan3-ollama</code> ima <strong>dva klijenta</strong>: web u browseru i CLI alate
          <code>ollama_chat.py</code> i <code>compare_models.py</code>. Detalji u <a href="#mapa-dana">Mapi dana</a>.</p>
        </div>

        <section id="mapa-dana">
          <h2>Mapa dana i projekta</h2>
          <p>Poglavlje 3 gradi na <a href="dan2.html">Poglavlju 2</a> (chat API, <code>.env</code>, FastAPI).
          Novo: <strong>Ollama</strong> kao primarni LLM, ne cloud.</p>
          <div class="ascii-diagram">
ARHITEKTURA dan3-ollama (port 8003)

┌─────────────────────────────────────────────────────────────┐
│  WEB (static/app.js)          CLI (ollama_chat, compare)     │
└──────────────┬────────────────────────────┬───────────────────┘
               ▼                            ▼
┌─────────────────────────────────────────────────────────────┐
│  FastAPI main.py — /api/chat, /compare, /stream, /status   │
└──────────────────────────────┬──────────────────────────────┘
                               ▼
                    Ollama :11434 (Docker)
                    DeepSeek (samo usporedba)
          </div>
          <div class="table-wrapper"><table>
            <thead><tr><th>Funkcija</th><th>Web</th><th>CLI</th></tr></thead>
            <tbody>
              <tr><td>Lokalni chat</td><td>POST /api/chat</td><td>cli/ollama_chat.py</td></tr>
              <tr><td>Usporedba modela</td><td>POST /api/compare</td><td>cli/compare_models.py</td></tr>
              <tr><td>Streaming</td><td>POST /api/stream</td><td>notebook</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="satnica">
          <h2>Plan poglavlja</h2>
          <div class="table-wrapper"><table class="schedule-table">
            <thead><tr><th>Trajanje</th><th>Aktivnost</th><th>Sekcija</th></tr></thead>
            <tbody>
              <tr><td>5 min</td><td>Otvaranje, recap Poglavlja 2</td><td><a href="#satnica">Plan poglavlja</a></td></tr>
              <tr><td>10 min</td><td>Demo — offline Ollama chat</td><td><a href="#blok1">Blok 1</a></td></tr>
              <tr><td>75 min</td><td>Teorija: lokalni LLM, kvantizacija, hardware, Ollama API</td><td><a href="#lokalni-llm">Teorija</a></td></tr>
              <tr><td>90 min</td><td>Praksa: dan3-ollama web aplikacija</td><td><a href="#blok3">Blok 3</a></td></tr>
              <tr><td>30 min</td><td>CLI alati</td><td><a href="#blok3b">Blok 3B</a></td></tr>
              <tr><td>90 min</td><td>Notebook + streaming eksperimenti</td><td><a href="#blok4">Blok 4</a></td></tr>
              <tr><td>30 min</td><td>Vježbe u učionici</td><td><a href="#blok5">Blok 5</a></td></tr>
              <tr><td>15 min</td><td>Diskusija + preview Poglavlja 4</td><td><a href="#blok6">Blok 6</a></td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="blok0-preduslovi">
          <h2>Blok 0 — Preduslovi</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">0</span><h3>Provjera prije početka</h3></div>
            <ul>
              <li>Poglavlje 2 završeno — razumijete chat API i <code>.env</code></li>
              <li>Docker Desktop pokrenut</li>
              <li>Minimum 4 GB slobodnog RAM-a (preporuka 8 GB+)</li>
              <li>Repozitorij kloniran, folder <code>projekti/dan3-ollama</code> postoji</li>
            </ul>
<pre><code class="language-powershell">docker --version
python --version
docker compose version</code></pre>
          </div>
        </section>

        <section id="lokalni-llm">
          <h2>Teorija — Zašto lokalni LLM?</h2>
          <div class="concept-box-dark">
            <p><strong>Analogija:</strong> Cloud LLM = iznajmljivanje auta. Lokalni LLM = vlastiti auto u garaži.
            Plaćate jednom (hardver), vozite koliko hoćete, niko ne vidi kuda idete.</p>
          </div>
          <h3>Cloud vs lokalno</h3>
          <div class="table-wrapper"><table>
            <thead><tr><th>Aspekt</th><th>Cloud (DeepSeek)</th><th>Lokalno (Ollama)</th></tr></thead>
            <tbody>
              <tr><td>Privatnost</td><td>Podaci na tuđem serveru</td><td>Podaci ostaju na vašem računaru</td></tr>
              <tr><td>Trošak po pozivu</td><td>Tokeni × cijena</td><td>0 (nakon hardvera)</td></tr>
              <tr><td>Kvalitet</td><td>Visok (veliki modeli)</td><td>Niži na malim modelima</td></tr>
              <tr><td>Offline</td><td>Ne</td><td>Da</td></tr>
              <tr><td>GDPR / lični podaci</td><td>Procjena rizika</td><td>Lakše opravdati</td></tr>
            </tbody>
          </table></div>
          <h3>GDPR i lični podaci</h3>
          <p>Osobni podaci (JMBG, ocjene, plate) ne bi trebali ići na cloud LLM bez pravne procjene.
          Lokalni model na institucionalnom serveru smanjuje rizik curenja podataka.</p>
          <ul>
            <li>Cloud: brže za prototip, bolji kvalitet odgovora</li>
            <li>Lokalno: obavezno razmotriti za osjetljive podatke</li>
            <li>Hibrid: lokalno za osjetljivo, cloud za opšte zadatke (s anonymizacijom)</li>
          </ul>
        </section>

        <section id="kvantizacija">
          <h2>Teorija — Kvantizacija</h2>
          <p><strong>Intuicija:</strong> Kao smanjenje kvalitete MP3 da stane na telefon — model gubi preciznost brojeva (FP32 → INT4), ali zadržava većinu „znanja“.</p>
          <p>Najčešći format: <code>Q4_K_M</code> — dobar kompromis veličine i kvaliteta.</p>
          <p>7B lokalni model <em>ne može</em> biti ekvivalent GPT-4 — ali je dovoljan za interne alate, sumarizaciju i prototipe.</p>
        </section>

        <section id="hardware">
          <h2>Teorija — Hardware zahtjevi</h2>
          <p>Model mora stati u RAM. GPU ubrzava 10–100×, ali CPU radi (sporije).</p>
          <div class="table-wrapper"><table>
            <thead><tr><th>Model</th><th>RAM</th><th>Brzina (CPU)</th></tr></thead>
            <tbody>
              <tr><td>llama3.2:1b</td><td>~2 GB</td><td>5–15 tok/s</td></tr>
              <tr><td>llama3.2:3b</td><td>~4 GB</td><td>3–8 tok/s</td></tr>
              <tr><td>llama3.1:8b</td><td>~8 GB</td><td>1–4 tok/s</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="ollama-arhitektura">
          <h2>Teorija — Ollama arhitektura</h2>
          <p>Ollama je <strong>daemon</strong> koji servira GGUF modele kao REST API. Modeli se čuvaju u Docker volumenu <code>ollama_models</code>.</p>
          <ul>
            <li><code>/api/generate</code> — jednostavan prompt, bez historije</li>
            <li><code>/api/chat</code> — s historijom poruka</li>
            <li><code>/v1/chat/completions</code> — OpenAI-kompatibilan (koristimo u projektu)</li>
          </ul>
        </section>

        <section id="ollama-api">
          <h2>Teorija — REST vs OpenAI API i streaming</h2>
          <p>Naš projekt koristi OpenAI SDK s <code>base_url=http://localhost:11434/v1</code> — isti kod radi i s DeepSeek i s Ollama.</p>
          <p><strong>Streaming:</strong> model šalje token po token umjesto cijelog odgovora odjednom — bolji UX za duge odgovore.</p>
<pre><code class="language-python">stream = client.chat.completions.create(model="llama3.2:1b", messages=[...], stream=True)
for chunk in stream:
    print(chunk.choices[0].delta.content, end="")</code></pre>
        </section>

        <section id="blok1">
          <h2>Blok 1 — Demo gotovog projekta (9:05)</h2>
          <p>Predavač pokazuje <code>http://localhost:8003</code>:</p>
          <ol>
            <li>Status panel — Ollama Online, RAM, modeli</li>
            <li>Chat na bosanskom — lokalno</li>
            <li>Usporedba DeepSeek vs Ollama — isti prompt</li>
            <li>Streaming — tokeni u realnom vremenu</li>
            <li>Isključen internet — chat i dalje radi</li>
          </ol>
        </section>

        <section id="blok2">
          <h2>Blok 2 — Teorija uživo (9:15)</h2>
          <p>Pratite sekcije: <a href="#lokalni-llm">Lokalni LLM</a>, <a href="#kvantizacija">Kvantizacija</a>,
          <a href="#hardware">Hardware</a>, <a href="#ollama-arhitektura">Arhitektura</a>, <a href="#ollama-api">API</a>.</p>
        </section>

        <section id="blok3">
          <h2>Blok 3 — Pokretanje dan3-ollama (10:45–12:15)</h2>
          <p>Koraci za pokretanje gotovog projekta iz repozitorija. Detalji: <code>projekti/dan3-ollama/INSTALACIJA.md</code>.</p>
          <div class="info-box tip">
            <div class="info-box-title">Shortcut</div>
<pre><code class="language-powershell">cd projekti\\dan3-ollama
copy .env.example .env
pip install -r requirements.txt
uvicorn main:app --reload --port 8003</code></pre>
          </div>
{blok3}
        </section>

        <section id="blok3b">
          <h2>Blok 3B — CLI alati (12:15–12:45)</h2>
          <h3>ollama_chat.py</h3>
          <p>Lokacija: <code>projekti/dan3-ollama/cli/ollama_chat.py</code></p>
<pre><code class="language-powershell">cd projekti\\dan3-ollama
python cli/ollama_chat.py</code></pre>
          <p>Komande: <code>/model llama3.2:1b</code>, <code>/clear</code>, <code>/status</code>, <code>/quit</code></p>
          <h3>compare_models.py</h3>
<pre><code class="language-powershell">python cli/compare_models.py "Objasni prednosti lokalnog LLM-a za firme."</code></pre>
          <div class="checkpoint-box"><strong>Kontrolna tačka:</strong> Oba CLI alata rade u terminalu bez browsera.</div>
        </section>

        <section id="blok4">
          <h2>Blok 4 — Jupyter notebook (13:30)</h2>
          <p>Notebook: <code>projekti/dan3-ollama/notebooks/dan3_ollama.ipynb</code></p>
          <div class="step-card"><div class="step-header"><span class="step-number">1</span><h3>KORAK 0 — RAM i preporuka modela (psutil)</h3></div></div>
          <div class="step-card"><div class="step-header"><span class="step-number">2</span><h3>KORAK 1 — curl /api/tags</h3></div></div>
          <div class="step-card"><div class="step-header"><span class="step-number">3</span><h3>KORAK 2 — Chat preko /v1</h3></div></div>
          <div class="step-card"><div class="step-header"><span class="step-number">4</span><h3>KORAK 3 — Streaming</h3></div></div>
          <div class="step-card"><div class="step-header"><span class="step-number">5</span><h3>KORAK 4 — Usporedba bosanskog odgovora</h3></div></div>
          <div class="step-card"><div class="step-header"><span class="step-number">6</span><h3>KORAK 5 — Raw /api/generate</h3></div>
          <p>Ollama native API bez OpenAI wrappera:</p>
<pre><code class="language-python">import httpx
payload = {{"model": "llama3.2:1b", "prompt": "Zdravo!", "stream": False}}
r = httpx.post("http://localhost:11434/api/generate", json=payload, timeout=60)
print(r.json()["response"])</code></pre></div>
          <h3>Puni notebook kod — KORAK 0</h3>
<pre><code class="language-python">import psutil
ram_gb = psutil.virtual_memory().available / (1024 ** 3)
print(f"Slobodni RAM: {{ram_gb:.1f}} GB")
if ram_gb &lt; 3:
    PREPORUCENI = "llama3.2:1b"
elif ram_gb &lt; 6:
    PREPORUCENI = "llama3.2:3b"
else:
    PREPORUCENI = "llama3.1:8b"
print(f"Preporuceni model: {{PREPORUCENI}}")</code></pre>
          <h3>KORAK 2 — OpenAI SDK + Ollama</h3>
<pre><code class="language-python">from openai import OpenAI
klijent = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
odgovor = klijent.chat.completions.create(
    model="llama3.2:1b",
    messages=[{{"role": "user", "content": "Objasni Ollama jednom recenicom."}}],
)
print(odgovor.choices[0].message.content)</code></pre>
          <h3>KORAK 3 — Streaming u notebooku</h3>
<pre><code class="language-python">stream = klijent.chat.completions.create(
    model="llama3.2:1b",
    messages=[{{"role": "user", "content": "Tri stiha o Sarajevu."}}],
    stream=True,
)
for chunk in stream:
    d = chunk.choices[0].delta.content
    if d:
        print(d, end="", flush=True)</code></pre>
<pre><code class="language-powershell">cd projekti\\dan3-ollama
jupyter lab notebooks/dan3_ollama.ipynb</code></pre>
        </section>

        <section id="blok5">
          <h2>Blok 5 — Vježbe u učionici</h2>
          <div class="exercise-box"><h4>Vježba A</h4><p>Promijenite model na <code>llama3.2:3b</code> (ako RAM dozvoljava) i usporedite brzinu.</p></div>
          <div class="exercise-box"><h4>Vježba B</h4><p>Postavite isto pitanje na bosanskom i engleskom — koja verzija je bolja na lokalnom modelu?</p></div>
          <div class="exercise-box"><h4>Vježba C</h4><p>Isključite internet i demonstrirajte kolegi da chat radi.</p></div>
        </section>

        <section id="blok6">
          <h2>Blok 6 — Diskusija i preview Poglavlja 4</h2>
          <div class="info-box tip">
            <div class="info-box-title">Preview — Poglavlje 4</div>
            <p>Danas ste koristili lokalni model za chat. Poglavlje 4 uvodi <strong>function calling</strong> —
            AI koji poziva Python alate (npr. vremensku prognozu preko Open-Meteo API-ja).
            Vidi <a href="dan4.html">Poglavlje 4 — Function Calling</a>.</p>
          </div>
        </section>

        <section id="kod-objasnjenja">
          <h2>Kod — ključni dijelovi main.py</h2>
          <h3>get_ollama_client()</h3>
          <p>Provjerava <code>/api/tags</code>, vraća OpenAI klijent s <code>base_url=.../v1</code>.
          Za Poglavlje 3 nema cloud fallbacka u chat endpointu — greška je jasna ako Ollama ne radi.</p>
          <h3>POST /api/compare</h3>
          <p><code>asyncio.gather</code> — paralelni pozivi DeepSeek i Ollama. Ako nema DeepSeek key,
          vraća se strukturirana greška u polju <code>deepseek.greska</code>.</p>
          <h3>POST /api/stream</h3>
          <p>SSE generator — <code>StreamingResponse</code> s <code>text/event-stream</code>.
          Frontend čita chunk po chunk i parsira <code>data: {{"token":"..."}}</code>.</p>
          <h3>GET /api/status</h3>
          <p>Kombinuje <code>psutil</code> RAM info + Ollama <code>/api/tags</code> + preporučeni model.</p>
          <h3>ram_info() i preporuci_model()</h3>
          <p>Implementacija blueprint Ispravke 2 — automatski izbor modela prema slobodnom RAM-u.</p>
          <h3>Puni main.py</h3>
          <p>Lokacija: <code>projekti/dan3-ollama/main.py</code></p>
          {embed_code("projekti/dan3-ollama/main.py")}
          <h3>Frontend app.js</h3>
          {embed_code("projekti/dan3-ollama/static/app.js", "javascript")}
          <h3>CLI ollama_chat.py</h3>
          {embed_code("projekti/dan3-ollama/cli/ollama_chat.py")}
        </section>

        <section id="devops">
          <h2>Docker i DevOps napomene</h2>
          <p>Root <code>docker-compose.yml</code> servis <code>ollama</code> dijeli se svim poglavljima.
          Projekt <code>dan3-ollama/docker-compose.yml</code> pokreće samo FastAPI app.</p>
<pre><code class="language-yaml">services:
  dan3-ollama:
    environment:
      - OLLAMA_BASE_URL=http://host.docker.internal:11434
    extra_hosts:
      - "host.docker.internal:host-gateway"</code></pre>
          <p>Na Linuxu možda treba <code>--add-host=host.docker.internal:host-gateway</code>.</p>
          <h3>Swagger / OpenAPI</h3>
          <p>Dok backend radi: <code>http://localhost:8003/docs</code> — testirajte endpointe interaktivno.</p>
        </section>

        <section id="faq-dan3">
          <h2>Česta pitanja (FAQ)</h2>
          {faq_block([
            ("Mogu li bez DeepSeek key?", "Da — chat, stream i CLI rade samo s Ollama."),
            ("Zašto je lokalni model spor?", "CPU inference bez GPU — normalno 5–15 s za kratki odgovor."),
            ("Je li Ollama besplatan?", "Da — open source alat; modeli su besplatni za download."),
            ("Gdje se čuvaju modeli?", "Docker volume ollama_models — ne gube se pri restartu kontejnera."),
            ("Mogu li koristiti GPU?", "Da — NVIDIA Container Toolkit + deploy.resources u compose (napredno)."),
            ("Radi li na bosanskom?", "Llama 3.2 slabiji od DeepSeek na bosanskom — očekujte jednostavnije odgovore."),
            ("Šta ako nemam dovoljno RAM?", "Koristite llama3.2:1b ili zatvorite druge aplikacije prije pull-a."),
            ("Kako ažurirati model?", "docker exec ai-trening-ollama ollama pull llama3.2:1b ponovo."),
          ])}
        </section>

        <section id="troubleshooting">
          <h2>Troubleshooting</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Problem</th><th>Rješenje</th></tr></thead>
            <tbody>
              <tr><td>Ollama offline</td><td><code>docker compose up -d ollama</code> iz root repoa</td></tr>
              <tr><td>model not found</td><td><code>docker exec ai-trening-ollama ollama pull llama3.2:1b</code></td></tr>
              <tr><td>Port 8003 zauzet</td><td><code>netstat -ano | findstr :8003</code></td></tr>
              <tr><td>Docker ne vidi Ollama</td><td><code>OLLAMA_BASE_URL=http://host.docker.internal:11434</code></td></tr>
              <tr><td>Spori odgovori</td><td>Koristite manji model; očekivano na CPU</td></tr>
              <tr><td>DeepSeek usporedba prazna</td><td>Dodajte DEEPSEEK_API_KEY u .env (opciono)</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="vjezbe">
          <h2>Dopunski zadaci za kod kuće</h2>
          <div class="exercise-box"><h4>Vježba 3.1 — Modelfile</h4>
          <p>Kreirajte Modelfile s custom system promptom. Koraci: <code>ollama create moj-asistent -f Modelfile</code>.</p></div>
          <div class="exercise-box"><h4>Vježba 3.2 — Benchmark</h4>
          <p>10 pitanja × 2 modela — tabela trajanja_ms u spreadsheetu.</p></div>
          <div class="exercise-box"><h4>Vježba 3.3 — Privatni dokument</h4>
          <p>Chat lokalno s odlomkom internog dokumenta (bez cloud API-ja).</p></div>
          <div class="exercise-box"><h4>Vježba 3.4 — RAM monitoring</h4>
          <p>Tijekom generisanja pratite RAM u Task Manageru.</p></div>
          <div class="exercise-box"><h4>Vježba 3.5 — API curl</h4>
          <p>Direktno pozovite <code>POST /v1/chat/completions</code> s curl-om.</p>
          <p><strong>Rješenje:</strong></p>
<pre><code class="language-bash">curl http://localhost:11434/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -d '{{"model":"llama3.2:1b","messages":[{{"role":"user","content":"Zdravo"}}]}}'</code></pre></div>
        </section>

        <section id="resursi">
          <h2>Resursi</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Resurs</th><th>Link / putanja</th></tr></thead>
            <tbody>
              <tr><td>Ollama dokumentacija</td><td>https://ollama.com/docs</td></tr>
              <tr><td>Projekat</td><td><code>projekti/dan3-ollama/</code></td></tr>
              <tr><td>INSTALACIJA.md</td><td><code>projekti/dan3-ollama/INSTALACIJA.md</code></td></tr>
              <tr><td>Root docker-compose</td><td><code>docker-compose.yml</code> servis ollama</td></tr>
              <tr><td>Prethodno poglavlje</td><td><a href="dan2.html">dan2.html</a></td></tr>
              <tr><td>Sljedeće poglavlje</td><td><a href="dan4.html">dan4.html</a></td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="pojmovnik">
          <h2>Pojmovnik dana</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Termin</th><th>Definicija</th></tr></thead>
            <tbody>
              <tr><td>Ollama</td><td>Alat za pokretanje lokalnih LLM modela kao REST servisa</td></tr>
              <tr><td>GGUF</td><td>Format datoteke kvantiziranog modela za lokalni inference</td></tr>
              <tr><td>Kvantizacija</td><td>Smanjenje preciznosti težina modela radi manje memorije</td></tr>
              <tr><td>Inference</td><td>Proces generisanja odgovora pokrenutim modelom</td></tr>
              <tr><td>Daemon</td><td>Pozadinski servis koji stalno sluša HTTP zahtjeve</td></tr>
              <tr><td>Streaming</td><td>Slanje odgovora token po token umjesto odjednom</td></tr>
              <tr><td>Lokalni LLM</td><td>Model koji radi na vašem hardveru bez cloud API-ja</td></tr>
              <tr><td>OpenAI-compatible API</td><td>Endpoint koji imitira OpenAI format — olakšava migraciju koda</td></tr>
            </tbody>
          </table></div>
        </section>
"""


def dan4_body() -> str:
    steps = []
    step_defs = [
        (1, "Navigacija u dan4-prognoza",
         """<pre><code class="language-powershell">cd projekti\\dan4-prognoza
dir</code></pre>
            <p>Struktura: <code>main.py</code>, <code>tools/</code>, <code>static/</code>, <code>cli/</code></p>"""),
        (2, "venv i requirements",
         """<pre><code class="language-powershell">python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt</code></pre>"""),
        (3, "Kreirajte .env",
         """<pre><code class="language-powershell">copy .env.example .env</code></pre>
            <p>Obavezno: <code>DEEPSEEK_API_KEY</code> (function calling pouzdanije na cloud modelu).</p>"""),
        (4, "Test Open-Meteo bez AI",
         """<pre><code class="language-powershell">python cli/meteo_direct.py Sarajevo 3</code></pre>
            <div class="expected-output">JSON s poljem "prognoza" i temperaturama po danima</div>"""),
        (5, "Pokrenite backend",
         """<pre><code class="language-powershell">uvicorn main:app --reload --port 8004</code></pre>"""),
        (6, "Web test — function calling",
         """<p>Browser: <code>http://localhost:8004</code></p>
            <p>Pitanje: <em>Kakva je prognoza za Mostar naredna 3 dana?</em></p>
            <p>Tool trace mora pokazati <code>get_weather_forecast</code>.</p>"""),
        (7, "Cache test",
         """<p>Ponovite isto pitanje — u trace rezultatu <code>iz_cachea: true</code>.</p>"""),
        (8, "CLI weather agent",
         """<pre><code class="language-powershell">python cli/weather_agent.py</code></pre>
            <p>Vidite <code>[TOOL CALL]</code> i <code>[RESULT]</code> u terminalu.</p>"""),
        (9, "curl /api/ask",
         """<pre><code class="language-powershell">curl -X POST http://localhost:8004/api/ask -H "Content-Type: application/json" -d "{\\"pitanje\\":\\"Kakvo je vrijeme u Tuzli?\\"}"</code></pre>"""),
        (10, "Pregled tools/weather.py",
         """<p>Otvorite <code>tools/weather.py</code> — cache TTL 300s, timeout 10s.</p>"""),
    ]
    for n, title, inner in step_defs:
        steps.append(step_card(n, title, inner))
    blok3 = "\n".join(steps)

    return f"""
        <div class="day-header">
          <h1>Poglavlje 4 — Function calling: AI koji koristi alate</h1>
          <p class="subtitle">Vremenska prognoza preko Open-Meteo — AI odlučuje kada pozvati alat</p>
          <div class="day-meta">
            <span>&#x1F4C5; Trajanje: 7-8 sati</span>
            <span>&#x1F4BB; Projekt: dan4-prognoza</span>
            <span>&#x1F310; Port: 8004</span>
            <span>&#x1F3AF; Nivo: Tool use</span>
          </div>
        </div>

        <div class="info-box tip">
          <div class="info-box-title">Ciljevi učenja</div>
          <ul>
            <li>Razumjeti function calling flow — AI ne izvršava kod, mi izvršavamo</li>
            <li>Definisati alate s JSON schema (name, description, parameters)</li>
            <li>Implementirati petlju: LLM → tool_call → izvršenje → finalni odgovor</li>
            <li>Integrirati Open-Meteo API s cache-om i timeout-om</li>
            <li>Prikazati tool trace u web UI i CLI</li>
            <li>Stateless <code>/api/ask</code> — bez multi-turn chat historije (kao mini-adresar)</li>
          </ul>
        </div>

        <div class="info-box warning">
          <div class="info-box-title">Web + konzola</div>
          <p><code>dan4-prognoza</code>: web <code>static/</code> + CLI <code>weather_agent.py</code>, <code>meteo_direct.py</code>.</p>
        </div>

        <section id="mapa-dana">
          <h2>Mapa dana</h2>
          <p>Nastavak <a href="dan3.html">Poglavlja 3</a> (Ollama). Danas AI poziva <strong>Python funkcije</strong>.</p>
          <div class="ascii-diagram">
Korisnik → FastAPI → LLM (+ tools schema)
              ↓ tool_call
         tools/weather.py → Open-Meteo API
              ↓ rezultat
         LLM → finalni odgovor + tool_trace
          </div>
        </section>

        <section id="satnica">
          <h2>Plan poglavlja</h2>
          <div class="table-wrapper"><table class="schedule-table">
            <thead><tr><th>Trajanje</th><th>Aktivnost</th><th>Sekcija</th></tr></thead>
            <tbody>
              <tr><td>5 min</td><td>Otvaranje, recap Poglavlja 3</td><td><a href="#satnica">Plan poglavlja</a></td></tr>
              <tr><td>10 min</td><td>Demo — prognoza s tool trace</td><td><a href="#blok1">Blok 1</a></td></tr>
              <tr><td>75 min</td><td>Teorija function calling, schema, Open-Meteo</td><td><a href="#function-calling">Teorija</a></td></tr>
              <tr><td>90 min</td><td>Praksa: dan4-prognoza</td><td><a href="#blok3">Blok 3</a></td></tr>
              <tr><td>30 min</td><td>CLI alati</td><td><a href="#blok3b">Blok 3B</a></td></tr>
              <tr><td>90 min</td><td>Notebook</td><td><a href="#blok4">Blok 4</a></td></tr>
              <tr><td>30 min</td><td>Vježbe</td><td><a href="#blok5">Blok 5</a></td></tr>
              <tr><td>15 min</td><td>Preview Poglavlja 5 (RAG)</td><td><a href="#blok6">Blok 6</a></td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="blok0-preduslovi">
          <h2>Blok 0 — Preduslovi</h2>
          <ul>
            <li>Poglavlje 3 završeno — Ollama opciono, DeepSeek key preporučen</li>
            <li>Internet za Open-Meteo</li>
          </ul>
        </section>

        <section id="function-calling">
          <h2>Teorija — Šta je function calling?</h2>
          <div class="concept-box-dark">
            <p><strong>Analogija:</strong> AI je menadžer — ne radi posao sam, već kaže asistentu
            „pozovi meteorologa za Sarajevo“. Aplikacija (vi) izvršite poziv i vratite rezultat menadžeru.</p>
          </div>
          <div class="ascii-diagram">
FUNCTION CALLING FLOW

  Korisnik: "Kakvo je vrijeme u Sarajevu?"
       │
       ▼
  ┌─────────────┐     tools=[get_weather_forecast, ...]
  │     LLM     │──────────────────────────────────────┐
  └─────────────┘                                      │
       │ tool_call: get_weather_forecast(city=Sarajevo) │
       ▼                                                │
  ┌─────────────┐     HTTP GET Open-Meteo              │
  │  Python fn  │◄─────────────────────────────────────┘
  └─────────────┘
       │ JSON prognoza
       ▼
  ┌─────────────┐
  │     LLM     │  → "Sutra u Sarajevu max 25°C, bez kiše."
  └─────────────┘
          </div>
          <ol>
            <li>Definišemo alate (JSON schema)</li>
            <li>Pošaljemo pitanje + alate modelu</li>
            <li>Model vraća <code>tool_calls</code> (ime + argumenti)</li>
            <li>Mi izvršimo Python funkciju — <strong>nikad ne vjerujte modelu da sam zove API</strong></li>
            <li>Pošaljemo rezultat nazad modelu (<code>role: tool</code>)</li>
            <li>Model generiše korisnički odgovor na bosanskom</li>
          </ol>
          <h3>Razlika od RAG</h3>
          <p>RAG pretražuje <em>statické</em> dokumente u vektorskoj bazi. Function calling dohvaća
          <em>dinamičke</em> podatke u trenutku upita (vrijeme, cijene, status API-ja).</p>
        </section>

        <section id="tool-schema">
          <h2>Teorija — JSON schema alata</h2>
<pre><code class="language-json">{{
  "type": "function",
  "function": {{
    "name": "get_weather_forecast",
    "description": "Dohvata prognozu za grad u BiH",
    "parameters": {{
      "type": "object",
      "properties": {{
        "city": {{ "type": "string" }},
        "days": {{ "type": "integer" }}
      }},
      "required": ["city"]
    }}
  }}
}}</code></pre>
          <p><strong>Opis je ključan</strong> — model čita description da zna KADA koristiti alat.</p>
          <div class="table-wrapper"><table>
            <thead><tr><th>Polje schema</th><th>Svrha</th><th>Primjer</th></tr></thead>
            <tbody>
              <tr><td>name</td><td>Identifikator funkcije u kodu</td><td>get_weather_forecast</td></tr>
              <tr><td>description</td><td>Kada koristiti alat — pišite jasno!</td><td>"Koristi za pitanja o temperaturi, kiši..."</td></tr>
              <tr><td>parameters.type</td><td>Uvijek "object"</td><td>object</td></tr>
              <tr><td>properties</td><td>Argumenti s tipovima</td><td>city: string, days: integer</td></tr>
              <tr><td>required</td><td>Obavezni argumenti</td><td>["city"]</td></tr>
            </tbody>
          </table></div>
          <h3>Tipovi parametara</h3>
          <ul>
            <li><code>string</code> — naziv grada, query</li>
            <li><code>integer</code> — broj dana, limit</li>
            <li><code>enum</code> — fiksna lista vrijednosti (npr. jedinica: celsius|fahrenheit)</li>
            <li><code>array</code> — lista gradova za paralelni upit</li>
          </ul>
        </section>

        <section id="tool-choice">
          <h2>Teorija — tool_choice</h2>
          <ul>
            <li><code>auto</code> — model sam odlučuje</li>
            <li><code>required</code> — mora koristiti neki alat</li>
            <li>Specifičan alat — forsiranje jednog alata</li>
          </ul>
        </section>

        <section id="open-meteo">
          <h2>Teorija — Open-Meteo API</h2>
          <p>Besplatan, bez API ključa, podržava koordinate. Koristimo Forecast API za BiH gradove.</p>
          <p>URL: <code>https://api.open-meteo.com/v1/forecast</code></p>
        </section>

        <section id="primjena-institucije">
          <h2>Teorija — Primjena u realnim sistemima</h2>
          <ul>
            <li>Dohvat podataka iz internih registara (API vašeg fakulteta ili firme)</li>
            <li>Integracija s postojećim REST API-jima — isti pattern kao Open-Meteo</li>
            <li>Automatske notifikacije (email, SMS) — alat kao wrapper oko službenog API-ja</li>
            <li>Validacija broja indeksa, provjera statusa prijave ispita — alat vraća strukturirane podatke</li>
          </ul>
          <div class="info-box warning">
            <div class="info-box-title">Sigurnost</div>
            <p>U produkciji: validirajte argumente alata, ograničite koje alate model smije zvati,
            logirajte svaki tool call (audit trail), nikad ne izvršavajte destruktivne operacije bez potvrde.</p>
          </div>
          <h3>Primjer internog alata (konceptualno)</h3>
<pre><code class="language-python">{{
  "name": "get_employee_count",
  "description": "Broj zaposlenih po odjelu iz interne baze",
  "parameters": {{
    "type": "object",
    "properties": {{"department": {{"type": "string"}}}},
    "required": ["department"]
  }}
}}</code></pre>
        </section>

        <section id="blok1">
          <h2>Blok 1 — Demo</h2>
          <p>Pitanje o vremenu → tool trace → odgovor s temperaturama.</p>
        </section>

        <section id="blok2">
          <h2>Blok 2 — Teorija</h2>
          <p>Linkovi: <a href="#function-calling">Function calling</a>, <a href="#tool-schema">Schema</a>,
          <a href="#open-meteo">Open-Meteo</a>.</p>
        </section>

        <section id="blok3">
          <h2>Blok 3 — dan4-prognoza (10:45–12:15)</h2>
          <p>Redoslijed implementacije u kodu: <code>tools/cities.py</code> → <code>tools/weather.py</code> →
          <code>TOOLS</code> schema u <code>main.py</code> → <code>run_tool_loop</code> → <code>static/</code>.</p>
{blok3}
          <div class="step-card">
            <div class="step-header"><span class="step-number">11</span><h3>Razumijevanje run_tool_loop</h3></div>
            <p>Petlja u main.py:</p>
<pre><code class="language-python">response = await client.chat.completions.create(..., tools=TOOLS, tool_choice="auto")
while response.tool_calls:
    for tc in response.tool_calls:
        result = execute_tool(tc.function.name, tc.function.arguments)
        messages.append({{"role": "tool", "tool_call_id": tc.id, "content": result}})
    response = await client.chat.completions.create(..., messages=messages)</code></pre>
            <p>Maksimalno 3 iteracije — sprječava beskonačnu petlju.</p>
          </div>
        </section>

        <section id="blok3b">
          <h2>Blok 3B — CLI</h2>
          <h3>meteo_direct.py</h3>
<pre><code class="language-powershell">python cli/meteo_direct.py "Banja Luka" 5</code></pre>
          <h3>weather_agent.py</h3>
<pre><code class="language-powershell">python cli/weather_agent.py</code></pre>
        </section>

        <section id="blok4">
          <h2>Blok 4 — Notebook (13:30–15:00)</h2>
          <p>Notebook: <code>projekti/dan4-prognoza/notebooks/dan4_prognoza.ipynb</code></p>
          <div class="step-card"><div class="step-header"><span class="step-number">1</span><h3>KORAK 1 — Setup</h3></div>
<pre><code class="language-python">import sys
sys.path.insert(0, '..')
import subprocess
subprocess.run(['pip', 'install', 'openai', 'httpx', 'python-dotenv', '--quiet'], check=True)</code></pre></div>
          <div class="step-card"><div class="step-header"><span class="step-number">2</span><h3>KORAK 2 — Direktni Meteo</h3></div>
<pre><code class="language-python">from tools.weather import get_weather_forecast
import json
print(json.dumps(get_weather_forecast('Sarajevo', 3), indent=2, ensure_ascii=False))</code></pre></div>
          <div class="step-card"><div class="step-header"><span class="step-number">3</span><h3>KORAK 3 — Schema alata</h3></div>
<pre><code class="language-python">from main import TOOLS
import json
print(json.dumps(TOOLS, indent=2, ensure_ascii=False))</code></pre></div>
          <div class="step-card"><div class="step-header"><span class="step-number">4</span><h3>KORAK 4 — Ručno izvršenje</h3></div>
<pre><code class="language-python">from tools.weather import execute_tool
args = '{{"city": "Mostar", "days": 2}}'
print(execute_tool('get_weather_forecast', args))</code></pre></div>
          <div class="step-card"><div class="step-header"><span class="step-number">5</span><h3>KORAK 5 — Puna petlja</h3></div>
<pre><code class="language-python">import os
from dotenv import load_dotenv
from openai import OpenAI
from main import DEFAULT_SYSTEM, TOOLS
from tools.weather import execute_tool

load_dotenv('../.env')
klijent = OpenAI(api_key=os.getenv('DEEPSEEK_API_KEY'), base_url='https://api.deepseek.com')
messages = [
    {{'role': 'system', 'content': DEFAULT_SYSTEM}},
    {{'role': 'user', 'content': 'Kakva je prognoza za Sarajevo sutra?'}},
]
for i in range(3):
    r = klijent.chat.completions.create(model='deepseek-chat', messages=messages, tools=TOOLS)
    msg = r.choices[0].message
    if not msg.tool_calls:
        print('Odgovor:', msg.content)
        break
    messages.append(msg.model_dump(exclude_none=True))
    for tc in msg.tool_calls:
        print('Tool:', tc.function.name, tc.function.arguments)
        result = execute_tool(tc.function.name, tc.function.arguments)
        messages.append({{'role': 'tool', 'tool_call_id': tc.id, 'content': result}})</code></pre></div>
          <div class="step-card"><div class="step-header"><span class="step-number">6</span><h3>KORAK 6 — Cache</h3></div>
<pre><code class="language-python">import time
t0 = time.time()
get_weather_forecast('Tuzla', 3)
print('Prvi:', time.time()-t0, 's')
t0 = time.time()
r = get_weather_forecast('Tuzla', 3)
print('Drugi (cache):', time.time()-t0, 's', r.get('iz_cachea'))</code></pre></div>
<pre><code class="language-powershell">jupyter lab notebooks/dan4_prognoza.ipynb</code></pre>
        </section>

        <section id="blok5">
          <h2>Blok 5 — Vježbe</h2>
          <div class="exercise-box"><h4>Dodajte grad</h4><p>U <code>tools/cities.py</code> dodajte vaš grad.</p></div>
          <div class="exercise-box"><h4>Paralelni alati</h4><p>Pitanje za dva grada odjednom.</p></div>
        </section>

        <section id="blok6">
          <h2>Blok 6 — Preview Poglavlja 5</h2>
          <div class="info-box tip">
            <p>Poglavlje 5 uvodi <strong>RAG</strong> — pretragu dokumenata preko embeddings i ChromaDB.
            Vidi <a href="dan5.html">Poglavlje 5</a>.</p>
          </div>
        </section>

        <section id="kod-objasnjenja">
          <h2>Kod — run_tool_loop i alati</h2>
          <p>Petlja u <code>main.py</code> — max 3 iteracije, append <code>role: tool</code> poruka.</p>
          <p>Cache u <code>tools/weather.py</code> — TTL 300 sekundi, ključ <code>grad:dani</code>.</p>
          <h3>tools/cities.py</h3>
          {embed_code("projekti/dan4-prognoza/tools/cities.py")}
          <h3>tools/weather.py</h3>
          {embed_code("projekti/dan4-prognoza/tools/weather.py")}
          <h3>main.py — TOOLS schema i petlja</h3>
          {embed_code("projekti/dan4-prognoza/main.py")}
          <h3>CLI weather_agent.py</h3>
          {embed_code("projekti/dan4-prognoza/cli/weather_agent.py")}
          <h3>Web app.js</h3>
          {embed_code("projekti/dan4-prognoza/static/app.js", "javascript")}
          <h3>CLI meteo_direct.py</h3>
          {embed_code("projekti/dan4-prognoza/cli/meteo_direct.py")}
        </section>

        <section id="open-meteo-primjer">
          <h2>Open-Meteo — primjer odgovora</h2>
<pre><code class="language-json">{{
  "grad": "Sarajevo",
  "dani": 3,
  "prognoza": [
    {{"datum": "2026-06-07", "temp_max_c": 24.5, "temp_min_c": 12.1, "padavine_mm": 0.0}},
    {{"datum": "2026-06-08", "temp_max_c": 26.0, "temp_min_c": 13.4, "padavine_mm": 1.2}}
  ],
  "iz_cachea": false
}}</code></pre>
        </section>

        <section id="faq-dan4">
          <h2>FAQ — Poglavlje 4</h2>
          {faq_block([
            ("Trebam li API key za vrijeme?", "Ne — Open-Meteo je besplatan."),
            ("Zašto model ne poziva alat?", "Poboljšajte description u schema; koristite DeepSeek."),
            ("Šta je tool_trace?", "Lista svih izvršenih alata u jednom zahtjevu — za debug i audit."),
            ("Koliko traje cache?", "300 sekundi (WEATHER_CACHE_TTL u .env)."),
            ("Mogu li dodati grad?", "Da — u tools/cities.py dodajte lat/lon."),
            ("Paralelni tool calls?", "DeepSeek može vratiti više tool_calls u jednom koraku."),
            ("Je li sigurno za produkciju?", "Dodajte rate limiting, auth, validaciju argumenata."),
            ("RAG vs function calling?", "RAG = statični dokumenti; tools = dinamički live podaci."),
          ])}
        </section>

        <section id="troubleshooting">
          <h2>Troubleshooting</h2>
          <div class="table-wrapper"><table>
            <tbody>
              <tr><td>Model ne poziva alat</td><td>Koristite DeepSeek; poboljšajte description u schema</td></tr>
              <tr><td>Open-Meteo timeout</td><td>Povećajte OPEN_METEO_TIMEOUT</td></tr>
              <tr><td>Grad nije pronađen</td><td>GET /api/cities — lista podržanih</td></tr>
              <tr><td>Port 8004 zauzet</td><td>netstat / taskkill</td></tr>
              <tr><td>Invalid tool args</td><td>Provjerite JSON u execute_tool</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="vjezbe">
          <h2>Zadaci za kod kuće</h2>
          <div class="exercise-box"><h4>4.1</h4><p>Alat za konverziju valuta (ECB API).</p></div>
          <div class="exercise-box"><h4>4.2</h4><p>tool_choice=required — uvijek pozovite alat.</p></div>
          <div class="exercise-box"><h4>4.3</h4><p>Log svih tool poziva u fajl.</p></div>
          <div class="exercise-box"><h4>4.4</h4><p>Test s Ollama — usporedite pouzdanost tool choice.</p></div>
          <div class="exercise-box"><h4>4.5</h4><p>Simulirajte pad API-ja — graceful error poruka.</p>
          <p><strong>Rješenje:</strong> Privremeno postavite <code>OPEN_METEO_TIMEOUT=0.001</code> u .env i ponovite upit — očekujte JSON s poljem <code>greska</code>.</p></div>
        </section>

        <section id="resursi">
          <h2>Resursi</h2>
          <div class="table-wrapper"><table>
            <tbody>
              <tr><td>Open-Meteo docs</td><td>https://open-meteo.com/en/docs</td></tr>
              <tr><td>OpenAI function calling</td><td>https://platform.openai.com/docs/guides/function-calling</td></tr>
              <tr><td>Projekat</td><td><code>projekti/dan4-prognoza/</code></td></tr>
              <tr><td>Prethodno poglavlje</td><td><a href="dan3.html">dan3.html</a></td></tr>
              <tr><td>Sljedeće poglavlje</td><td><a href="dan5.html">dan5.html</a></td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="pojmovnik">
          <h2>Pojmovnik</h2>
          <div class="table-wrapper"><table>
            <tbody>
              <tr><td>Function calling</td><td>Mehanizam gdje LLM vraća strukturirani zahtjev za izvršenje funkcije</td></tr>
              <tr><td>Tool use</td><td>Sinonim za function calling</td></tr>
              <tr><td>JSON schema</td><td>Opis parametara alata koji model mora poštovati</td></tr>
              <tr><td>tool_choice</td><td>Parametar koji kontroliše da li/koji alat model mora koristiti</td></tr>
              <tr><td>tool_trace</td><td>Log izvršenih alata u našem projektu</td></tr>
              <tr><td>Open-Meteo</td><td>Besplatan API za vremensku prognozu</td></tr>
              <tr><td>Cache TTL</td><td>Vrijeme koliko keširani odgovor važi (300s)</td></tr>
              <tr><td>Agent loop</td><td>Ponavljajući ciklus LLM → alat → LLM</td></tr>
            </tbody>
          </table></div>
        </section>
"""


def main():
    d3 = shell(
        "Poglavlje 3 — Ollama: Lokalni LLM",
        "dan3", "dan2.html", "Poglavlje 2 — Chat i JSON",
        "dan4.html", "Poglavlje 4 — Function Calling",
        dan3_body(),
    )
    d4 = shell(
        "Poglavlje 4 — Function Calling",
        "dan4", "dan3.html", "Poglavlje 3 — Ollama",
        "dan5.html", "Poglavlje 5 — RAG",
        dan4_body(),
    )
    (ROOT / "dan3.html").write_text(d3, encoding="utf-8")
    (ROOT / "dan4.html").write_text(d4, encoding="utf-8")
    print(f"dan3.html: {len(d3.splitlines())} lines")
    print(f"dan4.html: {len(d4.splitlines())} lines")


if __name__ == "__main__":
    main()
