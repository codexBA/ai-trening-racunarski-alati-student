"""Restructure docs/dan2.html: theory focus, code moved to uputstva."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAN2 = ROOT / "docs" / "dan2.html"


def extract_section(html: str, section_id: str) -> str:
    pattern = rf'(\s*<section id="{re.escape(section_id)}">.*?</section>)'
    m = re.search(pattern, html, re.DOTALL)
    if not m:
        raise ValueError(f"Section not found: {section_id}")
    return m.group(1)


def remove_section(html: str, section_id: str) -> str:
    pattern = rf'\s*<section id="{re.escape(section_id)}">.*?</section>'
    return re.sub(pattern, "", html, count=1, flags=re.DOTALL)


def slim_bloc1a() -> str:
    return """
        <section id="blok1a-saljivi">
          <h2>Blok 1A — Šaljivi Asistent (9:15–10:15)</h2>
          <p>
            Prvi hands-on projekat: chatbot s <strong>5 persona</strong> i <strong>temperature sliderom</strong>.
            Cilj je razumjeti Chat API i system prompt <em>bez</em> historije razgovora.
          </p>

          <div class="info-box tip">
            <div class="info-box-title">Šta ovaj projekat demonstrira</div>
            <ul>
              <li><strong>Chat API</strong> — <code>messages</code> s rolama <code>system</code> i <code>user</code> (samo 2 poruke)</li>
              <li><strong>System prompt</strong> — jedna instrukcija potpuno mijenja stil odgovora</li>
              <li><strong>Temperatura</strong> — 0.0 vs 1.5 utiče na kreativnost i predvidivost</li>
              <li><strong>Stateless API</strong> — model ne pamti; svaki poziv je nezavisan</li>
            </ul>
          </div>

          <div class="ascii-diagram">ARHITEKTURA — Šaljivi Asistent (port 8017)

