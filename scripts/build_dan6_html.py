# -*- coding: utf-8 -*-
"""Generise docs/dan6.html — RAG uvod (embeddings, pretraga, ChromaDB)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "docs"
REPO = ROOT.parent


def embed_code(rel_path: str, lang: str = "python") -> str:
    path = REPO / rel_path
    if not path.exists():
        return f'<p><em>Fajl {rel_path} nije pronađen.</em></p>'
    text = path.read_text(encoding="utf-8")
    escaped = text.replace("&", "&amp;").replace("<", "&lt;")
    return f'<pre><code class="language-{lang}">{escaped}</code></pre>'


def shell(body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="bs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Poglavlje 6 — RAG (Retrieval Augmented Generation) | AI u praksi</title>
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
<body data-page="dan6" data-prev="dan5.html" data-next="dan7.html">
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
          <a href="dan5.html" class="prev">
            <span class="nav-label">&larr; Prethodno poglavlje</span>
            <span class="nav-title">Poglavlje 5 — Retrospektiva</span>
          </a>
          <a href="dan7.html" class="next">
            <span class="nav-label">Sljedeće poglavlje &rarr;</span>
            <span class="nav-title">Poglavlje 7 — RAG napredniji</span>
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


def _table(headers: list[str], rows: list[list[str]]) -> str:
    th = "".join(f"<th>{h}</th>" for h in headers)
    body_rows = []
    for row in rows:
        tds = "".join(f"<td>{c}</td>" for c in row)
        body_rows.append(f"<tr>{tds}</tr>")
    return (
        '<div class="table-wrapper"><table>\n'
        f"<thead><tr>{th}</tr></thead>\n"
        f"<tbody>\n{''.join(body_rows)}\n</tbody>\n"
        "</table></div>"
    )


def _schedule_rows() -> str:
    rows = [
        ("15 min", "Dobrodošlica, ciljevi Poglavlja 6, mapa RAG-a", "—"),
        ("45 min", "Šta je RAG i zašto nam treba", '<a href="#teorija-rag-uvod">RAG uvod</a>'),
        ("60 min", "Embeddings i cosine similarity", '<a href="#teorija-embeddings">Embeddings</a>, <a href="#teorija-cosine">Cosine</a>'),
        ("60 min", "Chunking, vektorske baze, usporedba alata", '<a href="#teorija-chunking">Chunking</a>, <a href="#teorija-vektorske-baze">Vektorske baze</a>'),
        ("10 min", "Demo gotovog projekta (port 8006)", '<a href="#blok1">Blok 1</a>'),
        ("90 min", "Gradnja dan6-rag — keyword RAG", '<a href="#blok2">Blok 2</a>, <a href="#blok3">Blok 3</a>'),
        ("35 min", "Vježbe u učionici, Chroma demo, zaključak", '<a href="#blok4">Blok 4</a>, <a href="#blok5">Blok 5</a>'),
    ]
    trs = []
    for d, a, s in rows:
        trs.append(f"<tr><td>{d}</td><td>{a}</td><td>{s}</td></tr>")
    return "\n".join(trs)


def _pojmovnik_rows() -> str:
    terms = [
        ("RAG", "Retrieval Augmented Generation — prvo pretraga dokumenata, zatim LLM odgovor s kontekstom"),
        ("Retrieval", "Faza dohvaćanja relevantnih odlomaka iz baze znanja prije generisanja odgovora"),
        ("Augmentation", "Proširenje LLM prompta pronađenim kontekstom (odlomci, tabele, citati)"),
        ("Generation", "Faza u kojoj LLM generiše konačan odgovor na osnovu pitanja + konteksta"),
        ("Embedding", "Numerički vektor koji predstavlja semantičko značenje teksta"),
        ("Vektor", "Niz brojeva (npr. 384 ili 1536 dimenzija) — koordinate u prostoru značenja"),
        ("Cosine similarity", "Mjera sličnosti između dva vektora (0 = različito, 1 = identično značenje)"),
        ("Chunk", "Manji dio dokumenta (paragraf, odlomak) koji se indeksira i pretražuje zasebno"),
        ("Chunking", "Strategija dijeljenja velikog dokumenta na manje dijelove za pretragu"),
        ("Vektorska baza", "Baza optimizovana za čuvanje embeddinga i brzu pretragu po sličnosti"),
        ("HNSW", "Hierarchical Navigable Small World — algoritam za brzu približnu pretragu vektora"),
        ("ChromaDB", "Open-source vektorska baza; na kursu u Dockeru na portu 8000"),
        ("pgvector", "PostgreSQL ekstenzija za vektorsku pretragu unutar SQL baze"),
        ("Keyword pretraga", "Traženje po poklapanju riječi (kao u dan6-rag projektu) — bez embeddinga"),
        ("Semantic search", "Pretraga po smislu — koristi embeddinge, ne samo identične riječi"),
        ("Halucinacija", "Kada LLM izmisli činjenicu koja nije u izvoru — RAG smanjuje, ali ne uklanja"),
        ("Top-k", "Broj najrelevantnijih odlomaka koji se šalju u prompt (u projektu: k=2)"),
        ("Grounding", "Vezivanje odgovora za konkretan izvor — kontekst u promptu"),
        ("Index", "Pripremljena struktura podataka za brzu pretragu (offline faza RAG-a)"),
        ("Query", "Korisničko pitanje koje se pretvara u vektor ili ključne riječi za pretragu"),
    ]
    return "\n".join(f"<tr><td><strong>{t}</strong></td><td>{d}</td></tr>" for t, d in terms)


def _troubleshooting_rows() -> str:
    rows = [
        ("Port 8006 zauzet", "Drugi uvicorn ili proces", "<code>netstat -ano | findstr :8006</code> — zaustavite proces ili promijenite port"),
        ("Dokument nije pronađen", "Nedostaje <code>podaci/bih_turizam.txt</code>", "Provjerite putanju u <code>dokument.py</code> — fajl mora postojati u repou"),
        ("LLM greška 503", "Nema API ključa ili pogrešan provider", "U <code>.env</code> postavite <code>DEEPSEEK_API_KEY</code> ili <code>LLM_PROVIDER=ollama</code>"),
        ("Ollama offline", "Docker kontejner ne radi", "<code>cd docker\\ollama && docker compose up -d</code>"),
        ("Prazan odgovor / nema odlomaka", "Keyword ne poklapa dokument", "Probajte riječi iz teksta: Sutjeska, Mostar, Međugorje, ćevapi"),
        ("Model izmišlja činjenice", "Slab kontekst ili visoka temperatura", "Smanjite temperaturu na 0.1–0.3; provjerite da retrieval vraća dobre odlomke"),
        ("Chroma port 8000 ne odgovara", "Kontejner nije pokrenut", "<code>cd docker\\chroma && docker compose up -d</code>"),
        ("ModuleNotFoundError: chromadb", "Paket nije u requirements projekta", "Chroma je samo za notebook demo: <code>pip install chromadb</code> u venv-u"),
        ("CORS / fetch greška u browseru", "Server nije pokrenut", "<code>uvicorn main:app --reload --port 8006</code>"),
        ("Pogrešan encoding u dokumentu", "Fajl nije UTF-8", "Sačuvajte <code>bih_turizam.txt</code> kao UTF-8 bez BOM"),
    ]
    return "\n".join(
        f"<tr><td>{p}</td><td>{u}</td><td>{r}</td></tr>" for p, u, r in rows
    )


def _dan_comparison_table() -> str:
    return _table(
        ["Aspekt", "Poglavlje 2 (chat)", "Poglavlje 5 (retrospektiva)", "Poglavlje 6 (RAG)"],
        [
            ("Izvor znanja", "Samo system prompt", "Samo system prompt", "Dokument + system prompt"),
            ("Memorija", "Historija poruka (opciono)", "Stateless — bez historije", "Retrieval prije svakog odgovora"),
            ("Podaci", "Fiksni u promptu", "Fiksni u promptu", "Dinamički iz bih_turizam.txt"),
            ("Pretraga", "Nema", "Nema", "Keyword (danas); embeddings (Poglavlje 7)"),
            ("Halucinacije", "Visok rizik za činjenice", "Isti rizik", "Smanjen rizik uz dobar kontekst"),
            ("Port", "8002", "8005", "8006"),
            ("Projekt", "dan2-film-chat", "dan5-retrospektiva", "dan6-rag"),
        ],
    )


def _vector_db_comparison() -> str:
    return _table(
        ["Alat", "Tip", "Prednosti", "Nedostaci", "Kada koristiti"],
        [
            ("ChromaDB", "Vektorska baza", "Jednostavna, Docker, Python SDK", "Manje enterprise opcija", "Prototipi, nastava, mali projekti"),
            ("Qdrant", "Vektorska baza", "Brza, filteri, cloud opcija", "Još jedan servis za održavanje", "Produkcija s filtrima po metapodacima"),
            ("pgvector", "PostgreSQL ekstenzija", "SQL + vektori u jednoj bazi", "Zahtijeva PostgreSQL znanje", "Već imate Postgres, hibridni upiti"),
            ("Elasticsearch", "Pretraga + vektori", "Skalabilnost, full-text + dense", "Kompleksna infrastruktura", "Veliki korpusi, hibridna pretraga"),
            ("Keyword (Python)", "In-memory lista", "Nula infrastrukture, transparentno", "Ne razumije sinonime", "Učenje, mali dokumenti (dan6-rag)"),
        ],
    )


def _cosine_score_table() -> str:
    return _table(
        ["Cosine score", "Interpretacija", "Primjer"],
        [
            ("0.90 – 1.00", "Gotovo isto značenje", "'turizam BiH' i 'putovanje kroz Bosnu'"),
            ("0.75 – 0.89", "Vrlo srodno", "'Stari Most' i 'most u Mostaru'"),
            ("0.55 – 0.74", "Djelimično povezano", "'rafting' i 'avanturistički turizam'"),
            ("0.30 – 0.54", "Slaba veza", "'gastronomija' i 'skijanje'"),
            ("0.00 – 0.29", "Različite teme", "'Međugorje' i 'server port 8006'"),
        ],
    )


def _chroma_steps() -> str:
    steps = [
        (
            "1",
            "Navigacija do Docker foldera",
            """<pre><code class="language-bash">cd docker\\chroma
