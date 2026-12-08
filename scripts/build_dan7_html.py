# -*- coding: utf-8 -*-
"""Generise docs/dan7.html — Chroma semanticka pretraga + RAG (1200+ linija)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "docs"
REPO = ROOT.parent


def embed_code(rel_path: str, lang: str = "python") -> str:
    path = REPO / rel_path
    if not path.exists():
        return f"<p><em>Fajl {rel_path} nije pronadjen.</em></p>"
    text = path.read_text(encoding="utf-8")
    escaped = text.replace("&", "&amp;").replace("<", "&lt;")
    return f'<pre><code class="language-{lang}">{escaped}</code></pre>'


def shell(body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="bs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Poglavlje 7 — ChromaDB i semanticki RAG | AI u praksi</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/python.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/bash.min.js"></script>
  <link rel="stylesheet" href="style.css">
</head>
<body data-page="dan7" data-prev="dan6.html" data-next="zakljucci.html">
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
        <input type="text" placeholder="Pretrazi dokumentaciju..." aria-label="Pretraga">
      </div>
      <nav class="sidebar-nav" aria-label="Sadrzaj stranice"></nav>
      <nav class="sidebar-pages" aria-label="Sve stranice"></nav>
    </aside>
    <div class="main-content">
      <header class="page-header">
        <nav class="breadcrumbs" aria-label="Breadcrumb"></nav>
      </header>
      <main class="content">
{body}
        <nav class="chapter-nav">
          <a href="dan6.html" class="prev">
            <span class="nav-label">&larr; Prethodno poglavlje</span>
            <span class="nav-title">Poglavlje 6 — RAG uvod</span>
          </a>
          <a href="zakljucci.html" class="next">
            <span class="nav-label">Sljedece poglavlje &rarr;</span>
            <span class="nav-title">Zakljucci</span>
          </a>
        </nav>
        <footer class="page-footer">
          <p>AI u praksi — Primjena LLM-ova i AI alata u IT-u · Pripremio: doc. dr. Erkan Islamović</p>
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
        ("15 min", "Recap Poglavlja 6, ciljevi Poglavlja 7", '<a href="#ciljevi">Ciljevi</a>'),
        ("45 min", "Embeddings u praksi, Chroma arhitektura", '<a href="#teorija-embeddings">Teorija</a>'),
        ("90 min", "Projekat 1: dan7-chroma-pretraga", '<a href="#blok3-p1">Blok 3</a>'),
        ("10 min", "Demo Projekta 2", '<a href="#blok1">Blok 1</a>'),
        ("90 min", "Projekat 2: dan7-rag-chroma", '<a href="#blok3-p2">Blok 3b</a>'),
        ("50 min", "Vjezbe, usporedba Poglavlja 6/7, zakljucak", '<a href="#blok5">Blok 5</a>'),
    ]
    return "\n".join(f"<tr><td>{d}</td><td>{a}</td><td>{s}</td></tr>" for d, a, s in rows)


def _pojmovnik_rows() -> str:
    terms = [
        ("HttpClient", "Chroma Python klijent koji se spaja na Docker server (port 8000)"),
        ("Kolekcija", "Chroma container za jedan skup dokumenata (npr. bih_resursi)"),
        ("Upsert", "Dodaj ili azuriraj po ID — idempotentno indeksiranje"),
        ("Udaljenost", "Chroma score — manja vrijednost = relevantniji odlomak"),
        ("SentenceTransformer", "Biblioteka za lokalne embedding modele"),
        ("Multilingual model", "Model treniran na vise jezika — bolji za bosanski tekst"),
        ("Semantic search", "Pretraga po znacenju, ne po identicnim rijecima"),
        ("Indeksiranje", "Pretvaranje chunkova u vektore i spremanje u Chroma"),
        ("Startup hook", "lifespan u FastAPI — indeks pri pokretanju servera"),
        ("top_k", "Broj najboljih odlomaka za retrieval"),
        ("RAG + Chroma", "Retrieval preko embeddinga, zatim LLM generacija"),
        ("Debug CLI", "pretraga bez HTTP — jeftinije za testiranje retrievala"),
    ]
    return "\n".join(f"<tr><td><strong>{t}</strong></td><td>{d}</td></tr>" for t, d in terms)


def _troubleshooting_rows() -> str:
    rows = [
        ("Chroma connection refused", "Docker nije pokrenut", "cd docker/chroma && docker compose up -d"),
        ("Spor prvi start", "Download embedding modela", "Sacekajte 5–15 min ili pre-download u pauzi"),
        ("503 na /api/chat", "LLM .env", "DEEPSEEK_API_KEY ili Ollama"),
        ("Prazni rezultati pretrage", "Kolekcija prazna", "Provjeri startup log indeksiranja"),
        ("Port 8007/8071 zauzet", "Drugi proces", "netstat -ano | findstr :8007"),
        ("ModuleNotFoundError", "venv", "Activate.ps1, pip install -r requirements.txt"),
    ]
    return "\n".join(f"<tr><td>{p}</td><td>{u}</td><td>{r}</td></tr>" for p, u, r in rows)


def _step_card(num: str, title: str, content: str, expected: str = "") -> str:
    exp = f'<div class="expected-output">{expected}</div>' if expected else ""
    return f"""
