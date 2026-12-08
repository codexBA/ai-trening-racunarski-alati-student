# -*- coding: utf-8 -*-
"""Apply theory-first restructuring to docs/dan2.html per plan."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAN2 = ROOT / "docs" / "dan2.html"


def extract_section(html: str, section_id: str) -> str:
    m = re.search(
        rf'(\s*<section id="{re.escape(section_id)}">.*?</section>)',
        html,
        re.DOTALL,
    )
    if not m:
        raise ValueError(f"Section not found: {section_id}")
    return m.group(1)


def remove_section(html: str, section_id: str) -> str:
    return re.sub(
        rf'\s*<section id="{re.escape(section_id)}">.*?</section>',
        "",
        html,
        count=1,
        flags=re.DOTALL,
    )


NEW_SECTIONS_AFTER_TEORIJA_UVOD = """
        <section id="most-dan1-dan2">
          <h2>Most s Poglavlja 1 — od jednog prompta do messages niza</h2>
          <p>
            Na <a href="dan1.html">Poglavlju 1</a> slali ste jedan tekstualni <code>prompt</code> modelu i dobili odgovor.
            Poglavlje 2 uvodi <strong>chat API</strong> — umjesto jednog stringa šaljete <strong>niz poruka</strong> s ulogama.
            To je fundamentalna promjena: razgovor postaje strukturiran zapis, ne jednokratni upit.
          </p>

          <div class="table-wrapper">
            <table>
              <thead>
                <tr><th>Aspekt</th><th>Poglavlje 1</th><th>Poglavlje 2</th></tr>
              </thead>
              <tbody>
                <tr>
                  <td>Format poziva</td>
                  <td>Jedan <code>prompt</code> string (ili kratki chat)</td>
                  <td><code>messages[]</code> — niz <code>{role, content}</code> objekata</td>
                </tr>
                <tr>
                  <td>Pamćenje</td>
                  <td>Svaki poziv izoliran</td>
                  <td>I dalje izoliran — ali <em>vi</em> šaljete historiju u nizu</td>
                </tr>
                <tr>
                  <td>API endpoint (OpenAI SDK)</td>
                  <td><code>completions.create</code> (legacy) ili kratak chat</td>
                  <td><code>chat.completions.create</code> s <code>messages</code></td>
                </tr>
                <tr>
                  <td>Output</td>
                  <td>Slobodan tekst</td>
                  <td>Slobodan tekst <strong>ili</strong> strukturirani JSON</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="info-box tip">
            <div class="info-box-title">Šta ostaje isto</div>
            <ul>
              <li><code>get_llm_client()</code> — isti klijent za DeepSeek i Ollama</li>
              <li><code>.env</code> i API ključevi</li>
              <li>Tokeni, cijena po pozivu, <a href="dan1.html#temperatura">temperatura</a></li>
              <li>FastAPI kao HTTP sloj između browsera i LLM-a</li>
            </ul>
          </div>

          <pre><code class="language-python"># Poglavlje 1 — jedan prompt
odgovor = klijent.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "user", "content": "Objasni šta je token u 2 rečenice."}],
)

# Poglavlje 2 — višestruke poruke s ulogama
odgovor = klijent.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "Ti si edukativni asistent. Odgovaraj na bosanskom."},
        {"role": "user", "content": "Objasni šta je token."},
        {"role": "assistant", "content": "Token je najmanja jedinica teksta..."},
        {"role": "user", "content": "Daj mi analogiju iz stvarnog života."},
    ],
)</code></pre>

          <div class="checkpoint-box">
            <strong>Za predavača:</strong> Recite studentima: "Poglavlje 2 ne mijenja alate — mijenja <em>format razgovora</em>.
            Umjesto jednog pitanja, gradimo zapisnik koji šaljemo svaki put."
          </div>
        </section>

        <section id="arhitektura-chat">
          <h2>Arhitektura chat aplikacije — tri sloja</h2>
          <p>
            Chat aplikacija nije "AI u browseru". To su tri odvojena sloja koja rade zajedno.
            Razumijevanje ovoga pomaže da ne zbunite <em>gdje</em> živi memorija razgovora.
          </p>

          <div class="ascii-diagram">┌─────────────────────────────────────────────────────────────────┐
│  SLOJ 1: KLIJENT (browser ili CLI)                               │
│  • Drži niz historija[] u memoriji                               │
│  • Na svaki klik "Pošalji" šalje CIJELI niz na backend           │
│  • NE zove LLM direktno — šalje HTTP na vaš server               │
└──────────────────────────────┬──────────────────────────────────┘
                               │ POST /api/chat  {poruke: [...]}
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  SLOJ 2: BACKEND (FastAPI — nije AI, samo HTTP most)             │
│  • Prima poruke od klijenta                                      │
│  • Dodaje system prompt + JSON katalog                           │
│  • Poziva LLM API, vraća odgovor + ažuriranu historiju           │
└──────────────────────────────┬──────────────────────────────────┘
                               │ chat.completions.create(messages=...)
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  SLOJ 3: LLM (DeepSeek / Ollama) — STATELESS                     │
│  • Ne pamti NIŠTA između poziva                                  │
│  • Svaki poziv mora sadržavati sav kontekst u messages[]         │
└─────────────────────────────────────────────────────────────────┘</div>

          <p>
            <strong>FastAPI nije umjetna inteligencija</strong> — to je posrednik koji sklapa poruke,
            broji tokene i prosljeđuje zahtjev. Logiku "pamćenja" implementira klijent (frontend ili CLI),
            ne model. Detaljna implementacija: <a href="../projekti/dan2-film-chat/uputstvo.html">Film Chat uputstvo</a>.
          </p>

          <div class="table-wrapper">
            <table>
              <thead><tr><th>Klijent</th><th>Prednost</th><th>Kad koristiti</th></tr></thead>
              <tbody>
                <tr><td>Web (browser)</td><td>Vizualno, demo studentima, DevTools Network</td><td>Predavanje, hosting</td></tr>
                <tr><td>CLI (terminal)</td><td>Vidite svaki API korak bez "magije" browsera</td><td>Dublje razumijevanje, automatizacija</td></tr>
              </tbody>
            </table>
          </div>
        </section>