Browser ──POST /api/chat──▶ FastAPI ──▶ DeepSeek / Ollama
         {poruka, persona, temp}     messages: [system, user]  ← SAMO 2 PORUKE</div>

          <div class="info-box tip">
            <div class="info-box-title">Korak-po-korak kodiranje</div>
            <p>
              Instalacija, VS Code setup, objašnjenje svake linije <code>main.py</code> i testiranje:
              <a href="../projekti/dan2-saljivi-asistent/uputstvo.html" target="_blank"><strong>projekti/dan2-saljivi-asistent/uputstvo.html</strong></a>
            </p>
          </div>

          <h3>Eksperimenti (u browseru, nakon pokretanja)</h3>
          <ol>
            <li><strong>Iste persone:</strong> Pošaljite "Šta misliš o programiranju?" svakoj od 5 persona — uporedite ton</li>
            <li><strong>Temperatura:</strong> Ista persona, "Reci mi vic" na 0.0, 0.7 i 1.5</li>
            <li><strong>Vlastita persona:</strong> Dodajte 6. personu u <code>PERSONE</code> dict (vidi uputstvo)</li>
            <li><strong>Dokaz bez memorije:</strong> "Moje ime je Ahmet." → "Kako se zovem?" — model ne zna</li>
          </ol>

          <div class="checkpoint-box">
            <strong>Kontrolna tačka:</strong> Aplikacija radi na portu 8017. Razumijete zašto model ne pamti razgovor i kako system prompt mijenja ponašanje.
          </div>
        </section>"""


def slim_bloc1b() -> str:
    return """
        <section id="blok1b-kviz">
          <h2>Blok 1B — Kviz Majstor (10:30–11:45)</h2>
          <p>
            Kviz koji čita pitanja iz <strong>JSON fajla</strong> i AI ocjenjuje odgovore kao <strong>strukturirani JSON</strong>
            s <strong>Pydantic</strong> validacijom.
          </p>

          <div class="info-box tip">
            <div class="info-box-title">Šta ovaj projekat demonstrira (novo u odnosu na 1A)</div>
            <ul>
              <li><strong>JSON kao izvor podataka</strong> — <code>kviz.json</code> učitan u Python</li>
              <li><strong>response_format</strong> — forsiranje JSON outputa od LLM-a</li>
              <li><strong>Pydantic</strong> — <code>Field(ge=0, le=10)</code> štiti od loših LLM odgovora</li>
              <li><strong>Anti-varanje</strong> — <code>tacan_odgovor</code> ostaje na serveru, ne u browseru</li>
            </ul>
          </div>

          <div class="ascii-diagram">PROGRESIJA: Blok 1A (slobodan tekst) → Blok 1B (strukturirani JSON) → Film Chat (sve + historija)</div>

          <div class="info-box tip">
            <div class="info-box-title">Korak-po-korak kodiranje</div>
            <p>
              Kompletno uputstvo od nule (VS Code, svaka linija koda, API, frontend, testiranje):
              <a href="../projekti/dan2-kviz-majstor/uputstvo.html" target="_blank"><strong>projekti/dan2-kviz-majstor/uputstvo.html</strong></a>
            </p>
          </div>

          <h3>Eksperimenti</h3>
          <ol>
            <li>Igrajte kviz — tačan, netačan i "skoro tačan" odgovor; pogledajte JSON preview</li>
            <li>Dodajte 3 vlastita pitanja u <code>kviz.json</code></li>
            <li>Promijenite scoring na 0–100 u Pydantic modelu</li>
            <li>Testirajte s Ollama — primijetite fallback kad JSON nije validan</li>
          </ol>

          <div class="checkpoint-box">
            <strong>Kontrolna tačka:</strong> Razumijete razliku slobodnog teksta i strukturiranog JSON outputa; znate zašto <code>response_format</code> i Pydantic postoje.
          </div>
        </section>"""


def slim_bloc3() -> str:
    return """
        <section id="blok3">
          <h2>Blok 3 — Film Chat — glavni projekat (13:00–14:15)</h2>
          <p>
            Kombinuje sve iz Bloka 1A i 1B: <strong>chat s historijom</strong>, <strong>JSON katalog filmova</strong>,
            <strong>strukturirani JSON preporuka</strong>, <strong>token counting</strong> i CLI alati.
          </p>

          <div class="info-box tip">
            <div class="info-box-title">Šta ovaj projekat demonstrira</div>
            <ul>
              <li><strong>Historija razgovora</strong> — frontend šalje cijeli <code>messages</code> niz; API je stateless</li>
              <li><strong>JSON baza podataka</strong> — 40 filmova iz <code>podaci/filmovi.json</code> u system promptu</li>
              <li><strong>Dva tipa endpointa</strong> — chat (slobodan tekst) i preporuka (strukturirani JSON)</li>
              <li><strong>Token tracking</strong> — zašto duži razgovor košta više</li>
              <li><strong>Web + CLI</strong> — isti backend, različiti klijenti</li>
            </ul>
          </div>

          <div class="ascii-diagram">ARHITEKTURA dan2-film-chat (port 8002)