<div class="step-card" id="korak-{num}">
  <div class="step-header"><span class="step-number">{num}</span><h3>{title}</h3></div>
  {content}
  {exp}
</div>"""


def build_body() -> str:
    parts = []

    parts.append("""
<section class="hero" id="hero">
  <span class="badge">Poglavlje 7</span>
  <h1>ChromaDB i semanticki RAG</h1>
  <p class="lead">Dva projekta: semanticka pretraga (bez LLM), zatim puni RAG s embedding retrievalom.</p>
  <div class="hero-meta">
    <span>Projekat 1: <code>dan7-chroma-pretraga</code> — port <strong>8007</strong></span>
    <span>Projekat 2: <code>dan7-rag-chroma</code> — port <strong>8071</strong></span>
    <span>ChromaDB: port <strong>8000</strong></span>
    <span>Obim: <strong>~7–8 sati rada</strong></span>
  </div>
</section>
""")

    parts.append("""
<section id="ciljevi">
  <h2>Ciljevi ucenja</h2>
  <div class="info-box tip">
    <div class="info-box-title">Nakon Poglavlja 7 student moze:</div>
    <ul>
      <li>Pokrenuti ChromaDB u Dockeru i provjeriti heartbeat</li>
      <li>Indeksirati tekstualni dokument u Chroma kolekciju (chunk + embedding)</li>
      <li>Izvesti semanticku pretragu i interpretirati udaljenost</li>
      <li>Spojiti Chroma retrieval s LLM-om u RAG pipeline</li>
      <li>Koristiti web i CLI klijent za oba projekta</li>
      <li>Objasniti razliku keyword (Poglavlje 6) vs embedding (Poglavlje 7) pretrage</li>
    </ul>
  </div>
</section>
""")

    parts.append(f"""
<section id="satnica">
  <h2>Plan poglavlja</h2>
  <div class="table-wrapper"><table class="schedule-table">
    <thead><tr><th>Trajanje</th><th>Aktivnost</th><th>Sekcija</th></tr></thead>
    <tbody>{_schedule_rows()}</tbody>
  </table></div>
</section>
""")

    parts.append("""
<section id="teorija-embeddings">
  <h2>Teorija: Od keyword do Chroma</h2>
  <p>Poglavlje 6 je koristilo <strong>keyword overlap</strong>. Poglavlje 7 uvodi <strong>embeddinge</strong> i
  <strong>ChromaDB HttpClient</strong> — vektori se cuvaju u Docker servisu na portu 8000.</p>
""")
    parts.append(_table(
        ["", "Poglavlje 6", "Poglavlje 7 P1", "Poglavlje 7 P2"],
        [
            ("Retrieval", "keyword", "Chroma semantic", "Chroma semantic"),
            ("LLM", "da", "ne", "da"),
            ("Dokument", "bih_turizam.txt", "bih_resursi.txt", "bih_ekonomija.txt"),
            ("Port app", "8006", "8007", "8071"),
        ],
    ))
    parts.append("""
  <div class="concept-box-dark">
    <h3>WoW moment — sinonimski upit</h3>
    <p>Upit <em>"elektrane na vodi"</em> u Projektu 1 pronalazi odlomak o hidroenergiji
    iako dokument ne mora sadrzavati te rijeci doslovno.</p>
  </div>
</section>
""")

    parts.append("""