"""

TEMPERATURA_SECTION = """
        <section id="temperatura-chat">
          <h2>Temperatura u kontekstu chata i JSON-a</h2>
          <p>
            Temperatura kontroliše <strong>slučajnost</strong> odgovora modela. Punu teoriju pokrivamo na
            <a href="dan1.html#temperatura">Poglavlju 1</a>; ovdje fokusiramo <em>kada koju vrijednost</em> u chat aplikacijama Poglavlja 2.
          </p>

          <div class="table-wrapper">
            <table>
              <thead>
                <tr><th>Temperatura</th><th>Ponašanje</th><th>Kad koristiti na Poglavlju 2</th></tr>
              </thead>
              <tbody>
                <tr>
                  <td><code>0.0</code></td>
                  <td>Deterministički — isti input → gotovo isti output</td>
                  <td>JSON output (<code>response_format</code>), klasifikacija, ocjenjivanje kviza</td>
                </tr>
                <tr>
                  <td><code>0.3–0.7</code></td>
                  <td>Balans — konzistentan ali prirodan ton</td>
                  <td>Informativni chat (Film Chat default ~0.7)</td>
                </tr>
                <tr>
                  <td><code>1.0–1.5</code></td>
                  <td>Kreativan, nepredvidiv, više varijacije</td>
                  <td>Šaljivi Asistent — persone, vicevi, eksperimenti</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="concept-box-dark">
            <strong>Pravilo za Poglavlje 2:</strong> Chat = viša temperatura (0.7). JSON = nula (0.0).<br><br>
            Ako postavite <code>temperature=1.5</code> za JSON preporuku, model može vratiti drugačija polja ili dodati tekst —
            Pydantic validacija će pasti. Za kreativni chat to je poželjno; za strukturirani output — nikad.
          </div>

          <p><strong>Isti messages, različita temperatura</strong> (persona: "reci mi vic o programiranju"):</p>
          <ul>
            <li><code>0.0</code>: "Programer je ušao u bar. Bar je bio zatvoren zbog buga u sistemu."</li>
            <li><code>0.7</code>: "Zašto programeri ne vole prirodu? Previše bugova!"</li>
            <li><code>1.5</code>: "Programer, pijan od kafe, pita Git: 'Jesi li me ikad commitovao?' Git: 'Ne, ali sam te stashovao tri puta!'"</li>
          </ul>
          <p>Eksperiment u browseru: <a href="#blok1a-saljivi">Šaljivi Asistent</a> — temperature slider.</p>
        </section>
"""

JSON_BAZA_SECTION = """
        <section id="json-baza">
          <h2>JSON kao izvor podataka — katalog u promptu</h2>
          <p>
            Na Poglavlju 2 JSON ima <strong>dvije uloge</strong>: (1) <strong>ulaz</strong> — statički fajl s podacima koje model koristi;
            (2) <strong>izlaz</strong> — strukturirani odgovor koji model generiše (vidi <a href="#json-output">JSON output</a>).
            Ova sekcija pokriva ulogu <strong>ulaza</strong>.
          </p>

          <h3>Primjer: katalog filmova (filmovi.json)</h3>
          <p>40 filmova u <code>podaci/filmovi.json</code>. Svaki zapis ima id, naslov, žanr, ocjenu, trajanje:</p>
<pre><code class="language-json">[
  {
    "id": 1,
    "naslov_bs": "Iskupljenje u Shawshanku",
    "zanr": ["drama"],
    "ocjena": 9.3,
    "trajanje_min": 142,
    "opis": "Priča o bankaru nepravedno osuđenom na doživotnu kaznu..."
  },
  {
    "id": 4,
    "naslov_bs": "Vitez tame",
    "zanr": ["akcija", "drama"],
    "ocjena": 9.0,
    "trajanje_min": 152
  }
]</code></pre>

          <h3>Primjer: kviz pitanja (kviz.json)</h3>
          <p>Kviz Majstor učitava pitanja iz JSON-a. <strong>Tačan odgovor ostaje na serveru</strong> — frontend vidi samo pitanje:</p>
<pre><code class="language-json">[
  {
    "id": 1,
    "pitanje": "Na kojoj rijeci se nalazi grad Banja Luka?",
    "tacan_odgovor": "Vrbas",
    "kategorija": "geografija",
    "tezina": 1
  },
  {
    "id": 5,
    "pitanje": "Za šta je skraćenica API?",
    "tacan_odgovor": "Application Programming Interface",
    "kategorija": "tech",
    "tezina": 1
  }
]</code></pre>

          <div class="info-box warning">
            <div class="info-box-title">Sigurnost — anti-varanje</div>
            <p>
              U Kviz Majstoru <code>tacan_odgovor</code> se <strong>nikad ne šalje u browser</strong>.
              Frontend dobija samo <code>pitanje</code> i <code>id</code>; server šalje tačan odgovor modelu u promptu za ocjenjivanje.
              Ako biste stavili odgovore u frontend, student bi mogao varati preko DevTools-a.
            </p>
          </div>

          <h3>Kako podaci ulaze u prompt</h3>
          <p>Backend učitava JSON fajl pri startu, zatim ga dodaje u system poruku:</p>
<pre><code class="language-python">filmovi = json.loads(Path("podaci/filmovi.json").read_text())
system = DEFAULT_SYSTEM + "\\n\\nKatalog filmova:\\n" + json.dumps(filmovi[:15])  # skraćeno</code></pre>
          <p>
            Model "vidi" podatke kao tekst u promptu — nema SQL upita, nema vektorske pretrage.
            Za ~40 zapisa to radi odlično; za 10 000 dokumenata ne — tada dolazi pravi RAG (Poglavlje 5+).
          </p>

          <h3>Limiti JSON baze u promptu</h3>
          <div class="table-wrapper">
            <table>
              <thead><tr><th>Veličina kataloga</th><th>~Tokena</th><th>Praktično?</th></tr></thead>
              <tbody>
                <tr><td>40 filmova (Poglavlje 2)</td><td>~400–600</td><td>Da — RAG-lite</td></tr>
                <tr><td>500 internih FAQ</td><td>~5 000–8 000</td><td>Granično — razmislite o pretrazi</td></tr>
                <tr><td>10 000+ dokumenata</td><td>100 000+</td><td>Ne — potreban RAG s vektorskom bazom</td></tr>
              </tbody>
            </table>
          </div>

          <h3>Progresija kroz tri projekta</h3>
          <ul>
            <li><strong>Šaljivi Asistent</strong> — nema JSON podataka (samo system prompt + user poruka)</li>
            <li><strong>Kviz Majstor</strong> — JSON ulaz (pitanja) + JSON izlaz (ocjena od modela)</li>
            <li><strong>Film Chat</strong> — JSON katalog u system promptu + chat historija + JSON preporuka endpoint</li>
          </ul>
        </section>