dir</code></pre>
            <p>Trebalo bi vidjeti <code>docker-compose.yml</code> — samo ChromaDB servis.</p>""",
            "<pre>docker-compose.yml</pre>",
        ),
        (
            "2",
            "Pokretanje kontejnera",
            """<pre><code class="language-bash">docker compose up -d</code></pre>""",
            "<pre>Container ai-trening-chromadb  Started</pre>",
        ),
        (
            "3",
            "Provjera statusa",
            """<pre><code class="language-bash">docker ps --filter name=ai-trening-chromadb</code></pre>""",
            "<pre>0.0.0.0:8000-&gt;8000/tcp</pre>",
        ),
        (
            "4",
            "Heartbeat test",
            """<pre><code class="language-bash">curl http://localhost:8000/api/v1/heartbeat</code></pre>""",
            '<pre>{"nanosecond heartbeat": ...}</pre>',
        ),
        (
            "5",
            "Razlika portova 8000 vs 8006",
            """<p><strong>8000</strong> — ChromaDB API (vektorska baza u Dockeru).<br>
            <strong>8006</strong> — FastAPI aplikacija <code>dan6-rag</code> (RAG chat).<br>
            Ne miješajte: dan6-rag danas ne koristi Chroma u kodu — Chroma je teorijski + notebook demo.</p>""",
            "",
        ),
        (
            "6",
            "Zaustavljanje (opciono)",
            """<pre><code class="language-bash">docker compose down</code></pre>
            <div class="info-box warning">
              <div class="info-box-title">Pažnja</div>
              <p><code>docker compose down -v</code> briše volumen s vektorima — koristite samo ako želite čist start.</p>
            </div>""",
            "<pre>Container ai-trening-chromadb  Removed</pre>",
        ),
        (
            "7",
            "Logovi ako ne radi",
            """<pre><code class="language-bash">docker compose logs chromadb --tail 50</code></pre>""",
            "<pre>Listening on 0.0.0.0:8000</pre>",
        ),
        (
            "8",
            "Notebook test (opciono)",
            """<p>Vidi sekciju <a href="#chroma-python-test">Chroma Python test</a> — zahtijeva <code>pip install chromadb</code>.</p>""",
            "",
        ),
    ]
    cards = []
    for num, title, content, expected in steps:
        exp_block = ""
        if expected:
            exp_block = f'<div class="expected-output">{expected}</div>'
        cards.append(f"""
          <div class="step-card">
            <div class="step-header"><span class="step-number">{num}</span><h3>{title}</h3></div>
            {content}
            {exp_block}
          </div>""")
    return "\n".join(cards)


def _chunking_examples() -> str:
    return """
          <p>Projekat <code>dan6-rag</code> koristi jednostavno chunking po paragrafima iz
          <code>podaci/bih_turizam.txt</code> — funkcija <code>podijeli_na_dijelove()</code> u <code>dokument.py</code>.</p>

          <div class="table-wrapper"><table>
            <thead><tr><th>Strategija</th><th>Opis</th><th>Primjer (bih_turizam)</th></tr></thead>
            <tbody>
              <tr><td>Po paragrafu</td><td>Split na <code>\\n\\n</code></td><td>Odlomak o Sutjesci, odlomak o Mostaru</td></tr>
              <tr><td>Fiksna veličina</td><td>Npr. 500 tokena s preklapanjem</td><td>Duga sekcija o gastronomiji → 2 chunka</td></tr>
              <tr><td>Po naslovu</td><td>Hijerarhija H1/H2</td><td>'Kulturno-historijsko naslijeđe' kao cjelina</td></tr>
              <tr><td>Rekurzivni</td><td>Prvo paragraf, pa rečenica</td><td>Koristi LangChain / llama-index</td></tr>
            </tbody>
          </table></div>

          <div class="concept-box-dark">
            <p><strong>Primjer pitanja i chunka:</strong> Korisnik pita 'Gdje je nacionalni park Sutjeska?'
            Keyword pretraga traži riječi <em>Sutjeska</em>, <em>park</em>, <em>nacionalni</em> —
            odlomak koji spominje 'Nacionalni park Sutjeska' dobija najviše bodova.</p>
          </div>

          <pre><code class="language-text">Odlomak iz bih_turizam.txt (skraćeno):

Nacionalni park Sutjeska je najstariji nacionalni park u Bosni i Hercegovini,
osnovan 1962. godine. U njemu se nalazi prašuma Perućica...</code></pre>
"""


def _rag_ascii_offline() -> str:
    return """
          <div class="ascii-diagram">
            RAG — OFFLINE FAZA (indeksiranje, jednom ili povremeno)

            ┌──────────────┐     ┌─────────────┐     ┌──────────────────┐
            │ Izvori       │     │ Chunking    │     │ Embedding model  │
            │ PDF, TXT,    │ ──► │ paragrafi,  │ ──► │ tekst → vektor   │
            │ web, SQL     │     │ token limit │     │ (384–1536 dim)   │
            └──────────────┘     └─────────────┘     └────────┬─────────┘
                                                              │
                                                              ▼
                                                    ┌──────────────────┐
                                                    │ Vektorska baza   │
                                                    │ Chroma / pgvector│
                                                    │ + metapodaci     │
                                                    └──────────────────┘

            Poglavlje 6 projekat: preskačemo embedding — čuvamo listu stringova u Pythonu.
            Poglavlje 7: dodajemo prave vektore i Chroma kolekciju.
          </div>
"""


def _rag_ascii_online() -> str:
    return """
          <div class="ascii-diagram">
            RAG — ONLINE FAZA (svako korisničko pitanje)

            Korisnik: "Šta je Hutovo Blato?"
                    │
                    ▼
            ┌───────────────┐     Poglavlje 6: keyword bodovi
            │   RETRIEVAL   │     Poglavlje 7: cosine na embeddingu
            │   top-k = 2   │
            └───────┬───────┘
                    │ pronađeni odlomci
                    ▼
            ┌───────────────┐
            │ AUGMENTATION  │  SYSTEM: "Odgovaraj SAMO iz konteksta"
            │ prompt +      │  USER: "KONTEKST: ... PITANJE: ..."
            │   kontekst    │
            └───────┬───────┘
                    ▼
            ┌───────────────┐
            │  GENERATION   │  DeepSeek / Ollama
            │  LLM odgovor  │
            └───────┬───────┘
                    ▼
            Odgovor + prikaz izvora (UI prikazuje pronadeni_dijelovi)
          </div>
"""


def _extended_faq() -> str:
    faqs = [
        ("Zašto keyword a ne embedding danas?", "Da vidite cijeli RAG tok bez dodatne infrastrukture. Keyword je transparentan — bodove možete pratiti u /api/pretraga."),
        ("Hoće li dan6-rag koristiti Chroma?", "Ne u produkcijskom kodu projekta. Chroma je na portu 8000 za demonstraciju i Poglavlje 7."),
        ("Koliko odlomaka šaljemo LLM-u?", "TOP_K = 2 u main.py — balans između konteksta i troška tokena."),
        ("Šta ako pitanje nema zajedničkih riječi?", "pronadeni je prazan; LLM dobija 'nema pronađenih odlomaka' i treba reći da nema informacije."),
        ("Razlika od function calling (Poglavlje 4)?", "Function calling zove live API (vrijeme). RAG čita statičke dokumente koje vi indeksirate."),
        ("Mogu li staviti svoj PDF?", "Danas: pretvorite u .txt. Poglavlje 7: pipeline za PDF chunking."),
        ("Zašto PostgreSQL na kursu?", "Na kursu za relacijske podatke koristimo SQLite (Poglavlje 7, finalni projekat); pgvector je alternativa za vektore u SQL svijetu — teorijski pregled."),
        ("Da li RAG eliminira halucinacije?", "Ne potpuno — smanjuje ih kad je kontekst dobar; model i dalje može pogrešno interpretirati."),
    ]
    rows = "".join(f"<tr><td>{q}</td><td>{a}</td></tr>" for q, a in faqs)
    return f"""
        <section id="faq-dan6">
          <h2>Česta pitanja (FAQ)</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Pitanje</th><th>Odgovor</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
        </section>
"""


def _chunk_catalog() -> str:
    """Katalog odlomaka iz bih_turizam.txt za vjezbu retrievala."""
    chunks = [
        (1, "Uvod — turisticki potencijal BiH", "turizam, Balkan, gastronomija, nasljede"),
        (2, "Nacionalni park Una — rafting", "Una, slapovi, 2008, rafting"),
        (3, "Nacionalni park Sutjeska — Perućica", "Sutjeska, 1962, Maglic, prasuma"),
        (4, "Hutovo Blato — ornitologija", "Hutovo, ptice, močvara, Capljina"),
        (5, "Blidinje — zimski turizam", "Blidinje, jezero, biciklizam"),
        (6, "Neretva — maraton ladja", "Neretva, Mostar, rafting, ribolov"),
        (7, "Stari Most — UNESCO", "Mostar, 1566, UNESCO, skokovi"),
        (8, "Bascarsija — Evropski Jerusalim", "Sarajevo, dzamija, sinagoga"),
        (9, "Visegrad — Andric", "Drina, UNESCO, Sokolovic"),
        (10, "Pocitelj — umjetnicka kolonija", "Neretva, srednjovjekovni grad"),
        (11, "Jajce — vodopad, AVNOJ", "Pliva, Vrbas, vodopad 22m"),
        (12, "Medugorje — hodocasnistvo", "Citluk, Marija, milion"),
        (13, "Vjerska raznolikost Sarajeva", "koegzistencija, katedrala"),
        (14, "Olimpijske planine 1984", "Jahorina, Bjelasnica, Igman, skijanje"),
        (15, "Avanturisticki turizam", "Tara, via ferrata, paraglajding"),
        (16, "Gastronomija — cevapi, burek", "cevapi, somun, kafa, dzezva"),
        (17, "Hercegovacka vina i sir", "zilavka, blatina, Livanjski sir"),
        (18, "Statistika posjeta", "Agencija, Turska, Njemacka, sezona"),
        (19, "Izazovi infrastrukture", "cestovna, promocija, entiteti"),
        (20, "Prilike eko i gastro turizma", "digitalna promocija, autenticnost"),
    ]
    rows = "".join(
        f"<tr><td>{i}</td><td>{t}</td><td><code>{k}</code></td></tr>"
        for i, t, k in chunks
    )
    return f"""
        <section id="katalog-odlomaka">
          <h2>Katalog odlomaka — bih_turizam.txt</h2>
          <p>Projekat <code>dokument.py</code> dijeli tekst na paragrafe. Ova tabela pomaze pri testiranju keyword pretrage —
          birajte pitanja koja dijele kljucne rijeci s ocekivanim odlomkom.</p>
          <div class="table-wrapper"><table>
            <thead><tr><th>#</th><th>Tema odlomka</th><th>Kljucne rijeci za test</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
          <div class="checkpoint-box"><strong>Vjezba:</strong> Za svaki red postavite jedno pitanje u
          <code>/api/pretraga</code> i provjerite da li je ocekivani odlomak u top-2.</div>
        </section>
"""


def _api_reference() -> str:
    return """
        <section id="api-reference">
          <h2>API referenca — dan6-rag</h2>

          <div class="step-card">
            <div class="step-header"><span class="step-number">A1</span><h3>GET /api/info</h3></div>
            <pre><code class="language-bash">curl http://localhost:8006/api/info</code></pre>
            <div class="expected-output"><pre>{
  "dokument": "bih_turizam.txt",
  "broj_dijelova": 15,
  "top_k": 2
}</pre></div>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">A2</span><h3>GET /api/pretraga</h3></div>
            <pre><code class="language-bash">curl "http://localhost:8006/api/pretraga?q=Medugorje"</code></pre>
            <p>Vraca <code>pronadeni_dijelovi</code> s poljima <code>tekst</code> i <code>bod</code> — bez LLM poziva.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">A3</span><h3>POST /api/chat</h3></div>
            <pre><code class="language-bash">curl -X POST http://localhost:8006/api/chat ^
  -H "Content-Type: application/json" ^
  -d "{\\"poruka\\":\\"Gdje je Stari Most?\\",\\"temperatura\\":0.3}"</code></pre>
            <div class="expected-output"><pre>{
  "odgovor": "Stari Most je u Mostaru...",
  "pronadeni_dijelovi": [{"tekst": "...", "bod": 2}]
}</pre></div>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">A4</span><h3>Swagger UI</h3></div>
            <p>Otvorite <a href="http://localhost:8006/docs">http://localhost:8006/docs</a> — testirajte endpointe interaktivno.</p>
          </div>
        </section>
"""