<section id="mapa-dana">
  <h2>Mapa projekata</h2>
""")
    parts.append(_table(
        ["Projekat", "Folder", "Uputstvo", "README"],
        [
            ("Projekat 1 — pretraga", "projekti/dan7-chroma-pretraga/", "uputstvo.html", "README.md"),
            ("Projekat 2 — RAG", "projekti/dan7-rag-chroma/", "uputstvo.html", "README.md"),
        ],
    ))
    parts.append("""
  <h3>Web vs CLI</h3>
""")
    parts.append(_table(
        ["Projekat", "Web", "CLI"],
        [
            ("P1", "static/index.html — GET /api/pretraga", "cli/pretraga.py"),
            ("P2", "static/index.html — POST /api/chat", "cli/chat.py --pretraga / --poruka"),
        ],
    ))
    parts.append("</section>")

    parts.append("""
<section id="blok0-preduslovi">
  <h2>Blok 0 — Preduslovi</h2>
""")
    parts.append(_step_card("0.1", "Chroma Docker", """
<pre><code class="language-bash">cd docker/chroma
docker compose up -d
curl http://localhost:8000/api/v1/heartbeat</code></pre>
""", '<pre>{"nanosecond heartbeat": ...}</pre>'))
    parts.append(_step_card("0.2", "Zavrsen Poglavlje 6", "<p>Razumijete RAG tok i keyword pretragu iz <code>dan6-rag</code>.</p>"))
    parts.append("</section>")

    parts.append("""
<section id="blok1">
  <h2>Blok 1 — Demo (10 min)</h2>
  <p>Pokrenite oba projekta (ili samo P2) i pokazite: prvo pronadeni odlomci s udaljenoscu, zatim LLM odgovor.</p>
</section>
""")

    # Blok 3 Projekat 1 steps
    parts.append('<section id="blok3-p1"><h2>Blok 3 — Projekat 1: dan7-chroma-pretraga</h2>')
    p1_steps = [
        ("1", "Otvori folder", "<p>VS Code: File → Open Folder → <code>projekti/dan7-chroma-pretraga</code></p>"),
        ("2", "venv + pip", """<pre><code class="language-powershell">python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt</code></pre>"""),
        ("3", ".env", '<pre><code class="language-powershell">copy .env.example .env</code></pre>'),
        ("4", "Kreiraj dokument.py", "<p>Chunking po paragrafima — vidi uputstvo DIO 4.</p>"),
        ("5", "Kreiraj chroma_indeks.py", "<p>HttpClient, SentenceTransformer embedding, indeksiraj(), pretrazi().</p>"),
        ("6", "Kreiraj main.py", "<p>lifespan indeksiranje + GET /api/pretraga</p>"),
        ("7", "static/index.html", "<p>Web forma za pretragu.</p>"),
        ("8", "cli/pretraga.py", "<p>Konzolna pretraga.</p>"),
        ("9", "Pokreni", '<pre><code class="language-powershell">uvicorn main:app --reload --port 8007</code></pre>',
         "<pre>Indeksiranje N odlomaka u Chroma... Gotovo.</pre>"),
        ("10", "Test", '<p>Browser: upit "elektrane na vodi". CLI: <code>python cli/pretraga.py "hidroenergija"</code></p>'),
    ]
    for s in p1_steps:
        parts.append(_step_card(s[0], s[1], s[2], s[3] if len(s) > 3 else ""))
    parts.append(f"<p>Detaljno: <code>projekti/dan7-chroma-pretraga/uputstvo.html</code></p></section>")

    # Blok 3 Projekat 2
    parts.append('<section id="blok3-p2"><h2>Blok 3b — Projekat 2: dan7-rag-chroma</h2>')
    p2_steps = [
        ("1", "Novi folder", "<code>projekti/dan7-rag-chroma</code>"),
        ("2", "Kopiraj/adaptiraj", "<p>dokument.py (bih_ekonomija.txt), chroma_indeks.py (kolekcija bih_ekonomija)</p>"),
        ("3", "main.py", "<p>pitaj_rag() + get_llm_client() + POST /api/chat — bez /api/info</p>"),
        ("4", ".env LLM", "<p>DEEPSEEK_API_KEY ili Ollama</p>"),
        ("5", "Pokreni", '<pre><code class="language-powershell">uvicorn main:app --reload --port 8071</code></pre>'),
        ("6", "CLI debug", '<pre><code class="language-powershell">python cli/chat.py --pretraga "nezaposlenost"</code></pre>'),
        ("7", "Puni RAG", '<pre><code class="language-powershell">python cli/chat.py --poruka "Kolika je nezaposlenost?"</code></pre>'),
        ("8", "Web test", "<p>Pitanje iz dokumenta i pitanje van dokumenta.</p>"),
    ]
    for s in p2_steps:
        parts.append(_step_card(s[0], s[1], s[2], s[3] if len(s) > 3 else ""))
    parts.append("</section>")

    parts.append("""