"""

RAG_LITE_SECTION = """
        <section id="rag-lite">
          <h2>RAG-lite — podaci direktno u promptu</h2>
          <p>
            <strong>RAG-lite</strong> (ili <em>context stuffing</em>) znači: umjesto da model "traži" u bazi,
            vi <strong>ubacite cijeli katalog podataka u system prompt</strong>. Model odgovara samo na osnovu onoga što vidi u tom tekstu.
          </p>

          <div class="ascii-diagram">filmovi.json  ──▶  Backend učitava  ──▶  system prompt + katalog
                                                      │
                                                      ▼
                                            DeepSeek / Ollama
                                                      │
                                                      ▼
                              "Preporučujem Iskupljenje u Shawshanku..."  (samo iz kataloga)</div>

          <h3>RAG-lite vs pravi RAG (Poglavlje 5+)</h3>
          <div class="table-wrapper">
            <table>
              <thead><tr><th>Pristup</th><th>Kako radi</th><th>Kad koristiti</th></tr></thead>
              <tbody>
                <tr>
                  <td><strong>RAG-lite</strong></td>
                  <td>Cijeli dataset u promptu</td>
                  <td>Mali katalozi (&lt;100 zapisa), nastava, prototipi</td>
                </tr>
                <tr>
                  <td><strong>Pravi RAG</strong></td>
                  <td>Pretraga relevantnih chunkova u vektorskoj bazi, samo oni u prompt</td>
                  <td>Veliki dokumenti, baze znanja, institucionalni arhivi</td>
                </tr>
              </tbody>
            </table>
          </div>

          <h3>Trošak kataloga u svakom pozivu</h3>
          <p>
            Katalog od 40 filmova ≈ 500 tokena. Taj blok se šalje u <strong>svakom</strong> API pozivu —
            zajedno sa system promptom i historijom. Za 1000 poziva/dan: ~500 000 dodatnih input tokena samo za katalog.
          </p>

          <h3>Halucinacije i grounding</h3>
          <p>
            Bez kataloga u promptu model može preporučiti film koji ne postoji u vašoj bazi (<strong>halucinacija</strong>).
            <strong>Grounding</strong> = vezivanje odgovora za izvor istine. Pravila u system promptu:
          </p>
          <ul>
            <li><code>Koristi ISKLJUČIVO filmove iz dostavljenog JSON kataloga.</code></li>
            <li><code>Ako film nije u katalogu, reci da ne znaš.</code></li>
            <li>Niža temperatura (0.3–0.7) smanjuje izmišljanje</li>
          </ul>
          <p>
            Kombinacija kataloga u promptu + jasna ograničenja + Pydantic validacija (<code>film_id</code> mora postojati)
            čini sustav pouzdanim za male datasete.
          </p>
        </section>
"""

CHAT_VS_JSON_SECTION = """
        <section id="chat-vs-json-endpoint">
          <h2>Dva tipa odgovora — chat vs JSON endpoint</h2>
          <p>
            Film Chat ima <strong>dva različita endpointa</strong> jer različiti zadaci traže različit format odgovora.
            Ovo je čest obrazac u produkcijskim aplikacijama.
          </p>

          <div class="table-wrapper">
            <table>
              <thead>
                <tr><th>Aspekt</th><th>Chat (<code>/api/chat</code>)</th><th>JSON (<code>/api/preporuci</code>)</th></tr>
              </thead>
              <tbody>
                <tr><td>Output</td><td>Slobodan tekst za čovjeka</td><td>Strukturirani JSON za program</td></tr>
                <tr><td>Historija</td><td>Da — cijeli messages niz</td><td>Ne — jednokratni zahtjev</td></tr>
                <tr><td>Temperatura</td><td>~0.7</td><td>0.0</td></tr>
                <tr><td>response_format</td><td>Ne</td><td><code>{"type": "json_object"}</code></td></tr>
                <tr><td>Validacija</td><td>Nije potrebna</td><td>Pydantic model</td></tr>
                <tr><td>Primjer upotrebe</td><td>"Preporuči mi dramu" + follow-up</td><td>Automatska preporuka za UI panel</td></tr>
              </tbody>
            </table>
          </div>

          <h3>Primjer zahtjeva i odgovora</h3>
          <p><strong>Chat</strong> — korisnik vodi razgovor:</p>
<pre><code class="language-json">// Request POST /api/chat
{"poruke": [{"role": "user", "content": "Preporuči dramu"}], "temperature": 0.7}

// Response — tekst + ažurirana historija
{"odgovor": "Preporučujem Iskupljenje u Shawshanku...", "poruke": [...], "tokeni_input": 380}</code></pre>

          <p><strong>JSON preporuka</strong> — program traži strukturirane podatke:</p>
<pre><code class="language-json">// Request POST /api/preporuci
{"zanr": "drama", "raspolozenje": "opusteno"}

// Response — parsabilan objekat
{"film_id": 1, "naslov": "Iskupljenje u Shawshanku", "razlog": "...", "ocjena_poklapanja": 9}</code></pre>

          <div class="info-box tip">
            <div class="info-box-title">Kada koji endpoint na vašem fakultetu ili u firmi?</div>
            <p>
              <strong>Chat</strong> — kad korisnik postavlja pitanja i treba follow-up ("A nešto kraće?").<br>
              <strong>JSON</strong> — kad sustav automatski klasificira, ekstrahuje ili preporučuje bez dijaloga
              (npr. obrada zahtjeva studenata → JSON s kategorijom i odjelom).
            </p>
          </div>
        </section>