Web (app.js) + CLI ──▶ FastAPI main.py ──▶ DeepSeek / Ollama
  historija[]              /api/chat              +
  POST /api/preporuci      filmovi.json (40)</div>

          <div class="info-box tip">
            <div class="info-box-title">Korak-po-korak kodiranje — OBAVEZNO uputstvo</div>
            <p>
              Gradnja od nule (VS Code, main.py linija po linija, frontend, CLI, notebook, API, Docker):
              <a href="../projekti/dan2-film-chat/uputstvo.html" target="_blank"><strong>projekti/dan2-film-chat/uputstvo.html</strong></a>
            </p>
            <p>Brzi start ako projekat već postoji: <code>cd projekti/dan2-film-chat</code> → aktiviraj venv → <code>uvicorn main:app --reload --port 8002</code></p>
          </div>

          <h3>Konceptualni eksperimenti (nakon pokretanja)</h3>
          <ol>
            <li><strong>Chat s historijom:</strong> 3 poruke gdje treća referencira prvu — zatim obrišite historiju i ponovite treću bez konteksta</li>
            <li><strong>System prompt:</strong> Promijenite ulogu u textarea (npr. haiku stil) bez mijenjanja Python koda</li>
            <li><strong>JSON preporuka:</strong> Panel ili <code>/docs</code> → <code>POST /api/preporuci</code></li>
            <li><strong>DevTools Network:</strong> Pratite rast <code>poruke</code> niza u svakom POST zahtjevu</li>
            <li><strong>Chat bez historije u Swaggeru:</strong> Dva odvojena POST poziva s jednom porukom — model ne zna kontekst</li>
          </ol>

          <div class="checkpoint-box">
            <strong>Kontrolna tačka:</strong> Film Chat radi na 8002. Chat pamti kontekst kroz 3+ poruke. JSON preporuka vraća validan objekat. Razumijete da historiju čuva aplikacija, ne model.
          </div>
        </section>"""


def slim_bloc3b() -> str:
    return """
        <section id="blok3b">
          <h2>Blok 3B — CLI aplikacije (14:15–14:45)</h2>
          <p>
            Dva konzolna alata rade <em>isti backend</em> kao web — bez browsera, za dublje razumijevanje API-ja.
          </p>

          <div class="table-wrapper">
            <table>
              <thead><tr><th>Funkcija</th><th>Web</th><th>CLI</th></tr></thead>
              <tbody>
                <tr><td>Chat + historija</td><td><code>app.js</code></td><td><code>cli/chat_client.py</code></td></tr>
                <tr><td>Strukturirani JSON</td><td>JSON panel</td><td><code>cli/json_extractor.py</code></td></tr>
                <tr><td>Token tracking</td><td><code>#chat-meta</code></td><td>ispis nakon svake poruke</td></tr>
              </tbody>
            </table>
          </div>

          <div class="info-box tip">
            <div class="info-box-title">Zašto CLI?</div>
            <p>Vidite svaki korak komunikacije s API-jem bez "magije" browsera. CLI je osnova za automatizaciju (skripte, batch, CI).</p>
            <p>Detaljno objašnjenje koda i pokretanje: <a href="../projekti/dan2-film-chat/uputstvo.html#cli">Film Chat uputstvo — sekcija CLI</a></p>
          </div>

          <div class="checkpoint-box">
            <strong>Kontrolna tačka:</strong> Pokrenuli ste <code>chat_client.py</code> i <code>json_extractor.py</code>; razumijete paralelu web ↔ CLI.
          </div>
        </section>"""


def slim_bloc4() -> str:
    return """
        <section id="blok4">
          <h2>Blok 4 — Jupyter notebook</h2>
          <p>
            Notebook <code>notebooks/dan2_chat.ipynb</code> (ili ćelije u uputstvu) demonstrira iste koncepte u interaktivnom Pythonu —
            lakše za eksperimentisanje nego restart servera.
          </p>

          <div class="info-box tip">
            <div class="info-box-title">Šta notebook pokriva</div>
            <ul>
              <li>Rast <code>messages</code> niza i input tokena kroz 3 poruke</li>
              <li>JSON preporuka s <code>response_format</code> i Pydantic validacijom</li>
              <li>System prompt eksperiment — različite persone, isti model</li>
              <li>Chat <strong>bez</strong> historije — namjerno loš follow-up</li>
              <li>Truncation strategija — trade-off trošak vs kontekst</li>
            </ul>
            <p>Korak-po-korak ćelije: <a href="../projekti/dan2-film-chat/uputstvo.html#notebook">Film Chat uputstvo — Jupyter</a></p>
          </div>
        </section>"""


def zasto_tri_projekta() -> str:
    return """
        <section id="zasto-tri-projekta">
          <h2>Zašto tri projekta — progresija učenja</h2>
          <p>
            Poglavlje 2 namjerno dijeli složenost u tri koraka. Svaki projekat uvodi <em>jedan ili dva nova koncepta</em>
            prije nego što ih spojimo u glavni Film Chat.
          </p>

          <div class="table-wrapper">
            <table>
              <thead>
                <tr><th>Projekt</th><th>Port</th><th>Novi koncepti</th><th>Uputstvo</th></tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Šaljivi Asistent</strong></td>
                  <td>8017</td>
                  <td>Chat API, system prompt, temperatura, stateless (2 poruke)</td>
                  <td><a href="../projekti/dan2-saljivi-asistent/uputstvo.html">uputstvo.html</a></td>
                </tr>
                <tr>
                  <td><strong>Kviz Majstor</strong></td>
                  <td>8018</td>
                  <td>JSON podaci, strukturirani output, Pydantic, response_format</td>
                  <td><a href="../projekti/dan2-kviz-majstor/uputstvo.html">uputstvo.html</a></td>
                </tr>
                <tr>
                  <td><strong>Film Chat</strong></td>
                  <td>8002</td>
                  <td>Sve zajedno + historija, tokeni, CLI, katalog od 40 filmova</td>
                  <td><a href="../projekti/dan2-film-chat/uputstvo.html">uputstvo.html</a></td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="info-box warning">
            <div class="info-box-title">Podjela dokumentacije</div>
            <p>
              <strong>Ovaj dokument (<code>docs/dan2.html</code>)</strong> objašnjava <em>zašto</em> i <em>šta</em> — teorija, koncepti, eksperimenti u browseru.<br>
              <strong>Projektna uputstva (<code>projekti/*/uputstvo.html</code>)</strong> vode <em>kako</em> — VS Code, kod linija po linija, API, testiranje.
            </p>
          </div>
        </section>"""


def slim_bloc0() -> str:
    return """
        <section id="blok0-preduslovi">
          <h2>Blok 0 — Preduslovi (prije 9:00)</h2>
          <p>Poglavlje 2 gradi na <a href="dan1.html">Poglavlju 1</a>. Provjerite prije početka:</p>
          <ul class="checklist">
            <li>Python 3.11+ i VS Code rade (<code>python --version</code>)</li>
            <li>Možete aktivirati <code>venv</code> u bilo kojem projektu</li>
            <li><code>.env</code> s DeepSeek ključem ili pokrenuta Ollama</li>
            <li><code>podaci/filmovi.json</code> postoji (40 filmova) — za Film Chat</li>
          </ul>
          <p>Detaljna provjera okruženja: <a href="dan1.html#blok0-preduslovi">Poglavlje 1 — preduslovi</a>. Setup po projektu: vidi uputstva u tabeli iznad.</p>
        </section>"""


def patch_mapa_dana(section: str) -> str:
    insert = """
          <h3>Uputstva projekata (korak-po-korak kod)</h3>
          <div class="table-wrapper">
            <table>
              <thead><tr><th>Projekt</th><th>Port</th><th>Uputstvo</th></tr></thead>
              <tbody>
                <tr><td>Šaljivi Asistent</td><td>8017</td><td><a href="../projekti/dan2-saljivi-asistent/uputstvo.html">uputstvo.html</a></td></tr>
                <tr><td>Kviz Majstor</td><td>8018</td><td><a href="../projekti/dan2-kviz-majstor/uputstvo.html">uputstvo.html</a></td></tr>
                <tr><td>Film Chat</td><td>8002</td><td><a href="../projekti/dan2-film-chat/uputstvo.html">uputstvo.html</a></td></tr>
              </tbody>
            </table>
          </div>
"""
    section = section.replace(
        "<h3>Redoslijed čitanja</h3>",
        insert + "\n          <h3>Redoslijed čitanja</h3>",
    )
    # Update reading order
    old_ol = """<ol>
            <li><a href="#blok0-preduslovi">Blok 0</a> — preduslovi i provjera</li>
            <li><a href="#blok1a-saljivi">Blok 1A</a> — Šaljivi Asistent (chat API, system prompt, temperatura)</li>
            <li><a href="#blok1b-kviz">Blok 1B</a> — Kviz Majstor (JSON podaci, strukturirani output, Pydantic)</li>
            <li><a href="#blok2">Blok 2</a> — Teorija (<a href="#chat-llm">Chat</a>, <a href="#system-prompt">System prompt</a>, <a href="#json-output">JSON</a>)</li>
            <li><a href="#blok3">Blok 3</a> — dan2-film-chat (backend + web test)</li>
            <li><a href="#blok3b">Blok 3B</a> — CLI alati</li>
            <li><a href="#blok4">Notebook</a> → <a href="#vjezbe">Vježbe</a></li>
          </ol>"""
    new_ol = """<ol>
            <li><a href="#blok0-preduslovi">Blok 0</a> — preduslovi</li>
            <li><a href="#zasto-tri-projekta">Zašto tri projekta</a> — progresija</li>
            <li><a href="#blok1a-saljivi">Blok 1A</a> → <a href="#blok1b-kviz">1B</a> → <a href="#blok3">3</a> — koncepti + link na uputstva</li>
            <li><a href="#chat-llm">Teorija</a> — chat, system prompt, JSON, modeli (~45 min)</li>
            <li><a href="#blok3b">Blok 3B</a> / <a href="#blok4">Notebook</a> — CLI i Jupyter</li>
            <li><a href="#blok5">Vježbe</a> i <a href="#blok6">refleksija</a></li>
          </ol>"""
    return section.replace(old_ol, new_ol)


def patch_hero_info(html: str) -> str:
    box = """
        <div class="info-box tip">
          <div class="info-box-title">Kako koristiti dokumentaciju Poglavlja 2</div>
          <p>
            <strong><code>docs/dan2.html</code></strong> (ovaj dokument) — teorija, zašto radimo projekte, ključni koncepti.<br>
            <strong><code>projekti/*/uputstvo.html</code></strong> — korak-po-korak kodiranje u VS Code-u.
          </p>
        </div>
"""
    return html.replace(
        '<div class="info-box warning">\n          <div class="info-box-title">Napomena: Web + konzola',
        box + '\n        <div class="info-box warning">\n          <div class="info-box-title">Napomena: Web + konzola',
        1,
    )


def patch_theory_chat_llm(section: str) -> str:
    section = section.replace(
        "<h3>Kako to implementira dan2-film-chat</h3>",
        '<h3>Kako to vidite u projektu</h3>\n          <p>Implementacija u <a href="../projekti/dan2-film-chat/uputstvo.html">Film Chat uputstvu</a> — endpoint <code>POST /api/chat</code> prima cijeli <code>poruke</code> niz.</p>\n          <h3>Kako to implementira dan2-film-chat (ukratko)</h3>',
    )
    return section


def main():
    html = DAN2.read_text(encoding="utf-8")

    # Extract sections to keep
    head_end = html.index('<section id="mapa-dana">')
    head = html[:head_end]
    foot_start = html.index('<section id="troubleshooting">')
    foot = html[foot_start:]

    mapa = patch_mapa_dana(extract_section(html, "mapa-dana"))
    satnica = extract_section(html, "satnica")
    theory_ids = ["chat-llm", "system-prompt", "prompting", "json-output", "usporedba-modela"]
    theory = "".join(extract_section(html, sid) for sid in theory_ids)
    theory = patch_theory_chat_llm(theory)
    blok1 = extract_section(html, "blok1")
    blok5 = extract_section(html, "blok5")
    blok6 = extract_section(html, "blok6")

    head = patch_hero_info(head)

    body = (
        mapa
        + satnica
        + slim_bloc0()
        + zasto_tri_projekta()
        + blok1
        + slim_bloc1a()
        + slim_bloc1b()
        + slim_bloc3()
        + theory
        + slim_bloc3b()
        + slim_bloc4()
        + blok5
        + blok6
        + foot
    )

    out = head + body
  # Remove kod-objasnjenja if still present
    out = remove_section(out, "kod-objasnjenja")
    out = remove_section(out, "blok2")

    DAN2.write_text(out, encoding="utf-8")
    lines = len(out.splitlines())
    pre = out.count("<pre>")
    print(f"Written dan2.html: {lines} lines, {pre} pre blocks")


if __name__ == "__main__":
    main()