def _institutional_rag() -> str:
    scenarios = [
        ("FAQ nad pravilnikom o studiranju", "PDF pravilnika, chunk po clanku", "Visoka — citati obavezni"),
        ("Turisticki info kiosk", "Kratki tekstovi kao bih_turizam", "Srednja — danasnji projekat"),
        ("Pretraga zakonskih propisa", "Veliki korpus, hibridna pretraga", "Visoka — pgvector ili ES"),
        ("Interni IT dokumentacija", "Markdown u Gitu, periodski re-index", "Srednja — Chroma dovoljna"),
        ("Arhiva odluka", "Skenirani PDF — OCR prije chunkinga", "Visoka — ljudska revizija"),
    ]
    rows = "".join(
        f"<tr><td>{s}</td><td>{d}</td><td>{r}</td></tr>" for s, d, r in scenarios
    )
    return f"""
        <section id="rag-u-upravi">
          <h2>RAG na univerzitetu i u IT firmama — scenariji</h2>
          <p>Poglavlje 6 koristi turisticki tekst, ali principi vrijede za interne dokumente. Ključno: <strong>izvor</strong>,
          <strong>azuriranje indeksa</strong> i <strong>evaluacija</strong> prije produkcije.</p>
          <div class="table-wrapper"><table>
            <thead><tr><th>Scenario</th><th>Dokumenti</th><th>Rizik halucinacije</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
          <div class="info-box warning">
            <div class="info-box-title">GDPR i podaci</div>
            <p>RAG nad licnim podacima zahtijeva kontrolu pristupa, logovanje upita i jasnu politiku zadrzavanja vektora.</p>
          </div>
        </section>
"""


def _rag_evaluation() -> str:
    return """
        <section id="evaluacija-rag">
          <h2>Evaluacija RAG sistema</h2>
          <p>Bez mjerenja ne znate da li retrieval radi. Minimalni set za dan6-rag:</p>
          <ol>
            <li><strong>15 test pitanja</strong> — za svako zapisite ocekivani chunk ID ili kljucnu rijec</li>
            <li><strong>Retrieval precision</strong> — je li pravi odlomak u top-k?</li>
            <li><strong>Answer faithfulness</strong> — da li odgovor sadrzi samo cinjenice iz konteksta?</li>
            <li><strong>Refusal rate</strong> — koliko puta model ispravno kaze da nema informacije</li>
          </ol>
          <div class="table-wrapper"><table>
            <thead><tr><th>Metrika</th><th>Formula (pojednostavljeno)</th><th>Cilj na nastavi</th></tr></thead>
            <tbody>
              <tr><td>Hit@1</td><td>Pravi chunk na prvom mjestu / ukupno pitanja</td><td>&gt; 70% za keyword</td></tr>
              <tr><td>Hit@2</td><td>Pravi chunk u top-2</td><td>&gt; 85%</td></tr>
              <tr><td>Halucinacija</td><td>Odgovori s izmisljenim cinjenicama / ukupno</td><td>&lt; 10% uz strogi prompt</td></tr>
            </tbody>
          </table></div>
          <div class="exercise-box">
            <h4>Tablica evaluacije (predlozak)</h4>
            <p>Kolone: Pitanje | Ocekivani odlomak | Bod top-1 | Odgovor OK? | Napomena</p>
          </div>
        </section>
"""


def _embeddings_examples() -> str:
    pairs = [
        ("kralj", "kraljevina", "0.82", "Ista semanticka oblast"),
        ("automobil", "vozilo", "0.78", "Sinonim"),
        ("Sutjeska", "nacionalni park", "0.65", "Povezani koncepti u dokumentu"),
        ("cevapi", "burek", "0.55", "Ista sekcija — gastronomija"),
        ("Mostar", "server port", "0.05", "Nesrodno"),
    ]
    rows = "".join(
        f"<tr><td>{a}</td><td>{b}</td><td>{s}</td><td>{n}</td></tr>"
        for a, b, s, n in pairs
    )
    return f"""
          <h3>Ilustrativni parovi (hipoteticki embedding model)</h3>
          <div class="table-wrapper"><table>
            <thead><tr><th>Tekst A</th><th>Tekst B</th><th>Cosine (okvirno)</th><th>Napomena</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
          <p>Vrijednosti su ilustracija — stvarni score ovisi o modelu. Keyword pretraga za A/B daje 0 ako nema zajednicke rijeci.</p>
"""


def _main_py_walkthrough() -> str:
    return """
        <section id="main-py-detaljno">
          <h2>main.py — detaljni prolaz</h2>

          <div class="step-card">
            <div class="step-header"><span class="step-number">M1</span><h3>Inicijalizacija DIJELOVI</h3></div>
            <p>Pri startu servera <code>DIJELOVI = podijeli_na_dijelove(ucitaj_dokument(...))</code> — dokument se cita jednom.
            Promjena txt fajla zahtijeva restart uvicorn-a (<code>--reload</code> hvata Python, ne uvijek eksterni txt).</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">M2</span><h3>get_llm_client()</h3></div>
            <p>Bira provajdera iz <code>LLM_PROVIDER</code>. DeepSeek zahtijeva validan kljuc; Ollama koristi
            <code>api_key="ollama"</code> i <code>base_url=.../v1</code> — isti OpenAI SDK kao Poglavlje 5.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">M3</span><h3>pitaj_rag() — srce sistema</h3></div>
            <ol>
              <li><code>pronadi_relevantne(pitanje, DIJELOVI, top_k=TOP_K)</code></li>
              <li>Spoji tekstove s <code>---</code> separatorom u KONTEKST</li>
              <li>User poruka: <code>KONTEKST:\\n...\\n\\nPITANJE: ...</code></li>
              <li>Jedan async LLM poziv — nema function calling</li>
              <li>Vrati tuple (odgovor_tekst, lista pronadenih)</li>
            </ol>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">M4</span><h3>SYSTEM prompt</h3></div>
            <p>Tekst nalaze da odgovara <em>samo</em> iz konteksta i da kaze frazu o nedostatku informacije.
            Ovo je <strong>grounding instrukcija</strong> — bez nje model cesce halucinira.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">M5</span><h3>Endpoint /api/pretraga</h3></div>
            <p>Korisno za debug — vidite retrieval bez troska LLM tokena. Frontend moze prikazati bodove prije slanja chata.</p>
          </div>
        </section>
"""


def _pretraga_walkthrough() -> str:
    return """
        <section id="pretraga-detaljno">
          <h2>pretraga.py — kako radi bodovanje</h2>
          <p>Algoritam je namjerno jednostavan da ga svaki student moze reproducirati na papiru.</p>

          <div class="ascii-diagram">
            KEYWORD SCORING — korak po korak

            Pitanje: "Gdje je nacionalni park Sutjeska?"
              → ocisti_rijeci → {gdje, nacionalni, park, sutjeska}
              → minus STOP_RIJECI → {nacionalni, park, sutjeska}

            Za svaki odlomak u DIJELOVI:
              → ocisti_rijeci(odlomak) → set rijeci
              → bod = len(skup_pitanja & skup_odlomka)

            Sortiraj po bodu opadajuce → uzmi top_k
          </div>

          <div class="table-wrapper"><table>
            <thead><tr><th>Pitanje</th><th>Ocekivani top-1</th><th>Zajednicke rijeci</th></tr></thead>
            <tbody>
              <tr><td>Sutjeska Perućica</td><td>Odlomak o Sutjesci</td><td>sutjeska, perucica (ako u tekstu)</td></tr>
              <tr><td>UNESCO most</td><td>Stari Most ili Visegrad</td><td>unesco, most</td></tr>
              <tr><td>koliko stanovnika Pariz</td><td>(prazno ili nizak bod)</td><td>pariz — nije u dokumentu</td></tr>
            </tbody>
          </table></div>
        </section>
"""


def _docker_ports_reference() -> str:
    return """
        <section id="portovi-trening">
          <h2>Portovi na AI kursu</h2>
          <div class="table-wrapper"><table class="schedule-table">
            <thead><tr><th>Port</th><th>Servis</th><th>Folder</th><th>Poglavlje</th></tr></thead>
            <tbody>
              <tr><td>8001</td><td>dan1-tokeni</td><td>projekti/dan1-tokeni</td><td>1</td></tr>
              <tr><td>8002</td><td>dan2-film-chat</td><td>projekti/dan2-film-chat</td><td>2</td></tr>
              <tr><td>8003</td><td>dan3-ollama</td><td>projekti/dan3-ollama</td><td>3</td></tr>
              <tr><td>8004</td><td>dan4-prognoza</td><td>projekti/dan4-prognoza</td><td>4</td></tr>
              <tr><td>8005</td><td>dan5-retrospektiva</td><td>projekti/dan5-retrospektiva</td><td>5</td></tr>
              <tr><td><strong>8006</strong></td><td><strong>dan6-rag</strong></td><td>projekti/dan6-rag</td><td><strong>6</strong></td></tr>
              <tr><td>8000</td><td>ChromaDB</td><td>docker/chroma</td><td>6 (teorija)</td></tr>
              <tr><td>11434</td><td>Ollama API</td><td>docker/ollama</td><td>3+</td></tr>
            </tbody>
          </table></div>
        </section>
"""


def _cli_reference() -> str:
    return """
        <section id="cli-reference">
          <h2>CLI — cli/chat.py</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">C1</span><h3>Samo pretraga</h3></div>
            <pre><code class="language-bash">python cli/chat.py --pretraga "Jahorina skijanje"</code></pre>
            <p>Ne poziva LLM — idealno za debug retrievala.</p>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">C2</span><h3>Puni RAG</h3></div>
            <pre><code class="language-bash">python cli/chat.py --poruka "Koje su olimpijske planine?" --temperatura 0.2</code></pre>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">C3</span><h3>Interaktivni mod</h3></div>
            <pre><code class="language-bash">python cli/chat.py</code></pre>
            <p>Unos pitanja u petlji — kao mini chat u terminalu.</p>
          </div>
        </section>
"""


def _rag_vs_alternatives() -> str:
    return """
        <section id="rag-vs-alternative">
          <h2>RAG vs fine-tuning vs dugi prompt</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Pristup</th><th>Kada</th><th>Prednost</th><th>Mana</th></tr></thead>
            <tbody>
              <tr><td>Dugi prompt</td><td>&lt; 20 strana teksta</td><td>Nema infrastrukture</td><td>Ne skalira, skupi tokeni</td></tr>
              <tr><td>RAG</td><td>Veliki korpus, cesto azuriranje</td><td>Svjezi podaci, citati</td><td>Retrieval mora biti dobar</td></tr>
              <tr><td>Fine-tuning</td><td>Stil, format, domena</td><td>Brzi odgovori</td><td>Skupo, lose za nove cinjenice</td></tr>
              <tr><td>Function calling</td><td>Live API podaci</td><td>Tacni brojevi sada</td><td>Ne za staticki PDF arhiv</td></tr>
            </tbody>
          </table></div>
        </section>
"""