"""

SLIM_TROUBLESHOOTING = """
        <section id="troubleshooting">
          <h2>Troubleshooting — najčešći problemi</h2>
          <p>Detaljna rješenja za setup, CLI putanje i Docker: <a href="../projekti/dan2-film-chat/uputstvo.html">Film Chat uputstvo</a>.</p>

          <div class="step-card warning-border">
            <h4>Port already in use (8017, 8018, 8002)</h4>
            <p>Stari uvicorn proces drži port. Zatvorite terminal ili promijenite port u komandi pokretanja.</p>
          </div>

          <div class="step-card warning-border">
            <h4>API key / 401 Unauthorized</h4>
            <p>Provjerite <code>.env</code> — <code>DEEPSEEK_API_KEY</code> mora biti postavljen. Alternativa: pokrenuta Ollama za lokalni fallback.</p>
          </div>

          <div class="step-card warning-border">
            <h4>FileNotFoundError: filmovi.json</h4>
            <p>Fajl mora postojati u <code>podaci/filmovi.json</code> na rootu repozitorija. Klonirajte cijeli repo, ne samo podfolder projekta.</p>
          </div>

          <div class="step-card warning-border">
            <h4>JSON parse error / ValidationError</h4>
            <p>Model vratio nevalidan JSON ili pogrešna polja. Koristite <code>temperature=0</code> i <code>response_format</code>. Za Ollama očekujte nestabilniji JSON.</p>
          </div>

          <div class="step-card warning-border">
            <h4>Chat "ne pamti" kontekst</h4>
            <p>Provjerite da frontend šalje <strong>cijelu historiju</strong> u svakom POST zahtjevu. Model nema memoriju — aplikacija mora slati zapisnik. Eksperiment: <a href="#chat-llm">Chat s historijom vs bez</a>.</p>
          </div>
        </section>
"""


def patch_hero(html: str) -> str:
    html = html.replace(
        '<p class="subtitle">Prvo teorija (chat, uloge, historija) — zatim tri projekta s rastućom složenosti</p>',
        '<p class="subtitle">Teorijski vodič — chat, uloge, historija, JSON, modeli. Korak-po-korak kod: <code>projekti/*/uputstvo.html</code></p>',
    )
    old_box = """        <div class="info-box tip">
          <div class="info-box-title">Kako koristiti dokumentaciju Poglavlja 2</div>
          <p>
            <strong>1. Teorija</strong> — pročitajte od <a href="#teorija-uvod">Teorija — uvod</a> do <a href="#usporedba-modela">Usporedba modela</a> (chat, uloge, historija, system prompt).<br>
            <strong>2. Projekti</strong> — koncept kartice u ovom dokumentu + korak-po-korak u <code>projekti/*/uputstvo.html</code>.
          </p>
        </div>"""
    new_box = """        <div class="info-box tip">
          <div class="info-box-title">Kako koristiti dokumentaciju Poglavlja 2</div>
          <div class="table-wrapper">
            <table>
              <thead><tr><th>Dokument</th><th>Sadržaj</th></tr></thead>
              <tbody>
                <tr><td><code>docs/dan2.html</code> (ovaj fajl)</td><td><strong>Zašto i šta</strong> — teorija, dijagrami, kratki primjeri za predavača i studente</td></tr>
                <tr><td><code>projekti/*/uputstvo.html</code></td><td><strong>Kako</strong> — VS Code, kod linija po linija, testiranje</td></tr>
              </tbody>
            </table>
          </div>
          <p style="margin-top:1em;">
            <strong>Redoslijed:</strong> <a href="#teorija-uvod">Teorija</a> (od uvoda do <a href="#usporedba-modela">modela</a>) →
            <a href="#zasto-tri-projekta">Projekti</a> (koncept kartice) → uputstva za kodiranje.
          </p>
        </div>"""
    return html.replace(old_box, new_box)


def patch_mapa_dana(section: str) -> str:
    # Remove duplicate film-chat architecture block
    section = re.sub(
        r'\s*<div class="ascii-diagram">\s*ARHITEKTURA dan2-film-chat.*?</div>\s*'
        r'<div class="table-wrapper">.*?</div>\s*',
        '\n          <p>Arhitektura glavnog projekta (tri sloja, web + CLI): <a href="#arhitektura-chat">Arhitektura chat aplikacije</a>.</p>\n\n          ',
        section,
        count=1,
        flags=re.DOTALL,
    )
    old_reading = """            <li><strong>Teorija</strong> — <a href="#teorija-uvod">uvod</a>, zatim <a href="#chat-llm">chat &amp; historija</a> → <a href="#system-prompt">system prompt</a> → <a href="#prompting">prompting</a> → <a href="#json-output">JSON</a> → <a href="#usporedba-modela">modeli</a></li>"""
    new_reading = """            <li><strong>Teorija</strong> — <a href="#teorija-uvod">uvod</a> → <a href="#most-dan1-dan2">most Poglavlje 1</a> → <a href="#arhitektura-chat">arhitektura</a> → <a href="#chat-llm">chat</a> → <a href="#temperatura-chat">temperatura</a> → <a href="#system-prompt">system prompt</a> → <a href="#prompting">prompting</a> → <a href="#json-baza">JSON baza</a> → <a href="#json-output">JSON output</a> → <a href="#rag-lite">RAG-lite</a> → <a href="#chat-vs-json-endpoint">chat vs JSON</a> → <a href="#usporedba-modela">modeli</a></li>"""
    return section.replace(old_reading, new_reading)


def patch_teorija_uvod(section: str) -> str:
    old_ol = """            <ol>
              <li><a href="#chat-llm">Chat API i historija</a> — messages, stateless API, trošak historije</li>
              <li><a href="#system-prompt">System prompt</a> — uloga, persone, granice ponašanja</li>
              <li><a href="#prompting">Prompting</a> — zero-shot, few-shot, chain-of-thought</li>
              <li><a href="#json-output">JSON output</a> — strukturirani odgovori (za Kviz i Film Chat)</li>
              <li><a href="#usporedba-modela">Usporedba modela</a> — DeepSeek, GPT-4o, Ollama</li>
              <li>Zatim: <a href="#zasto-tri-projekta">projekti</a> i hands-on uputstva</li>
            </ol>"""
    new_ol = """            <ol>
              <li><a href="#most-dan1-dan2">Most s Poglavlja 1</a> — od prompta do messages niza</li>
              <li><a href="#arhitektura-chat">Arhitektura</a> — klijent, backend, LLM (tri sloja)</li>
              <li><a href="#chat-llm">Chat API i historija</a> — messages, stateless API, trošak historije</li>
              <li><a href="#temperatura-chat">Temperatura</a> — chat vs JSON, kreativnost vs determinizam</li>
              <li><a href="#system-prompt">System prompt</a> — uloga, persone, granice ponašanja</li>
              <li><a href="#prompting">Prompting</a> — zero-shot, few-shot, chain-of-thought</li>
              <li><a href="#json-baza">JSON baza</a> — katalog kao izvor podataka u promptu</li>
              <li><a href="#json-output">JSON output</a> — strukturirani odgovori modela</li>
              <li><a href="#rag-lite">RAG-lite</a> — grounding, halucinacije, limiti</li>
              <li><a href="#chat-vs-json-endpoint">Chat vs JSON endpoint</a> — kada koji tip odgovora</li>
              <li><a href="#usporedba-modela">Usporedba modela</a> — DeepSeek, GPT-4o, Ollama</li>
              <li>Zatim: <a href="#zasto-tri-projekta">projekti</a> i hands-on uputstva</li>
            </ol>"""
    section = section.replace(old_ol, new_ol)
    old_diagram = """  1. Chat API + uloge poruka    →      Šaljivi Asistent (2 poruke, persona)
  2. System prompt + temperatura →     Šaljivi Asistent (eksperimenti)
  3. JSON output + Pydantic     →      Kviz Majstor
  4. Historija + tokeni         →      Film Chat (sve zajedno + CLI)"""
    new_diagram = """  1. Chat API + uloge poruka    →      Šaljivi Asistent (2 poruke, persona)
  2. System prompt + temperatura →     Šaljivi Asistent (eksperimenti)
  3. JSON baza + JSON output    →      Kviz Majstor
  4. Historija + RAG-lite       →      Film Chat (sve zajedno + CLI)"""
    return section.replace(old_diagram, new_diagram)


def patch_chat_llm(section: str) -> str:
    # Add presenter note after h2
    section = section.replace(
        '<section id="chat-llm">\n          <h2>Chat API i historija razgovora</h2>\n          <p>',
        '<section id="chat-llm">\n          <h2>Chat API i historija razgovora</h2>\n          <p class="text-dim" style="color:var(--text-dim);font-size:0.95em;"><em>Za predavača:</em> Ovo je srž Poglavlja 2. Pročitajte analogiju zapisnika sastanka naglas — studenti često misle da model "pamti".</p>\n          <p>',
    )
    # Slim kako-to-vidite
    old = """          <h3>Kako to vidite u projektu</h3>
          <p>Implementacija u <a href="../projekti/dan2-film-chat/uputstvo.html">Film Chat uputstvu</a> — endpoint <code>POST /api/chat</code> prima cijeli <code>poruke</code> niz. Ukratko:</p>
          <p>
            Frontend (<code>static/app.js</code>) drži niz <code>historija</code> u memoriji browsera.
            Na svaki klik "Pošalji", šalje <strong>cijeli niz</strong> na <code>POST /api/chat</code>.
            Backend dodaje system prompt + katalog filmova, poziva DeepSeek, vraća ažuriranu historiju.
          </p>