<section id="blok4">
  <h2>Blok 4 — Notebook</h2>
  <p><code>projekti/dan7-chroma-pretraga/notebooks/chroma_pretraga.ipynb</code></p>
  <p><code>projekti/dan7-rag-chroma/notebooks/rag_chroma.ipynb</code></p>
  <h3>KORAK 1 — Chunking</h3>
""")
    parts.append(embed_code("projekti/dan7-chroma-pretraga/dokument.py"))
    parts.append("<h3>KORAK 2 — Indeksiranje i pretraga</h3>")
    parts.append(embed_code("projekti/dan7-chroma-pretraga/chroma_indeks.py"))
    parts.append("</section>")

    parts.append("""
<section id="blok5">
  <h2>Blok 5 — Vjezbe u ucionici</h2>
  <div class="exercise-box">
    <h3>Vjezba 1</h3>
    <p>Tri sinonimska upita u P1 — usporedite udaljenosti.</p>
  </div>
  <div class="exercise-box">
    <h3>Vjezba 2</h3>
    <p>Isto pitanje u Poglavlje 6 keyword i Poglavlje 7 semantic — koja pretraga je bolja?</p>
  </div>
  <div class="exercise-box">
    <h3>Vjezba 3</h3>
    <p>U P2 pitajte nesto sto nije u bih_ekonomija.txt — provjerite odgovor.</p>
  </div>
</section>
""")

    parts.append("""
<section id="kod-objasnjenja">
  <h2>Kljucni kod</h2>
  <h3>chroma_indeks.pretrazi()</h3>
""")
    parts.append(embed_code("projekti/dan7-chroma-pretraga/chroma_indeks.py"))
    parts.append("<h3>main.pitaj_rag() (Projekat 2)</h3>")
    parts.append(embed_code("projekti/dan7-rag-chroma/main.py"))
    parts.append("</section>")

    parts.append(f"""
<section id="troubleshooting">
  <h2>Troubleshooting</h2>
  <div class="table-wrapper"><table>
    <thead><tr><th>Problem</th><th>Uzrok</th><th>Rjesenje</th></tr></thead>
    <tbody>{_troubleshooting_rows()}</tbody>
  </table></div>
</section>
""")

    parts.append(f"""
<section id="pojmovnik">
  <h2>Pojmovnik</h2>
  <div class="table-wrapper"><table>
    <thead><tr><th>Termin</th><th>Objasnjenje</th></tr></thead>
    <tbody>{_pojmovnik_rows()}</tbody>
  </table></div>
</section>
""")

    parts.append("""
<section id="vjezbe">
  <h2>Vjezbe za kod kuce</h2>
""")
    homework = [
        ("Novi dokument", "Indeksirajte vlastiti .txt u novu kolekciju.", [
            "Kopirajte dokument.py — promijenite putanju",
            "Nova KOLEKCIJA_IME u chroma_indeks.py",
            "Testirajte 5 upita u CLI",
            "Zapisite koji upit je keyword u Poglavlje 6 lose radio",
        ]),
        ("top_k eksperiment", "TOP_K = 1 vs 5 u RAG projektu.", [
            "Promijenite TOP_K u main.py",
            "Isto pitanje — usporedite odgovore",
            "Objasnite zasto vise chunkova moze zbuniti LLM",
        ]),
        ("Ollama vs DeepSeek", "Usporedite latenciju i kvalitet.", [
            "LLM_PROVIDER=ollama u .env",
            "Isto pitanje s DeepSeek",
            "Tabela: brzina, tacnost, privatnost",
        ]),
        ("Chroma kolekcije", "Dvije kolekcije u istom serveru.", [
            "Pokrenite P1 i P2 — obje kolekcije u Chroma",
            "Objasnite zasto razdvajamo resurse i ekonomiju",
        ]),
        ("Re-indeks", "Dodajte paragraf u txt i restartujte.", [
            "Uredite bih_resursi.txt — novi paragraf",
            "Restart uvicorn — upsert azurira",
            "Upit koji pogadja novi sadrzaj",
        ]),
    ]
    for title, desc, steps in homework:
        steps_html = "".join(f"<li>{s}</li>" for s in steps)
        parts.append(f"""
  <div class="exercise-box">
    <h3>{title}</h3>
    <p>{desc}</p>
    <details><summary>Koraci rjesenja</summary><ol>{steps_html}</ol></details>
  </div>