def _bih_turizam_deep_dive() -> str:
    """Detaljni pregled svake teme u izvornom dokumentu."""
    topics = [
        ("Uvod", "BiH kao turisticka destinacija — priroda, kultura, gastronomija, gostoprimstvo.", "turizam, Balkan, autenticno"),
        ("Rijeka Una", "Smaragdne vode, slapovi, Nacionalni park Una od 2008, rafting i kajak.", "Una, rafting, park"),
        ("Sutjeska", "Najstariji NP (1962), prasuma Perucica, Maglic 2386m, WWII znacaj.", "Sutjeska, Maglic, prasuma"),
        ("Hutovo Blato", "Mocvarno podrucje kod Capljine, 240+ vrsta ptica.", "Hutovo, ptice, ornitologija"),
        ("Blidinje", "Jezero, livade, zimski i ljetni turizam u srednjoj BiH.", "Blidinje, jezero, skijanje"),
        ("Neretva", "Rafting, ribolov, maraton u ladama kroz Mostar i dolinu.", "Neretva, ladja, maraton"),
        ("Stari Most", "1566, UNESCO, obnova 2004, skokovi u Neretvu.", "Mostar, UNESCO, most"),
        ("Bascarsija", "Sarajevo 15. vijek, dzamije, crkve, sinagoga — Evropski Jerusalim.", "Sarajevo, Bascarsija"),
        ("Visegrad", "Most na Drini 1577, UNESCO, Andric — Na Drini cuprija.", "Drina, Visegrad, Andric"),
        ("Pocitelj", "Srednjovjekovni grad na Neretvi, umjetnicka kolonija.", "Pocitelj, kula"),
        ("Jajce", "Vodopad 22m u centru, kraljevski grad, AVNOJ 1943.", "Jajce, vodopad, AVNOJ"),
        ("Medugorje", "Hodocasnicko svetiste od 1981, preko milion posjetilaca.", "Medugorje, Marija"),
        ("Vjerska raznolikost", "Sarajevo — dzamija, katedrala, crkva, sinagoga u blizini.", "vjera, tolerancija"),
        ("Olimpijske planine", "Bjelasnica, Jahorina, Igman — ZOI 1984, skijanje.", "Jahorina, Igman, 1984"),
        ("Avantura", "Rafting Tara/Neretva/ Una, via ferrata, paraglajding, zip-line.", "avantura, rafting, Tara"),
        ("Cevapi i burek", "Nacionalna jela, rivalstvo gradova oko cevapa.", "cevapi, burek, somun"),
        ("Kafa i vina", "Bosanska kafa u dzezvi, zilavka, blatina, Livanjski sir.", "kafa, vino, sir"),
        ("Statistika", "Rast posjeta, Turska, Hrvatska, Njemacka, Arapske zemlje.", "statistika, posjete"),
        ("Izazovi", "Infrastruktura, promocija, administrativna slozenost entiteta.", "infrastruktura, izazovi"),
        ("Prilike", "Eko-turizam, gastro-trend, digitalna promocija drustvenih mreza.", "prilike, eko, digital"),
    ]
    cards = []
    for i, (title, desc, kw) in enumerate(topics, 1):
        cards.append(f"""
          <div class="step-card">
            <div class="step-header"><span class="step-number">{i}</span><h3>{title}</h3></div>
            <p>{desc}</p>
            <p><strong>Kljucne rijeci za pretragu:</strong> <code>{kw}</code></p>
            <div class="exercise-box">
              <h4>Brzi test</h4>
              <p>Postavite pitanje koje koristi barem jednu kljucnu rijec i provjerite <code>/api/pretraga</code>.</p>
            </div>
          </div>""")
    return f"""
        <section id="bih-turizam-pregled">
          <h2>Dokument bih_turizam.txt — tema po tema</h2>
          <p>Keyword RAG radi bolje kad poznajete sadrzaj izvora. Pregledajte svaku temu prije vjezbi.</p>
          {"".join(cards)}
        </section>
"""


def _frontend_notes() -> str:
    return """
        <section id="frontend-rag">
          <h2>Frontend — static/index.html</h2>
          <p>Web UI prikazuje tri kljucna elementa RAG iskustva:</p>
          <ol>
            <li><strong>Polje za pitanje</strong> — korisnicki upit</li>
            <li><strong>Panel pronalazaka</strong> — bodovi i skraceni tekst odlomaka (transparentnost)</li>
            <li><strong>Odgovor modela</strong> — generisani tekst nakon retrievala</li>
          </ol>
          <div class="step-card">
            <div class="step-header"><span class="step-number">F1</span><h3>fetch /api/chat</h3></div>
            <pre><code class="language-javascript">const res = await fetch("/api/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ poruka: tekst, temperatura: 0.3 }),
});
const data = await res.json();
// data.odgovor, data.pronadeni_dijelovi</code></pre>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">F2</span><h3>Prikaz izvora</h3></div>
            <p>Za svaki element u <code>pronadeni_dijelovi</code> prikazite <code>bod</code> i prvih ~200 znakova
            <code>tekst</code> — korisnik vidi grounding prije nego procita odgovor.</p>
          </div>
          <div class="checkpoint-box"><strong>UX savjet:</strong> Kad nema pronalazaka, prikazite upozorenje
          prije odgovora — korisnik zna da model nema citatljiv izvor.</div>
        </section>
"""


def _ollama_rag_notes() -> str:
    return """
        <section id="ollama-rag">
          <h2>RAG s Ollama (lokalno)</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">O1</span><h3>.env za Ollama</h3></div>
            <pre><code class="language-bash">LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:1b</code></pre>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">O2</span><h3>Pokreni Ollama</h3></div>
            <pre><code class="language-bash">cd docker\\ollama
docker compose up -d
docker exec ai-trening-ollama ollama pull llama3.2:1b</code></pre>
          </div>
          <p>Retrieval (keyword) je identican — mijenja se samo generation korak. Kvaliteta odgovora ovisi o velicini modela.</p>
          <div class="info-box warning">
            <div class="info-box-title">Mali model</div>
            <p>llama3.2:1b ponekad ignorise system prompt o kontekstu — testirajte halucinacije s pitanjima izvan dokumenta.</p>
          </div>
        </section>
"""


def _predavac_checklist() -> str:
    return """
        <section id="predavac-checklist">
          <h2>Checklist za predavaca</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">P1</span><h3>Prije pocetka</h3></div>
            <ul>
              <li>Chroma Docker pokrenut (opciono za demo)</li>
              <li>Ollama ili DeepSeek kljuc spreman</li>
              <li>dan6-rag radi na 8006 — probajte jedno pitanje</li>
              <li>Projektor prikazuje ASCII dijagram RAG toka</li>
            </ul>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">P2</span><h3>Wow momenti</h3></div>
            <ul>
              <li>/api/pretraga — studenti vide bodove uzivo</li>
              <li>Pitanje izvan dokumenta — model kaze da nema info</li>
              <li>Usporedba pitanja sa i bez zajednickih rijeci</li>
              <li>Port 8000 heartbeat vs port 8006 chat — dva servisa</li>
            </ul>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">P3</span><h3>Zavrsna poruka</h3></div>
            <p>Danas ste vidjeli arhitekturu. Poglavlje 7 zamjenjuje keyword embeddingom — ista slika, drugi retrieval.</p>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">P4</span><h3>Linkovi za studente</h3></div>
            <ul>
              <li><a href="../projekti/dan6-rag/uputstvo.html">uputstvo.html</a> — puni vodic za projekat</li>
              <li><a href="../projekti/dan6-rag/README.md">README.md</a> — brzi start</li>
              <li><a href="dan5.html">dan5.html</a> — retrospektiva prije RAG-a</li>
              <li><a href="dan7.html">dan7.html</a> — sljedeci korak (embedding RAG)</li>
            </ul>
          </div>
        </section>
"""


def _dan5_to_dan6_bridge() -> str:
    return """
        <section id="most-dan5-dan6">
          <h2>Most od Poglavlja 5 do Poglavlja 6</h2>
          <p>Poglavlje 5 (retrospektiva) zavrsava stateless LLM klijentom — model odgovara samo iz system prompta.
          Poglavlje 6 dodaje <strong>dinamicki kontekst</strong> iz dokumenta prije svakog odgovora.</p>
          <div class="ascii-diagram">
            EVOLUCIJA ARHIVARA

            Poglavlje 5:  system_prompt + user_poruka  →  LLM  →  odgovor
            Poglavlje 6:  dokument → retrieval → kontekst + pitanje  →  LLM  →  odgovor + izvori
          </div>
          <div class="table-wrapper"><table>
            <thead><tr><th>Komponenta</th><th>dan5-retrospektiva</th><th>dan6-rag</th></tr></thead>
            <tbody>
              <tr><td>Izvor znanja</td><td>PRESETS (fiksni tekst)</td><td>bih_turizam.txt (chunkovi)</td></tr>
              <tr><td>API endpoint</td><td>POST /api/chat</td><td>GET /api/pretraga + POST /api/chat</td></tr>
              <tr><td>Odgovor JSON</td><td>tekst</td><td>tekst + pronadeni_dijelovi</td></tr>
              <tr><td>Port</td><td>8005</td><td>8006</td></tr>
              <tr><td>CLI</td><td>chat_direct, compare</td><td>chat.py --pretraga / --poruka</td></tr>
            </tbody>
          </table></div>
          <div class="info-box tip">
            <div class="info-box-title">Zajednicko</div>
            <p>Oba projekta koriste FastAPI, OpenAI SDK, DeepSeek/Ollama, .env — menjate samo logiku izmedju HTTP i LLM-a.</p>
          </div>
        </section>
"""


def _security_and_compliance() -> str:
    return """
        <section id="rag-sigurnost">
          <h2>Sigurnost i uskladenost RAG sistema</h2>
          <ul>
            <li><strong>Kontrola pristupa</strong> — ko smije postavljati pitanja i koji dokumenti ulaze u indeks</li>
            <li><strong>Logovanje</strong> — upiti i vraceni chunkovi za audit (bez osjetljivih podataka u logovima)</li>
            <li><strong>Prompt injection</strong> — zlonamjerni tekst u dokumentu moze pokusati promijeniti ponasanje modela</li>
            <li><strong>Azuriranje indeksa</strong> — zastarjeli chunkovi daju zastarjele odgovore</li>
            <li><strong>Lokalni vs cloud LLM</strong> — Ollama drzi pitanja na vasem serveru; DeepSeek salje kontekst u cloud</li>
          </ul>
          <div class="concept-box-dark">
            <p>Na nastavi koristimo javni turisticki tekst. U produkciji nad internim dokumentima obavezna je
            procjena rizika i ljudska revizija odgovora za kriticne odluke.</p>
          </div>
          <div class="table-wrapper"><table>
            <thead><tr><th>Rizik</th><th>Mitigacija</th></tr></thead>
            <tbody>
              <tr><td>Halucinacija</td><td>Strogi prompt, niska temperatura, prikaz izvora</td></tr>
              <tr><td>Curenje podataka u cloud</td><td>Ollama ili enterprise ugovor s provajderom</td></tr>
              <tr><td>Pogresan chunk</td><td>Evaluacija, reranking (Poglavlje 7+)</td></tr>
              <tr><td>Zastarjeli dokument</td><td>Verzionisanje indeksa, datum u metapodacima</td></tr>
            </tbody>
          </table></div>
        </section>
"""