<pre><code class="language-python"># main.py — pojednostavljeno
poruke_api = [{"role": "system", "content": system}]
for p in zahtjev.poruke:
    if p.role != "system":
        poruke_api.append({"role": p.role, "content": p.content})

odgovor = await klijent.chat.completions.create(
    model=model,
    messages=poruke_api,
    temperature=zahtjev.temperature,
    max_tokens=400,
)</code></pre>

          <div class="info-box tip">
            <div class="info-box-title">Zapažanje — cijena zapisnika</div>
            <p>
              U Bloku 3, korak 6, poslat ćete tri poruke u nizu. Pratite broj tokena u <code>#chat-meta</code> —
              primijetit ćete da <code>tokeni_input</code> raste sa svakom novom porukom. To je "cijena zapisnika".
            </p>
          </div>"""
    new = """          <h3>Kako to vidite u projektu</h3>
          <p>
            Klijent drži <code>historija[]</code> i šalje cijeli niz na <code>POST /api/chat</code>;
            backend dodaje system prompt + katalog, poziva LLM, vraća ažuriranu historiju.
            Implementacija: <a href="../projekti/dan2-film-chat/uputstvo.html">Film Chat uputstvo</a>.
          </p>

          <div class="info-box tip">
            <div class="info-box-title">Zapažanje — cijena zapisnika</div>
            <p>
              Pošaljite tri poruke u nizu u Film Chatu. Pratite <code>tokeni_input</code> u UI —
              raste sa svakom novom porukom. To je "cijena zapisnika".
            </p>
          </div>"""
    section = section.replace(old, new)

    # Shorten truncation
    section = section.replace(
        """<pre><code class="language-python">MAX_PORUKA = 10

def skrati_historiju(historija):
    if len(historija) > MAX_PORUKA:
        return historija[-MAX_PORUKA:]
    return historija</code></pre>""",
        '<pre><code class="language-python">historija = historija[-10:]  # zadrži zadnjih 10 poruka</code></pre>',
    )
    section = section.replace(
        """<pre><code class="language-python">async def sazetaj_historiju(klijent, model, historija):
    tekst = "\\n".join(f"{p['role']}: {p['content']}" for p in historija)
    odg = await klijent.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Sažmi ovaj razgovor u 2-3 rečenice. Zadrži ključne informacije."},
            {"role": "user", "content": tekst},
        ],
        temperature=0.0,
        max_tokens=150,
    )
    return odg.choices[0].message.content</code></pre>""",
        '<p><em>Koncept:</em> Pošaljite historiju modelu s uputom "sažmi u 2 rečenice" — sažetak zamijeni stare poruke. Detalji u notebooku i <a href="#vjezbe">vježbi 2.5</a>.</p>',
    )
    return section


def patch_system_prompt(section: str) -> str:
    # Replace cost python with table
    old = """          <h3>Trošak system prompta — koliko vas "košta" svaki poziv</h3>
          <p>System prompt se šalje u SVAKOM API pozivu. Izračun za dan2-film-chat:</p>