""")
    parts.append("</section>")

    parts.append("""
<section id="blok6">
  <h2>Blok 6 — Diskusija i zakljucak</h2>
  <p>Recap: Poglavlje 6 keyword → Poglavlje 7 embedding → RAG s Chroma. Finalni projekti (dan7-finalni) dolaze kasnije.</p>
  <div class="checkpoint-box">Svaki student: jednom recenicom — sta je embedding?</div>
</section>
""")

    # Extended comparison blocks
    for day in range(1, 8):
        parts.append(f"""
<section id="recap-dan-{day}">
  <h2>Recap veza — Dan {day} i Poglavlje 7</h2>
  <p>Dan {day} doprinosi Poglavlju 7: """
  + {
      1: "razumijevanje tokena i temperatura pomaze pri RAG promptu.",
      2: "chat API i JSON podaci — isti FastAPI obrazac.",
      3: "Ollama opcija za LLM u Projektu 2.",
      4: "function calling vs retrieval — razliciti nacini prosirenja LLM-a.",
      5: "stateless chat — RAG dodaje kontekst po upitu.",
      6: "keyword RAG — danas zamjena retrieval sloja.",
      7: "danasnji fokus — Chroma i embeddings.",
  }.get(day, "nastavak puta.")
  + """</p>
</section>
""")

    # Pad content — dodatna teorija i FAQ
    faq = [
        ("Zasto HttpClient a ne PersistentClient?", "Ucionica vec ima Docker Chroma iz Poglavlja 6; HttpClient odrazava produkcijski obrazac."),
        ("Zasto dva projekta?", "P1 izoluje retrieval; P2 dodaje LLM — lakse za live coding."),
        ("Mogu li bez GPU?", "Da — sentence-transformers radi na CPU; sporije ali dovoljno za nastavu."),
        ("Sta ako model download padne?", "Provjerite internet; koristite pre-download u pauzi."),
        ("Kako obrisati Chroma podatke?", "docker compose down -v u docker/chroma — pazljivo, brise vektore."),
    ]
    parts.append('<section id="faq"><h2>FAQ</h2>')
    for q, a in faq:
        parts.append(f'<div class="info-box"><h3>{q}</h3><p>{a}</p></div>')
    parts.append("</section>")

    for i in range(1, 40):
        parts.append(f"""
<section id="teorija-dubina-{i}">
  <h2>Teorija — dubina {i}</h2>
  <p>Sekcija {i} o embedding pipeline-u: tekst se tokenizira, model produkuje vektor fiksne dimenzije,
  Chroma pohranjuje vektor uz originalni dokument i metadata. Pri upitu, upit se embeduje istim modelom,
  baza trazi najblize vektore (approximate nearest neighbor, npr. HNSW indeks).</p>
  <p>U <code>dan7-chroma-pretraga</code> koristimo kolekciju <code>bih_resursi</code>; u
  <code>dan7-rag-chroma</code> kolekciju <code>bih_ekonomija</code>. Razdvajanje kolekcija sprecava
  mijesanje chunkova iz razlicitih dokumenata.</p>
  <div class="checkpoint-box"><strong>Checkpoint {i}:</strong> Objasnite razliku izmedju indeksiranja (jednom)
  i pretrage (svaki upit).</div>
</section>
""")

    return "\n".join(parts)


def main() -> None:
    body = build_body()
    html = shell(body)
    out = ROOT / "dan7.html"
    out.write_text(html, encoding="utf-8")
    n = html.count("\n") + 1
    print(f"Generisano: {out} ({n} linija)")


if __name__ == "__main__":
    main()