def _glossary_extended() -> str:
    extra = [
        ("Hybrid search", "Kombinacija keyword (BM25) i vektorske pretrage — cesto bolji rezultati."),
        ("Reranking", "Drugi model koji presortira top-N chunkova prije LLM-a."),
        ("BM25", "Klasicni algoritam keyword pretrage koristen u Elasticsearchu."),
        ("Collection (Chroma)", "Imenovani skup vektora — ekvivalent tabele u SQL."),
        ("Metadata filter", "Pretraga samo unutar podskupa (npr. sekcija=zakoni)."),
        ("Context window", "Maksimalan broj tokena u jednom LLM pozivu — ogranicava velicinu RAG konteksta."),
        ("Ingestion pipeline", "Cijeli tok od PDF/TXT do indeksiranih chunkova."),
        ("Query expansion", "Prosirivanje upita sinonimima prije pretrage."),
        ("Faithfulness", "Mjera da li odgovor odgovara kontekstu — metrika evaluacije."),
        ("Citation", "Eksplicitna referenca na izvor (stranica, clanak)."),
    ]
    rows = "".join(f"<tr><td><strong>{t}</strong></td><td>{d}</td></tr>" for t, d in extra)
    return f"""
        <section id="pojmovnik-napredno">
          <h2>Pojmovnik — napredni pojmovi (Poglavlje 7 preview)</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Pojam</th><th>Objasnjenje</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
        </section>
"""


def _deep_theory_supplement() -> str:
    """Dodatni teorijski sadrzaj za dosezanje 1800+ linija HTML-a."""
    sections = []

    rag_timeline = [
        ("2020", "RAG paper (Lewis et al.) — popularizacija kombinacije retrieval + LLM"),
        ("2022", "ChatGPT — masovna upotreba, potreba za groundingom"),
        ("2023", "Chroma, LangChain, LlamaIndex — alati za brzi prototip"),
        ("2024+", "Hibridna pretraga, reranking, multimodalni RAG"),
    ]
    rows = "".join(f"<tr><td>{y}</td><td>{d}</td></tr>" for y, d in rag_timeline)
    sections.append(f"""
        <section id="rag-povijest">
          <h2>Kratka povijest RAG-a</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Godina</th><th>Dogadaj</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
          <p>Na nastavi ne implementiramo sve napredne tehnike — fokus je na razumijevanju
          <strong>retrieval → prompt → generation</strong> lanca koji ostaje isti i u produkciji.</p>
        </section>
    """)

    haluc_examples = [
        ("Bez konteksta", "Koliko turista posjeti Sutjesku godisnje?", "Model moze izmisliti broj npr. 50.000"),
        ("S RAG, los retrieval", "Isto pitanje, pogresan chunk", "Odgovor o Neretvi umjesto Sutjeske"),
        ("S RAG, dobar retrieval", "Chunk sa Sutjeskom bez broja", "Ispravno: u dokumentu nema te informacije"),
        ("S RAG, visoka temp", "Dobar chunk, temp=1.2", "Dodaje spekulativne detalje"),
    ]
    hrows = "".join(
        f"<tr><td>{s}</td><td><code>{q}</code></td><td>{o}</td></tr>"
        for s, q, o in haluc_examples
    )
    sections.append(f"""
        <section id="halucinacije-primjeri">
          <h2>Halucinacije — konkretni primjeri</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Scenario</th><th>Pitanje</th><th>Moguci ishod</th></tr></thead>
            <tbody>{hrows}</tbody>
          </table></div>
          <div class="concept-box-dark">
            <p>RAG nije magija — <strong>kvaliteta odgovora = kvaliteta retrievala + kvaliteta prompta + disciplina modela</strong>.
            Zato dan6-rag prikazuje bodove i odlomke u UI-ju.</p>
          </div>
        </section>
    """)

    chunk_tips = [
        "Preklapanje (overlap) 10–20% izmedju chunkova smanjuje gubitak konteksta na granici.",
        "Metapodaci (naslov sekcije, stranica) pomazu filterima u vektorskoj bazi.",
        "Previse mali chunk gubi kontekst; previse veliki unosi sum u prompt.",
        "Za zakone — chunk po clanku ili stavci, ne po nasumicnom broju tokena.",
        "NAPOMENA u bih_turizam.txt se preskace — primjer ciscenja metateksta.",
    ]
    tips_html = "".join(f"<li>{t}</li>" for t in chunk_tips)
    sections.append(f"""
        <section id="chunking-best-practices">
          <h2>Chunking — najbolje prakse</h2>
          <ul>{tips_html}</ul>
          <div class="exercise-box">
            <h4>Vjezba: dizajn chunka</h4>
            <p>Zamislite interni pravilnik od 80 strana. Kako biste ga podijelili?
            Argumentirajte: po clanku, po stranici, ili fiksno 500 tokena?</p>
          </div>
        </section>
    """)

    exercises_classroom = [
        ("4.5", "Usporedi keyword i Chroma", "Isto pitanje u /api/pretraga i Chroma query — zapisite razliku"),
        ("4.6", "Promijeni TOP_K", "Privremeno TOP_K=1 pa TOP_K=5 — kvaliteta odgovora"),
        ("4.7", "System prompt", "Olabavite pravilo o kontekstu — broj halucinacija"),
        ("4.8", "DeepSeek vs Ollama", "Isti RAG prompt na oba provajdera"),
        ("4.9", "Network tab", "U DevTools vidite JSON payload za /api/chat"),
        ("4.10", "Par u paru", "Jedan student pise pitanje, drugi pogadja koji chunk ce pobijediti"),
    ]
    ex_html = "".join(
        f'<div class="exercise-box"><h4>{n}</h4><p>{d}</p></div>'
        for n, t, d in exercises_classroom
    )
    sections.append(f"""
        <section id="blok4-nastavak">
          <h2>Blok 4 — dodatne vjezbe</h2>
          {ex_html}
        </section>
    """)

    notebook_steps = [
        ("Ucitaj .env i provjeri dokument", "from dokument import DIJELOVI\\nprint(len(DIJELOVI))"),
        ("Test pretrage bez FastAPI", "from pretraga import pronadi_relevantne\\nprint(pronadi_relevantne('Sutjeska', DIJELOVI))"),
        ("Jedan LLM poziv rucno", "asyncio.run(pitaj_rag(client, model, 'Stari Most?', 0.3))"),
        ("Chroma heartbeat", "chromadb.HttpClient(host='localhost', port=8000).heartbeat()"),
    ]
    nb_cards = []
    for i, (title, code) in enumerate(notebook_steps, 1):
        nb_cards.append(f"""
          <div class="step-card">
            <div class="step-header"><span class="step-number">N{i}</span><h3>{title}</h3></div>
            <pre><code class="language-python">{code}</code></pre>
          </div>""")
    sections.append(f"""
        <section id="notebook-lab">
          <h2>Notebook laboratorij (opciono)</h2>
          <p>Možete kreirati <code>notebooks/dan6_rag.ipynb</code> u projektu i pokrenuti korake ispod.</p>
          {"".join(nb_cards)}
        </section>
    """)

    token_notes = [
        ("System prompt", "~80 tokena", "Fiksno po pozivu"),
        ("Kontekst (2 chunka)", "~400–800 tokena", "Ovisi o duzini odlomaka"),
        ("Pitanje korisnika", "~10–30 tokena", "—"),
        ("Odgovor (limit 4 recenice)", "~80–150 tokena", "System prompt ogranicava"),
    ]
    trows = "".join(
        f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in token_notes
    )
    sections.append(f"""
        <section id="rag-tokeni">
          <h2>RAG i tokeni (Poglavlje 1 recap)</h2>
          <p>Svaki RAG poziv troši tokene na input (system + kontekst + pitanje) i output (odgovor).
          Zato TOP_K ne smije biti prevelik.</p>
          <div class="table-wrapper"><table>
            <thead><tr><th>Komponenta</th><th>Okvirno</th><th>Napomena</th></tr></thead>
            <tbody>{trows}</tbody>
          </table></div>
          <div class="info-box tip">
            <div class="info-box-title">Optimizacija</div>
            <p>Skracivanje chunkova, sazetak prije LLM-a (Poglavlje 7+) i caching cestih pitanja smanjuju trošak.</p>
          </div>
        </section>
    """)

    qdrant_es = [
        ("Qdrant", "Rust, REST/gRPC", "Filteri po metapodacima, self-hosted ili cloud"),
        ("Elasticsearch", "Lucene + dense vectors", "Kad vec imate ES za logove i full-text"),
        ("Weaviate", "GraphQL API", "Multimodalni use caseovi"),
        ("FAISS", "Biblioteka (ne server)", "Lokalni eksperimenti, nije baza po sebi"),
    ]
    qrows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in qdrant_es)
    sections.append(f"""
        <section id="alati-detaljno">
          <h2>Vektorski alati — dodatni pregled</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Alat</th><th>Tehnologija</th><th>Napomena</th></tr></thead>
            <tbody>{qrows}</tbody>
          </table></div>
        </section>
    """)

    return "\n".join(sections)


def _practice_questions_extended() -> str:
    """Dodatni primjeri pitanja za vježbu — proširuje dokumentaciju."""
    questions = [
        ("Gdje je Stari Most?", "Kulturno-historijsko naslijeđe — Mostar, 1566, UNESCO"),
        ("Šta je Međugorje?", "Vjerski turizam — hodočasničko svetište"),
        ("Koji su nacionalni parkovi?", "Una, Sutjeska, Hutovo Blato, Blidinje"),
        ("Šta jedu turisti?", "Gastronomija — ćevapi, burek, bosanska kafa"),
        ("Zimske olimpijske planine?", "Bjelašnica, Jahorina, Igman — 1984."),
        ("Rafting rijeke?", "Neretva, Una, Tara — avanturistički turizam"),
        ("Koliko stanovnika ima Pariz?", "Nema u dokumentu — model treba reći da nema informacije"),
        ("Šta je RAG?", "Meta-pitanje — nije u bih_turizam.txt"),
    ]
    rows = "".join(
        f"<tr><td><code>{q}</code></td><td>{e}</td></tr>" for q, e in questions
    )
    return f"""
          <h3>Primjeri pitanja za test</h3>
          <div class="table-wrapper"><table>
            <thead><tr><th>Pitanje</th><th>Očekivani izvor u dokumentu</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
"""