<pre><code class="language-python"># DEFAULT_SYSTEM: ~50 tokena
# Katalog filmova (15 filmova, skraćeno): ~250 tokena
# Ukupno system prompt: ~300 tokena po pozivu

# Za 1000 poziva/dan:
trošak_system = 1000 * 300 / 1_000_000 * 0.14  # $0.042/dan samo za system prompt!
print(f"System prompt košta: ${trošak_system:.3f}/dan za 1000 poziva")</code></pre>
          <p>
            <strong>Zaključak:</strong> Kraći system prompt = manje para. Ali ne štedite na račun kvalitete —
            loš system prompt → loši odgovori → korisnici šalju VIŠE poruka → skuplje.
          </p>

          <h3>System prompt u dan2-film-chat</h3>
          <p>
            Default system prompt je u <code>main.py</code> (<code>DEFAULT_SYSTEM</code>).
            Korisnik može poslati vlastiti preko polja <code>system_prompt</code> u API zahtjevu.
            Backend uvijek dodaje katalog filmova na kraj system poruke — to je <strong>RAG-lite</strong> pristup
            (podatke stavljamo u prompt, ne u bazu vektora).
          </p>
<pre><code class="language-python">system = zahtjev.system_prompt or DEFAULT_SYSTEM
system += "\\n\\nKatalog filmova (JSON):\\n" + filmovi_u_kontekst(filmovi)</code></pre>"""
    new = """          <h3>Trošak system prompta — koliko vas "košta" svaki poziv</h3>
          <p>System prompt se šalje u SVAKOM API pozivu:</p>
          <div class="table-wrapper">
            <table>
              <thead><tr><th>Komponenta</th><th>~Tokena</th><th>1000 poziva/dan (DeepSeek input)</th></tr></thead>
              <tbody>
                <tr><td>DEFAULT_SYSTEM tekst</td><td>~50</td><td rowspan="2">1000 × 300 / 1M × $0.14 ≈ <strong>$0.04/dan</strong></td></tr>
                <tr><td>Katalog filmova (skraćeno)</td><td>~250</td></tr>
              </tbody>
            </table>
          </div>
          <p>
            <strong>Zaključak:</strong> Kraći system prompt = manje para. Ali loš prompt → loši odgovori → više poruka → skuplje.
            Katalog i RAG-lite: <a href="#rag-lite">sekcija RAG-lite</a>.
          </p>"""
    section = section.replace(old, new)

    # Add BiH examples to anatomy table - expand one row
    section = section.replace(
        '<td>"Ti si asistent za preporuku filmova"</td>',
        '<td>"Ti si asistent za preporuku filmova" / "Ti si savjetnik studentske službe"</td>',
    )
    return section


def patch_prompting(section: str) -> str:
    decision_tree = """
          <h3>Decision tree — koju tehniku odabrati?</h3>
          <div class="ascii-diagram">Zadatak jednostavan + jasan system prompt?
  ├─ DA  → Zero-shot
  └─ NE  → Treba konzistentan format ili klasifikacija?
            ├─ DA  → Few-shot (2-3 primjera u promptu)
            └─ NE  → Složena logika / više filtera / matematika?
                      ├─ DA  → Chain-of-thought
                      └─ NE  → Zero-shot s boljim system promptom</div>

          <h3>Primjer s fakulteta — isti zadatak, tri tehnike</h3>
          <p><strong>Zadatak:</strong> Klasificirati zahtjev studenta "Projektor u sali 12 ne radi već dvije sedmice".</p>
          <ul>
            <li><strong>Zero-shot:</strong> System: "Klasificiraj u: oprema, nastava, administracija, ostalo." → "oprema"</li>
            <li><strong>Few-shot:</strong> + 2 primjera prijava i kategorija → konzistentniji format</li>
            <li><strong>CoT:</strong> "1. Identificiraj problem 2. Odredi odgovorni odjel 3. Predloži rok" → detaljnija analiza</li>
          </ul>
"""
    section = section.replace(
        '<h3>Kada koristiti koju tehniku</h3>',
        decision_tree + '\n          <h3>Kada koristiti koju tehniku</h3>',
    )
    return section


def patch_json_output(section: str) -> str:
    section = section.replace(
        '<h2>Strukturirani JSON output</h2>\n\n          <h3>Zašto JSON umjesto slobodnog teksta</h3>',
        '<h2>Strukturirani JSON output</h2>\n          <p>JSON kao <strong>izvor podataka</strong> (katalog u promptu) pokriva <a href="#json-baza">JSON baza</a>. Ovdje: JSON kao <strong>izlaz</strong> modela.</p>\n\n          <h3>Zašto JSON umjesto slobodnog teksta</h3>',
    )
    old_err = """          <h3>Error handling — kad JSON parsiranje ne uspije</h3>
          <p>Čak i s <code>response_format</code>, model može vratiti JSON s pogrešnim ključevima ili tipovima. Robusni pristup:</p>
<pre><code class="language-python">import json

def parsiraj_llm_json(raw_tekst: str) -&gt; dict | None:
    \"\"\"Parsira JSON iz LLM odgovora, čisti markdown fences ako postoje.\"\"\"
    tekst = raw_tekst.strip()

    # Ukloni ```json ... ``` ako model to doda (čest problem s Ollama)
    if tekst.startswith("```"):
        linije = tekst.split("\\n")
        linije = linije[1:]  # ukloni ```json
        if linije and linije[-1].strip() == "```":
            linije = linije[:-1]
        tekst = "\\n".join(linije)

    try:
        return json.loads(tekst)
    except json.JSONDecodeError:
        return None

# Korištenje s retry-jem:
MAX_POKUSAJA = 3
for pokusaj in range(MAX_POKUSAJA):
    odgovor = await klijent.chat.completions.create(...)
    podaci = parsiraj_llm_json(odgovor.choices[0].message.content)
    if podaci:
        break
else:
    raise HTTPException(status_code=502, detail="Model nije vratio validan JSON nakon 3 pokušaja")</code></pre>"""
    new_err = """          <h3>Error handling — kad JSON parsiranje ne uspije</h3>
          <p>Čak i s <code>response_format</code>, model može vratiti pogrešne ključeve (Ollama često dodaje <code>```json</code> fence). Slojevi zaštite:</p>
          <ol>
            <li><code>response_format</code> — API forsira JSON</li>
            <li>Čišćenje markdown fenceova prije <code>json.loads</code></li>
            <li>Pydantic validacija — odbija pogrešne tipove</li>
            <li>Retry 2–3 puta s istim promptom</li>
          </ol>
<pre><code class="language-python">tekst = raw_odgovor.strip().removeprefix("```json").removesuffix("```")
podaci = json.loads(tekst)
return PreporukaResponse(**podaci)  # ValidationError ako polja ne odgovaraju</code></pre>
          <p>Implementacija u kodu: <a href="../projekti/dan2-kviz-majstor/uputstvo.html">Kviz Majstor uputstvo</a>.</p>"""
    section = section.replace(old_err, new_err)

    old_pydantic = """          <h3>Pydantic — napredno: Optional polja i nested modeli</h3>
<pre><code class="language-python">from pydantic import BaseModel, Field
from typing import Optional, List

class AkcioniZadatak(BaseModel):
    odgovorna_osoba: str
    zadatak: str
    rok: Optional[str] = None  # LLM ne mora uvijek dati rok

class SazetakSastanka(BaseModel):
    datum: str
    tema: str
    ucesnici: List[str]
    odluke: List[str]
    akcioni_zadaci: List[AkcioniZadatak] = Field(default_factory=list)
    kljucne_rijeci: Optional[List[str]] = None

# Validacija:
podaci = json.loads(llm_odgovor)
sazetak = SazetakSastanka(**podaci)  # baca ValidationError ako format ne odgovara</code></pre>"""
    new_pydantic = """          <h3>Pydantic — nested modeli</h3>
<pre><code class="language-python">class SazetakSastanka(BaseModel):
    datum: str
    ucesnici: list[str]
    akcioni_zadaci: list[dict]  # ili nested AkcioniZadatak model

SazetakSastanka(**json.loads(llm_odgovor))  # ValidationError ako tip ne odgovara</code></pre>"""
    section = section.replace(old_pydantic, new_pydantic)

    section = section.replace(
        '<strong>Kontrolna tačka (teorija):</strong> Možete: (1) objasniti zašto <code>temperature=0</code> za JSON a <code>0.7</code> za chat,\n            (2) napisati Pydantic model s 4+ polja, (3) implementirati fallback parsing kad JSON ne uspije.',
        '<strong>Kontrolna tačka (teorija):</strong> Možete: (1) objasniti zašto <code>temperature=0</code> za JSON a <code>0.7</code> za chat,\n            (2) napisati Pydantic model s 4+ polja, (3) objasniti slojeve zaštite kad JSON parsiranje ne uspije.',
    )
    return section


def patch_usporedba(section: str) -> str:
    note = """          <div class="info-box tip">
            <div class="info-box-title">Za predavača — default na nastavi</div>
            <p>
              <strong>DeepSeek</strong> je default za sve hands-on vježbe (cijena/kvalitet).
              <strong>Ollama</strong> za offline demo i privatnost. <strong>GPT-4o</strong> kad treba vrhunski kvalitet.
              Za grounding kataloga u promptu: <a href="#rag-lite">RAG-lite</a>.
            </p>
          </div>

"""
    return section.replace(
        '<p>\n            Poglavlje 2 koristi isti fallback mehanizam',
        note + '          <p>\n            Poglavlje 2 koristi isti fallback mehanizam',
    )


def patch_blok3(section: str) -> str:
    section = section.replace(
        """            <p>Brzi start ako projekat već postoji: <code>cd projekti/dan2-film-chat</code> → aktiviraj venv → <code>uvicorn main:app --reload --port 8002</code></p>""",
        '',
    )
    section = section.replace(
        """          <div class="ascii-diagram">ARHITEKTURA dan2-film-chat (port 8002)

Web (app.js) + CLI ──▶ FastAPI main.py ──▶ DeepSeek / Ollama
  historija[]              /api/chat              +
  POST /api/preporuci      filmovi.json (40)</div>""",
        '<p>Pregled arhitekture: <a href="#arhitektura-chat">Arhitektura chat aplikacije</a>.</p>',
    )
    return section


def patch_vjezbe(section: str) -> str:
    section = section.replace(
        '<li>Opcionalno: implementirajte isto u <code>main.py</code> (bonus)</li>',
        '<li>Opcionalno: implementirajte u notebooku ili prema <a href="../projekti/dan2-film-chat/uputstvo.html">uputstvu</a> — zatim objasnite zašto Pydantic štiti od loših odgovora</li>',
    )
    section = section.replace(
        '<span class="exercise-title">Vježba 2.7 — Custom JSON shema: sažetak sastanka</span>',
        '<span class="exercise-title">Vježba 2.7 — Custom JSON shema (bonus u uputstvu)</span>',
    )
    old_27 = """            <ol>
              <li>Otvorite <code>cli/json_extractor.py</code> u editoru</li>
              <li>Dodajte 4. zadatak: "Sažetak sastanka" sa shemom:</li>
            </ol>
<pre><code class="language-python">SCHEMA_SASTANAK = {
    "datum": "string — datum sastanka",
    "tema": "string — glavna tema",
    "ucesnici": "list[string] — imena učesnika",
    "odluke": "list[string] — donesene odluke",
    "sljedeci_koraci": "list[string] — akcioni zadaci"
}</code></pre>
            <ol start="3">
              <li>Dodajte ovu shemu u <code>ZADACI</code> dict s ključem <code>"4"</code></li>
              <li>Testirajte s primjer unosom: <em>"Na sastanku 5.6.2026. su Ahmetović i Bašić odlučili da migracija počne 15.7. Ahmetović priprema specifikaciju do 20.6."</em></li>
              <li>Provjerite da JSON sadrži sva očekivana polja</li>
            </ol>"""
    new_27 = """            <ol>
              <li>Pročitajte teoriju o JSON shemama u <a href="#json-output">JSON output</a></li>
              <li>Dizajnirajte shemu za sažetak sastanka (datum, tema, učesnici, odluke, akcioni zadaci)</li>
              <li>Testirajte prompt ručno u chat alatu ili notebooku — bez mijenjanja koda</li>
              <li>Bonus implementacija u CLI: <a href="../projekti/dan2-film-chat/uputstvo.html#cli">Film Chat uputstvo — CLI</a></li>
            </ol>"""
    section = section.replace(old_27, new_27)
    return section


def patch_blok5(section: str) -> str:
    section = section.replace(
        '<span class="exercise-title">Vježba F — JSON extractor customization</span>\n            <p>U <code>json_extractor.py</code>, isprobajte sva 3 zadatka.',
        '<span class="exercise-title">Vježba F — JSON extractor (teorija + uputstvo)</span>\n            <p>Prema <a href="#json-output">teoriji JSON outputa</a>, isprobajte 3 sheme u CLI — vodič:',
    )
    section = section.replace(
        ' za zadatak 3 (ekstrakcija), upišite rečenicu o vašem fakultetu ili firmi',
        ' vidi <a href="../projekti/dan2-film-chat/uputstvo.html#cli">uputstvo CLI</a>. Za ekstrakciju upišite rečenicu o vašem fakultetu ili firmi',
    )
    return section


def patch_pojmovnik(section: str) -> str:
    extra_rows = """
                <tr>
                  <td><strong>Completion API vs Chat API</strong></td>
                  <td>Completion šalje jedan prompt string; Chat API koristi <code>messages[]</code> s ulogama. Poglavlje 2 koristi isključivo Chat API.</td>
                </tr>
                <tr>
                  <td><strong>Context stuffing</strong></td>
                  <td>Ubacivanje cijelog dataset-a u prompt umjesto selektivne pretrage. Sinonym za RAG-lite na malim katalozima.</td>
                </tr>
                <tr>
                  <td><strong>Grounding</strong></td>
                  <td>Vezivanje odgovora modela za izvor istine (npr. JSON katalog). Sprječava halucinacije — model smije koristiti samo podatke iz prompta.</td>
                </tr>
"""
    return section.replace(
        '<tr>\n                  <td><strong>JSON baza (filmovi.json)</strong></td>',
        extra_rows + '                <tr>\n                  <td><strong>JSON baza (filmovi.json)</strong></td>',
    )


def patch_resursi(section: str) -> str:
    extra = """                <tr><td>Šaljivi Asistent uputstvo</td><td><a href="../projekti/dan2-saljivi-asistent/uputstvo.html">uputstvo.html</a></td><td>Korak-po-korak kod — chat API, persona</td></tr>
                <tr><td>Kviz Majstor uputstvo</td><td><a href="../projekti/dan2-kviz-majstor/uputstvo.html">uputstvo.html</a></td><td>JSON podaci, strukturirani output, Pydantic</td></tr>
                <tr><td>Film Chat uputstvo</td><td><a href="../projekti/dan2-film-chat/uputstvo.html">uputstvo.html</a></td><td>Historija, CLI, notebook, Docker</td></tr>
"""
    return section.replace(
        '<tbody>\n                <tr><td>DeepSeek API dokumentacija</td>',
        '<tbody>\n' + extra + '                <tr><td>DeepSeek API dokumentacija</td>',
    )


def main():
    html = DAN2.read_text(encoding="utf-8")
    html = patch_hero(html)

    # Insert new sections after teorija-uvod
    teorija_end = html.index('</section>', html.index('id="teorija-uvod"')) + len('</section>')
    insert = (
        NEW_SECTIONS_AFTER_TEORIJA_UVOD
        + TEMPERATURA_SECTION  # will insert after chat-llm instead
    )
    # Only insert most-dan1-dan2 and arhitektura after teorija-uvod
    html = html[:teorija_end] + NEW_SECTIONS_AFTER_TEORIJA_UVOD + html[teorija_end:]

    # Patch sections in place
    for sid, patcher in [
        ("mapa-dana", patch_mapa_dana),
        ("teorija-uvod", patch_teorija_uvod),
        ("chat-llm", patch_chat_llm),
        ("system-prompt", patch_system_prompt),
        ("prompting", patch_prompting),
        ("json-output", patch_json_output),
        ("usporedba-modela", patch_usporedba),
        ("blok3", patch_blok3),
        ("blok5", patch_blok5),
        ("vjezbe", patch_vjezbe),
        ("pojmovnik", patch_pojmovnik),
        ("resursi", patch_resursi),
    ]:
        sec = extract_section(html, sid)
        html = html.replace(sec, patcher(sec))

    # Insert temperatura after chat-llm
    chat_end = html.index('</section>', html.index('id="chat-llm"')) + len('</section>')
    html = html[:chat_end] + TEMPERATURA_SECTION + html[chat_end:]

    # Insert json-baza, rag-lite, chat-vs-json before json-output (after prompting)
    prompt_end = html.index('</section>', html.index('id="prompting"')) + len('</section>')
    html = html[:prompt_end] + JSON_BAZA_SECTION + html[prompt_end:]

    json_out_start = html.index('<section id="json-output">')
    html = html[:json_out_start] + RAG_LITE_SECTION + CHAT_VS_JSON_SECTION + html[json_out_start:]

    # Replace troubleshooting
    old_ts = extract_section(html, "troubleshooting")
    html = html.replace(old_ts, SLIM_TROUBLESHOOTING)

    DAN2.write_text(html, encoding="utf-8")
    pre = html.count("<pre>")
    print(f"Written {DAN2}: {len(html.splitlines())} lines, {pre} pre blocks")


if __name__ == "__main__":
    main()