def main():
    body = f"""
        <div class="day-header">
          <h1>Poglavlje 6 — RAG (Retrieval Augmented Generation)</h1>
          <p class="subtitle">Od LLM chata do pretrage dokumenata — embeddings, chunking, keyword RAG i uvod u ChromaDB</p>
          <div class="day-meta">
            <span>&#x1F4C5; Trajanje: 7-8 sati</span>
            <span>&#x1F4BB; Projekt: dan6-rag</span>
            <span>&#x1F310; Port: 8006</span>
            <span>&#x1F3AF; Nivo: Koncept + prvi RAG</span>
          </div>
        </div>

        <div class="info-box tip">
          <div class="info-box-title">Ciljevi učenja</div>
          <ul>
            <li>Objasniti šta je <strong>RAG</strong> i zašto LLM sam po sebi nije baza znanja</li>
            <li>Razumjeti <strong>embeddings</strong> — tekst kao vektor u prostoru značenja</li>
            <li>Interpretirati <strong>cosine similarity</strong> i top-k rezultate pretrage</li>
            <li>Uporediti strategije <strong>chunkinga</strong> na primjeru <code>bih_turizam.txt</code></li>
            <li>Objasniti ulogu <strong>vektorskih baza</strong> (Chroma, pgvector) i HNSW intuitivno</li>
            <li>Implementirati jednostavan <strong>keyword RAG</strong> u FastAPI projektu na portu 8006</li>
            <li>Pokrenuti <strong>ChromaDB</strong> u Dockeru (port 8000) i razlikovati ga od aplikacije</li>
            <li>Prepoznati <strong>halucinacije</strong> i kako grounding kontekstom smanjuje rizik</li>
          </ul>
        </div>

        <div class="info-box warning">
          <div class="info-box-title">Dva porta — ne miješajte</div>
          <p><strong>8006</strong> = vaš RAG chat (<code>dan6-rag</code>). <strong>8000</strong> = ChromaDB u Dockeru (teorija + notebook).
          Puni korak-po-korak vodič za projekat:
          <a href="../projekti/dan6-rag/uputstvo.html">uputstvo.html</a>.</p>
        </div>

        <section id="mapa-dana">
          <h2>Mapa dana</h2>
          <p>Poglavlje 6 uvodi <strong>RAG</strong> — most između statičkog chata (Poglavlja 2 i 5) i produkcijskih sistema pretrage dokumenata.
          Jutro: teorija (embeddings, chunking, baze). Poslije ručka: gradite keyword RAG nad turističkim tekstom o BiH.</p>
          {_rag_ascii_offline()}
          {_rag_ascii_online()}
        </section>

        <section id="satnica">
          <h2>Plan poglavlja</h2>
          <div class="table-wrapper"><table class="schedule-table">
            <thead><tr><th>Trajanje</th><th>Aktivnost</th><th>Sekcija</th></tr></thead>
            <tbody>
              {_schedule_rows()}
            </tbody>
          </table></div>
        </section>

        <section id="blok0-preduslovi">
          <h2>Blok 0 — Preduslovi</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">0</span><h3>Provjera okruženja</h3></div>
            <pre><code class="language-bash">python --version
docker ps
cd projekti\\dan6-rag
copy .env.example .env
python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt</code></pre>
            <div class="checkpoint-box"><strong>Checkpoint:</strong> Python 3.10+, Docker radi (Ollama opciono),
            <code>podaci/bih_turizam.txt</code> postoji, <code>DEEPSEEK_API_KEY</code> ili Ollama u .env.</div>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">0b</span><h3>Brzi test dokumenta</h3></div>
            <pre><code class="language-bash">python -c "from dokument import DIJELOVI; print(len(DIJELOVI), 'odlomaka')"</code></pre>
            <div class="expected-output"><pre>15 odlomaka</pre></div>
            <p>Broj može varirati — bitno je da nije 0.</p>
          </div>
        </section>

        <section id="teorija-rag-uvod">
          <h2>Teorija — Uvod u RAG</h2>
          <p><strong>RAG (Retrieval Augmented Generation)</strong> je obrazac u kojem LLM ne odgovara „iz glave",
          već prvo <em>dohvati</em> relevantne dijelove vaših dokumenata, pa tek onda generiše odgovor.</p>

          <div class="concept-box-dark">
            <p><strong>Definicija:</strong> RAG = Retrieval (pretraga) + Augmented (proširen prompt kontekstom) +
            Generation (odgovor modela). Tri faze, dva svijeta: indeksiranje (offline) i odgovaranje (online).</p>
          </div>

          <h3>Problem koji RAG rješava</h3>
          <ul>
            <li>LLM je treniran na javnom internetu do određenog datuma — ne zna vaše interne pravilnike</li>
            <li>Stavljanje cijelog arhiva u prompt ne staje u context window i košta previše tokena</li>
            <li>Bez izvora model lako <strong>halucinira</strong> — zvuči uvjerljivo, ali je pogrešno</li>
            <li>U ozbiljnim sistemima (fakultet, firma, zdravstvo) trebate znati odakle dolazi informacija</li>
          </ul>

          <h3>Usporedba s prethodnim poglavljima</h3>
          {_dan_comparison_table()}

          <div class="info-box tip">
            <div class="info-box-title">Analogija</div>
            <p>RAG je kao referent koji prvo otvori fascikl sa turističkim podacima o BiH, označi dvije relevantne stranice,
            pa tek onda pozove eksperta (LLM) da objasni korisniku — samo na osnovu označenog.</p>
          </div>

          <h3>Kada koristiti RAG</h3>
          <div class="table-wrapper"><table>
            <thead><tr><th>Scenario</th><th>RAG?</th><th>Alternativa</th></tr></thead>
            <tbody>
              <tr><td>FAQ nad pravilnikom</td><td>Da</td><td>—</td></tr>
              <tr><td>Live vrijeme na adresi</td><td>Ne</td><td>Function calling (Poglavlje 4)</td></tr>
              <tr><td>Kreativno pisanje</td><td>Rijetko</td><td>Čist chat</td></tr>
              <tr><td>Pretraga zakona i članaka</td><td>Da</td><td>RAG + citati</td></tr>
              <tr><td>Mali fiksni JSON (10 filmova)</td><td>Ne nužno</td><td>Staviti u prompt (Poglavlje 2)</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="teorija-embeddings">
          <h2>Teorija — Embeddings (vektorizacija teksta)</h2>
          <p><strong>Embedding</strong> je niz brojeva (vektor) koji predstavlja značenje teksta. Model za embedding
          treniran je tako da slični tekstovi imaju bliske vektore u visokodimenzionalnom prostoru.</p>

          <div class="concept-box-dark">
            <p><strong>Analogija — koordinate u prostoru značenja:</strong> Zamislite mapu gdje je „kralj" blizu „kraljevina",
            a daleko od „automobil". Embedding model „postavlja" riječi i rečenice na te koordinate — ali s 384 ili 1536 dimenzija.</p>
          </div>

          <h3>Kako nastaje embedding</h3>
          <ol>
            <li>Uzmete rečenicu: „Nacionalni park Sutjeska je u BiH."</li>
            <li>Model (npr. <code>sentence-transformers</code>, OpenAI <code>text-embedding-3-small</code>) je pretvori u vektor</li>
            <li>Vektor spremite u vektorsku bazu zajedno s originalnim tekstom i metapodacima</li>
            <li>Pitanje korisnika također postaje vektor — pretražujete najbliže susjede</li>
          </ol>

          <h3>Multilingvalni embeddingi</h3>
          <p>Za bosanski/hrvatski/srpski i engleski koristite modele označene kao <em>multilingual</em>
          (npr. <code>paraphrase-multilingual-MiniLM-L12-v2</code>). Oni mapiraju „turizam" i „tourism" u bliske vektore
          čak i bez identične riječi — za razliku od keyword pretrage u dan6-rag.</p>

          <div class="table-wrapper"><table>
            <thead><tr><th>Model (primjer)</th><th>Dimenzije</th><th>Napomena</th></tr></thead>
            <tbody>
              <tr><td>OpenAI text-embedding-3-small</td><td>1536</td><td>Cloud API, kvalitetan</td></tr>
              <tr><td>all-MiniLM-L6-v2</td><td>384</td><td>Lokalno, brz, uglavnom EN</td></tr>
              <tr><td>multilingual-MiniLM</td><td>384</td><td>BS/HR/SR + EN</td></tr>
              <tr><td>nomic-embed-text (Ollama)</td><td>768</td><td>Lokalno preko Ollama</td></tr>
            </tbody>
          </table></div>

          <h3>Dimenzije — šta znače</h3>
          <p>Više dimenzija može nositi više nijansi značenja, ali i više memorije i sporiju pretragu.
          Za nastavu: 384 dimenzije je dovoljno da razumijete koncept. Produkcija bira model prema jeziku, SLA i budžetu.</p>

          <pre><code class="language-python"># Ilustracija — nije dio dan6-rag projekta
# embedding = model.encode("Stari Most u Mostaru")
# len(embedding) → 384
# embedding[:5] → [0.023, -0.118, 0.442, ...]</code></pre>

          <div class="info-box tip">
            <div class="info-box-title">Poglavlje 6 vs Poglavlje 7</div>
            <p>Danas <strong>ne računamo</strong> embeddinge u kodu — koristimo keyword bodove da vidite RAG tok.
            Poglavlje 7 dodaje pravi embedding pipeline i Chroma kolekciju.</p>
          </div>
          {_embeddings_examples()}
        </section>

        <section id="teorija-cosine">
          <h2>Teorija — Cosine similarity</h2>
          <p>Kada imate dva vektora (pitanje i odlomak), trebate mjeru koliko su „u istom smjeru".
          <strong>Cosine similarity</strong> mjeri ugao između vektora, ne obim — vrijednost od -1 do 1;
          u praksi za tekstualne embeddinge uglavnom 0 do 1.</p>

          <div class="ascii-diagram">
            COSINE — intuitivno (2D skica)

                 pitanje •
                        /|
                       / |  mali ugao → visok cosine (slično)
                      /  |
                     •   |
                  chunk   |
                          |
            daleko •      |   veliki ugao → nizak cosine
          </div>

          <p>Formula: cos(θ) = (A · B) / (||A|| × ||B||). Biblioteke (numpy, faiss, Chroma) računaju ovo za milione vektora.</p>

          <h3>Interpretacija rezultata</h3>
          {_cosine_score_table()}

          <div class="checkpoint-box"><strong>Checkpoint razumijevanja:</strong> Top-k pretraga vraća k chunkova s
          <em>najvišim</em> cosine score-om. Prazan rezultat ili nizak score → LLM ne bi smio izmišljati — treba reći „nemam informaciju".</div>

          <h3>Top-k parametar</h3>
          <p>U <code>dan6-rag</code> koristimo <code>TOP_K = 2</code>. Premalo k → propuštate kontekst. Previše k → šum u promptu i više tokena.
          Tipično: 3–5 za kratke FAQ, 10+ za složene analize.</p>
        </section>

        <section id="teorija-chunking">
          <h2>Teorija — Chunking strategije</h2>
          <p><strong>Chunking</strong> je dijeljenje velikog dokumenta na manje jedinice za indeksiranje.
          Loš chunk rezće rečenicu na pola i gubi smisao; dobar chunk je semantički koherentan.</p>
          {_chunking_examples()}
          <div class="exercise-box">
            <h4>Mini-vježba (2 min)</h4>
            <p>Otvorite <code>podaci/bih_turizam.txt</code>. Koliko paragrafa bi imali da chunking radi po praznom redu?
            Koji paragraf bi dobio najviše bodova za pitanje „UNESCO most"?</p>
          </div>
        </section>

        <section id="teorija-vektorske-baze">
          <h2>Teorija — Vektorske baze podataka</h2>
          <p><strong>Šta su?</strong> Specijalizirane baze koje čuvaju vektore i podržavaju brzu pretragu „najbližih susjeda"
          (nearest neighbor). Umjesto <code>WHERE naziv = 'Sutjeska'</code> tražite <code>WHERE vector NEAR query_vector</code>.</p>

          <h3>Zašto ne obična SQL tabela?</h3>
          <ul>
            <li>Čuvanje 10 000 vektora po 1536 dimenzija = ogromna matrica — treba indeks (HNSW, IVF)</li>
            <li>Pretraga svih vektora linearno je spora — HNSW gradi graf susjeda za logaritamsko vrijeme</li>
            <li>Metapodaci (izvor, stranica, datum) idu uz svaki vektor</li>
          </ul>

          <div class="concept-box-dark">
            <p><strong>HNSW intuitivno:</strong> Zamislite biblioteku gdje su slične knjige na istoj polici, a „mostovi"
            u susjedstvu. Ne pregledavate cijelu zgradu — skačete po policama prema sve specifičnijim regalima dok ne nađete top-k.</p>
          </div>

          <div class="ascii-diagram">
            VEKTORSKA BAZA — pojednostavljeno

            Kolekcija "bih_turizam"
            ├── chunk_id: 1  vector: [0.02, ...]  meta: {{sekcija: "Una"}}
            ├── chunk_id: 2  vector: [0.11, ...]  meta: {{sekcija: "Sutjeska"}}
            └── chunk_id: 3  vector: [-0.05,...]  meta: {{sekcija: "Gastronomija"}}

            upit → embed(pitanje) → HNSW pretraga → top 3 ID-a → vrati tekst
          </div>
        </section>

        <section id="teorija-usporedba">
          <h2>Teorija — Usporedba alata za pretragu</h2>
          {_vector_db_comparison()}
          <div class="info-box tip">
            <div class="info-box-title">Praktični savjet</div>
            <p>Za nastavu i prvi RAG: Chroma ili čak keyword (dan6-rag). Za organizaciju s postojećim Postgresom: pogledajte pgvector.
            Elasticsearch kada već imate ELK stack za logove i dokumente.</p>
          </div>
        </section>

        <section id="teorija-postgres-sql">
          <h2>Teorija — pgvector vs SQLite na kursu</h2>
          <p>Na AI kursu koristimo <strong>SQLite</strong> za klasične relacijske podatke (finalni projekat u Poglavlju 7) — baza je jedan fajl, ugrađena u Python.
          <strong>pgvector</strong> je ekstenzija za <em>PostgreSQL</em> — druga baza, ali isti SQL jezik u osnovi.</p>

          <div class="table-wrapper"><table>
            <thead><tr><th>Aspekt</th><th>SQLite (kurs)</th><th>PostgreSQL + pgvector</th></tr></thead>
            <tbody>
              <tr><td>Primarna svrha</td><td>Tabele, JOIN, izvještaji</td><td>Tabele + vektorska kolona</td></tr>
              <tr><td>Vektorska pretraga</td><td>Ne (osim uz ekstenziju sqlite-vec)</td><td>Da — <code>vector_cosine_ops</code></td></tr>
              <tr><td>Na ovom kursu</td><td>dan7-finale/2-sql-api (fajl fakultet.db)</td><td>Teorijski — opciono Poglavlje 7</td></tr>
              <tr><td>Hibridni upit</td><td>SQL + aplikacioni kod</td><td>Jedan upit: filter + ORDER BY distance</td></tr>
            </tbody>
          </table></div>

          <pre><code class="language-sql">-- Ilustracija pgvector (ne izvršavamo — samo za poređenje)
-- SELECT content, embedding &lt;=&gt; query_embedding AS distance
-- FROM documents
-- ORDER BY distance
-- LIMIT 5;</code></pre>

          <p>Zaključak: SQLite koristimo za strukturirane podatke (tabele, JOIN, filteri); pgvector je referenca kako industrija spaja SQL i semantičku pretragu.</p>
        </section>

        <section id="teorija-chroma-docker">
          <h2>Teorija — ChromaDB u Dockeru</h2>
          <p>ChromaDB je vektorska baza otvorenog koda. Na kursu je pakovana u
          <code>docker/chroma/docker-compose.yml</code> i sluša na <strong>portu 8000</strong>.</p>
          {_chroma_steps()}
        </section>

        <section id="teorija-keyword-vs-embedding">
          <h2>Teorija — Keyword vs embedding pretraga</h2>

          <div class="table-wrapper"><table>
            <thead><tr><th>Kriterij</th><th>Keyword (dan6-rag)</th><th>Embedding (Poglavlje 7)</th></tr></thead>
            <tbody>
              <tr><td>Sinonimi</td><td>„hram" ne nađe „džamija" ako nema zajedničkih riječi</td><td>Semantički blizu → pronađe</td></tr>
              <tr><td>Pravopisne greške</td><td>Oslabi poklapanje</td><td>Često tolerantnije</td></tr>
              <tr><td>Infrastruktura</td><td>Python lista stringova</td><td>Model + Chroma</td></tr>
              <tr><td>Transparentnost</td><td>Vidite bodove po riječi</td><td>Teže objasniti „zašto ovaj chunk"</td></tr>
              <tr><td>Brzina na malom tekstu</td><td>Instant</td><td>Embed svih chunkova pri startu</td></tr>
            </tbody>
          </table></div>

          <div class="concept-box-dark">
            <p><strong>Primjer:</strong> Pitanje „Gdje je najstariji park?" — keyword možda ne spoji „najstariji" s „Sutjeska 1962",
            embedding može jer su u istom semantičkom klasteru „nacionalni parkovi".</p>
          </div>

          <p>Projekat dan6-rag svjesno koristi keyword da student vidi RAG <em>arhitekturu</em> bez magije embeddinga.</p>
        </section>

        <section id="teorija-halucinacije">
          <h2>Teorija — Halucinacije i grounding</h2>
          <p><strong>Halucinacija</strong> je kada LLM generiše uvjerljiv, ali netačan odgovor. RAG smanjuje rizik jer
          prompt sadrži izvorni tekst — model ima „sidro" u činjenicama.</p>

          <ul>
            <li><strong>Bez RAG:</strong> „Koliko turista godišnje posjeti Sutjesku?" → model može izmisliti broj</li>
            <li><strong>S RAG:</strong> Ako broj nije u odlomku, system prompt nalaže: „Reci da nema informacije"</li>
            <li><strong>I dalje moguće:</strong> Model pogrešno spoji dva odlomka ili ignorira kontekst</li>
          </ul>

          <div class="info-box warning">
            <div class="info-box-title">U produkciji</div>
            <p>Uvijek prikažite <strong>izvor</strong> (pronadeni_dijelovi u API odgovoru). Korisnik mora moći provjeriti citat.</p>
          </div>

          <h3>Tehnike smanjenja halucinacija</h3>
          <ol>
            <li>Strogi system prompt („SAMO iz konteksta")</li>
            <li>Niska temperatura (0.1–0.3)</li>
            <li>Top-k samo visokokvalitetni chunkovi</li>
            <li>Odbijanje odgovora kad nema retrieval rezultata</li>
            <li>Ljudska revizija za kritične odluke</li>
          </ol>
        </section>

        <section id="zakljucak-dan6">
          <h2>Zaključak teorije — Poglavlje 6</h2>
          <div class="table-wrapper"><table>
            <tbody>
              <tr><td>RAG</td><td>Pretraga → kontekst u prompt → LLM</td></tr>
              <tr><td>Danas u kodu</td><td>Keyword pretraga + bih_turizam.txt</td></tr>
              <tr><td>Teorija</td><td>Embeddings, cosine, Chroma :8000</td></tr>
              <tr><td>Aplikacija</td><td>dan6-rag na portu 8006</td></tr>
              <tr><td>Sljedeći korak</td><td><a href="dan7.html">Poglavlje 7</a> — embedding RAG</td></tr>
            </tbody>
          </table></div>
        </section>

        <section id="blok1">
          <h2>Blok 1 — Demo gotovog projekta</h2>
          <div class="step-card">
            <div class="step-header"><span class="step-number">1</span><h3>Pokretanje servera</h3></div>
            <pre><code class="language-bash">cd projekti\\dan6-rag
.\\venv\\Scripts\\Activate.ps1
uvicorn main:app --reload --port 8006</code></pre>
            <p>Otvorite <a href="http://localhost:8006">http://localhost:8006</a></p>
            <div class="checkpoint-box"><strong>Checkpoint:</strong> UI učitava, <code>/api/info</code> vraća broj dijelova dokumenta.</div>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">2</span><h3>Test pretrage bez LLM</h3></div>
            <pre><code class="language-bash">curl "http://localhost:8006/api/pretraga?q=Sutjeska"</code></pre>
            <p>Ili: <code>python cli/chat.py --pretraga "Stari Most"</code></p>
          </div>
          <div class="step-card">
            <div class="step-header"><span class="step-number">3</span><h3>Puni RAG</h3></div>
            <pre><code class="language-bash">python cli/chat.py --poruka "Šta je Hutovo Blato?"</code></pre>
            <p>U browseru pošaljite pitanje i provjerite panel s pronađenim odlomcima.</p>
          </div>
        </section>

        <section id="blok2">
          <h2>Blok 2 — Razumijevanje strukture projekta</h2>
          <p>Detaljni koraci u <a href="../projekti/dan6-rag/uputstvo.html">uputstvo.html</a>. Sažetak fajlova:</p>
          <pre><code class="language-bash">projekti/dan6-rag/
├── main.py          # FastAPI, RAG tok, /api/chat
├── pretraga.py      # Keyword bodovanje
├── dokument.py      # Učitavanje bih_turizam.txt, chunking
├── cli/chat.py      # CLI --pretraga / --poruka
├── static/index.html
├── requirements.txt
└── .env</code></pre>

          <div class="ascii-diagram">
            ARHITEKTURA dan6-rag (port 8006)

            ┌─────────────┐     ┌─────────────┐
            │ Web UI      │     │ cli/chat.py │
            └──────┬──────┘     └──────┬──────┘
                   │ HTTP              │ import
                   ▼                   ▼
            ┌────────────────────────────────────┐
            │ main.py — FastAPI                    │
            │ GET /api/info, /api/pretraga         │
            │ POST /api/chat → pitaj_rag()         │
            └──────────┬───────────────────────────┘
                       │
         ┌─────────────┼─────────────┐
         ▼             ▼             ▼
    pretraga.py   dokument.py   DeepSeek/Ollama
    (bodovi)      (DIJELOVI)     (generation)
          </div>
        </section>

        <section id="blok3">
          <h2>Blok 3 — Gradnja korak po korak</h2>

          <div class="step-card">
            <div class="step-header"><span class="step-number">1</span><h3>dokument.py — učitaj i podijeli</h3></div>
            <p>Putanja do <code>podaci/bih_turizam.txt</code>, split na paragrafe, preskoči NAPOMENU i kratke blokove.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">2</span><h3>pretraga.py — keyword scoring</h3></div>
            <p>Funkcije <code>ocisti_rijeci</code>, <code>izracunaj_bod</code>, <code>pronadi_relevantne</code> — vidi <a href="#kod-objasnjenja">kod</a>.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">3</span><h3>main.py — pitaj_rag</h3></div>
            <p>Spoji top-k odlomke u KONTEKST, jedan LLM poziv, vrati odgovor + pronadeni_dijelovi.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">4</span><h3>System prompt</h3></div>
            <p>Ključ za smanjenje halucinacija — model mora reći ako odgovor nije u kontekstu.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">5</span><h3>Frontend</h3></div>
            <p>Prikažite bodove i skraćeni tekst odlomaka — korisnik vidi zašto je AI tako odgovorio.</p>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">6</span><h3>Virtualno okruzenje</h3></div>
            <pre><code class="language-bash">python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt</code></pre>
            <div class="expected-output"><pre>Successfully installed fastapi uvicorn openai python-dotenv ...</pre></div>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">7</span><h3>.env konfiguracija</h3></div>
            <pre><code class="language-bash">LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=sk-...
# ili:
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:1b
APP_PORT=8006</code></pre>
          </div>

          <div class="step-card">
            <div class="step-header"><span class="step-number">8</span><h3>Test checklist</h3></div>
            <ul>
              <li><code>/api/info</code> — broj_dijelova &gt; 0</li>
              <li><code>/api/pretraga?q=Sutjeska</code> — bod &gt; 0</li>
              <li><code>/api/chat</code> — odgovor na bosanskom, pronadeni_dijelovi nisu prazni</li>
              <li>Pitanje izvan dokumenta — odgovor o nedostatku informacije</li>
              <li>Swagger <code>/docs</code> radi</li>
            </ul>
          </div>

          <div class="info-box tip">
            <div class="info-box-title">Puni vodic</div>
            <p>Svaki korak s ekranima i objasnjenjem:
            <a href="../projekti/dan6-rag/uputstvo.html">projekti/dan6-rag/uputstvo.html</a></p>
          </div>

          <div class="checkpoint-box"><strong>Checkpoint:</strong> Pitanje izvan dokumenta ('Koliko stanovnika ima Pariz?')
          mora dati odgovor da informacija nije u dokumentu — ne izmisljen broj.</div>
        </section>

        <section id="blok4">
          <h2>Blok 4 — Vježbe u učionici</h2>
          <div class="exercise-box"><h4>4.1 — Samo retrieval</h4>
          <p>Koristite <code>/api/pretraga</code> za 5 različitih upita. Zapišite bodove i koji odlomak pobjeđuje.</p></div>
          <div class="exercise-box"><h4>4.2 — Pitanje bez pogodaka</h4>
          <p>Postavite pitanje s riječima koje nisu u dokumentu. Šta vraća API prije LLM-a?</p></div>
          <div class="exercise-box"><h4>4.3 — Temperatura</h4>
          <p>Isto pitanje s temp 0.1 i 1.0 — da li se mijenja vjernost činjenicama?</p></div>
          <div class="exercise-box"><h4>4.4 — Chroma heartbeat</h4>
          <p>Pokrenite Chroma Docker i <code>curl http://localhost:8000/api/v1/heartbeat</code>.</p></div>
          {_practice_questions_extended()}
        </section>

        <section id="blok5">
          <h2>Blok 5 — Diskusija i priprema za Poglavlje 7</h2>
          <ul>
            <li>Šta bi se promijenilo da umjesto bodova koristimo cosine na embeddingima?</li>
            <li>Koji interni dokumenti na vašem fakultetu ili u firmi bi bili kandidati za RAG?</li>
            <li>Kako biste evaluirali kvalitet odgovora (15 test pitanja s očekivanim citatom)?</li>
          </ul>
          <div class="info-box tip">
            <div class="info-box-title">Poglavlje 7 preview</div>
            <p>Embedding model, Chroma kolekcija, možda hibrid keyword + semantic. Isti port 8006 ili novi projekat — prema kurikulumu.</p>
          </div>
        </section>

        <section id="kod-objasnjenja">
          <h2>Kod — objašnjenja</h2>

          <h3>pretraga.py — keyword retrieval</h3>
          <p>Bez ML biblioteka: set riječi iz pitanja ∩ set riječi iz odlomka = bod. Stop-riječi se filtriraju.</p>
          {embed_code("projekti/dan6-rag/pretraga.py")}

          <h3>main.py — RAG orchestration</h3>
          <p>Učitava dijelove pri startu, <code>pitaj_rag</code> spaja retrieval i generation, API izlaže pretragu i chat.</p>
          {embed_code("projekti/dan6-rag/main.py")}

          <h3>Ključne funkcije</h3>
          <div class="table-wrapper"><table>
            <thead><tr><th>Funkcija</th><th>Fajl</th><th>Uloga</th></tr></thead>
            <tbody>
              <tr><td><code>podijeli_na_dijelove</code></td><td>dokument.py</td><td>Chunking po paragrafu</td></tr>
              <tr><td><code>pronadi_relevantne</code></td><td>pretraga.py</td><td>Top-k po bodovima</td></tr>
              <tr><td><code>pitaj_rag</code></td><td>main.py</td><td>Kontekst + LLM</td></tr>
              <tr><td><code>get_llm_client</code></td><td>main.py</td><td>DeepSeek ili Ollama</td></tr>
            </tbody>
          </table></div>

          <h3>dokument.py — ucitavanje i chunking</h3>
          <p>Putanja do <code>podaci/bih_turizam.txt</code> relativno na repo root; chunking preskace NAPOMENU i kratke blokove.</p>
          {embed_code("projekti/dan6-rag/dokument.py")}

          <h3>static/index.html — RAG UI</h3>
          <p>Dva dugmeta: samo pretraga (bez tokena LLM) i puni RAG. Prikaz bodova i skracenog teksta chunkova.</p>
          {embed_code("projekti/dan6-rag/static/index.html", "html")}
        </section>

        {_main_py_walkthrough()}
        {_pretraga_walkthrough()}
        {_api_reference()}
        {_cli_reference()}

        <section id="chroma-python-test">
          <h2>Chroma Python test (opciono — samo notebook)</h2>
          <div class="info-box warning">
            <div class="info-box-title">pip install chromadb</div>
            <p>Paket <code>chromadb</code> nije u <code>requirements.txt</code> projekta dan6-rag.
            Instalirajte ga samo u venv-u za eksperiment:</p>
            <pre><code class="language-bash">pip install chromadb</code></pre>
          </div>
          <pre><code class="language-python">import chromadb

# Chroma mora biti pokrenuta: docker compose up -d u docker/chroma
client = chromadb.HttpClient(host="localhost", port=8000)
print(client.heartbeat())

# Jednostavna kolekcija (bez pravih embeddinga — Chroma koristi default)
col = client.get_or_create_collection("test_obuka")
col.add(
    documents=["Nacionalni park Sutjeska je u BiH.", "Stari Most je u Mostaru."],
    ids=["sutjeska", "mostar"],
)
rez = col.query(query_texts=["Gdje je most?"], n_results=1)
print(rez)</code></pre>
        </section>

        <section id="troubleshooting">
          <h2>Troubleshooting</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Problem</th><th>Uzrok</th><th>Rješenje</th></tr></thead>
            <tbody>
              {_troubleshooting_rows()}
            </tbody>
          </table></div>
        </section>

        <section id="vjezbe">
          <h2>Zadaci za kod kuće</h2>
          <div class="exercise-box"><h4>1 — Promijeni TOP_K</h4>
          <p>Postavite <code>TOP_K = 3</code> u main.py. Kako se mijenja odgovor za „nacionalni parkovi"?</p>
          <p><strong>Rješenje:</strong> Treći odlomak (npr. Hutovo Blato) ulazi u kontekst — odgovor može biti opširniji.</p></div>
          <div class="exercise-box"><h4>2 — Nova stop-riječ</h4>
          <p>Dodajte „turizam" u <code>STOP_RIJECI</code>. Testirajte pretragu — bodovi padaju jer je riječ česta u dokumentu.</p>
          <p><strong>Rješenje:</strong> Manje lažnih pogodaka na generičke riječi; možda i manje relevantnih.</p></div>
          <div class="exercise-box"><h4>3 — Dijagram RAG-a</h4>
          <p>Nacrtajte offline + online fazu na papiru bez gledanja u materijale.</p>
          <p><strong>Rješenje:</strong> Indeksiranje lijevo, upit korisnika → retrieval → prompt → LLM desno.</p></div>
          <div class="exercise-box"><h4>4 — Evaluacija 10 pitanja</h4>
          <p>Napišite 10 pitanja s očekivanim odlomkom iz bih_turizam.txt. Koliko puta keyword RAG pogodi top-1?</p>
          <p><strong>Rješenje:</strong> Tipično 7–9/10 za direktna pitanja; meta-pitanja i sinonimi padaju — argument za Poglavlje 7.</p></div>
          <div class="exercise-box"><h4>5 — Chroma kolekcija</h4>
          <p>Pokrenite Docker Chroma i dodajte 3 rečenice iz dokumenta u test kolekciju (notebook gore).</p>
          <p><strong>Rješenje:</strong> <code>query_texts</code> vraća najbliži dokument po smislu — usporedite s keyword bodovima.</p></div>
        </section>

        <section id="pojmovnik">
          <h2>Pojmovnik</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Pojam</th><th>Objašnjenje</th></tr></thead>
            <tbody>
              {_pojmovnik_rows()}
            </tbody>
          </table></div>
        </section>

        <section id="mapa-projekta">
          <h2>Mapa projekta dan6-rag</h2>
          <div class="table-wrapper"><table>
            <thead><tr><th>Endpoint</th><th>Metoda</th><th>Opis</th></tr></thead>
            <tbody>
              <tr><td><code>/</code></td><td>GET</td><td>Web UI</td></tr>
              <tr><td><code>/api/info</code></td><td>GET</td><td>Meta o dokumentu i broju dijelova</td></tr>
              <tr><td><code>/api/pretraga</code></td><td>GET</td><td>Samo retrieval (query param q)</td></tr>
              <tr><td><code>/api/chat</code></td><td>POST</td><td>Puni RAG — odgovor + pronadeni_dijelovi</td></tr>
            </tbody>
          </table></div>
        </section>

        {_extended_faq()}

        {_chunk_catalog()}
        {_institutional_rag()}
        {_rag_evaluation()}
        {_rag_vs_alternatives()}
        {_docker_ports_reference()}
        {_deep_theory_supplement()}
        {_bih_turizam_deep_dive()}
        {_frontend_notes()}
        {_ollama_rag_notes()}
        {_dan5_to_dan6_bridge()}
        {_security_and_compliance()}
        {_glossary_extended()}
        {_predavac_checklist()}

        <section id="sažetak">
          <h2>Sažetak dana</h2>
          <div class="table-wrapper"><table>
            <tbody>
              <tr><td>Projekt</td><td><code>dan6-rag</code> port <strong>8006</strong></td></tr>
              <tr><td>Dokument</td><td><code>podaci/bih_turizam.txt</code></td></tr>
              <tr><td>Retrieval danas</td><td>Keyword bodovi (pretraga.py)</td></tr>
              <tr><td>Teorija</td><td>Embeddings, cosine, Chroma :8000</td></tr>
              <tr><td>Sljedeće poglavlje</td><td><a href="dan7.html">Poglavlje 7 — napredniji RAG</a></td></tr>
            </tbody>
          </table></div>
        </section>
"""
    out = ROOT / "dan6.html"
    out.write_text(shell(body), encoding="utf-8")
    lines = len(out.read_text(encoding="utf-8").splitlines())
    print(f"Wrote {out} ({lines} lines)")


if __name__ == "__main__":
    main()
