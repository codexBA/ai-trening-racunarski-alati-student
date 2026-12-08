# -*- coding: utf-8 -*-
"""Generise projekti/dan7-chroma-pretraga/uputstvo.html — semanticka pretraga (1500+ linija)."""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROJECT = REPO / "projekti" / "dan7-chroma-pretraga"
OUTPUT = PROJECT / "uputstvo.html"
MIN_LINES = 1500

# Uvoz helpera iz dan6 skripte (isti CSS i line-by-line format)
sys.path.insert(0, str(REPO / "scripts"))
from build_dan6_uputstvo import (  # noqa: E402
    EXTRA_CSS,
    checkpoint,
    concept,
    docker_step,
    govori,
    line_by_line_file,
    load_base_css,
    pre_block,
    read_src,
    table,
    tip,
    warning,
)

PROJECT_READ = lambda rel: (PROJECT / rel).read_text(encoding="utf-8") if (PROJECT / rel).exists() else ""


def read_src_p1(rel: str) -> str:
    path = PROJECT / rel
    if not path.exists():
        return f"# Fajl {rel} nije pronadjen"
    return path.read_text(encoding="utf-8")


# Patch read_src for line_by_line — monkeypatch via wrapper
def _patch_read():
    import build_dan6_uputstvo as m

    m.PROJECT = PROJECT
    m.read_src = read_src_p1


def dio0() -> str:
    return """
<h2 id="dio-0">DIO 0 — Kako koristiti ovo uputstvo</h2>

<div class="alert-info">
<strong>Za koga je ovaj vodic?</strong>
<p>Ovo uputstvo pokriva <strong>Poglavlje 7 — Projekat 1: Chroma semanticka pretraga</strong>
(<code>projekti/dan7-chroma-pretraga/</code>). Namijenjeno je predavacima (live coding u ucionici)
i studentima (samostalno ucenje, linija-po-linija kroz kod).</p>
</div>

<div class="step">
<span class="step-num">1</span><h3>Predavaci — kako voditi sesiju</h3>
<ul>
<li>Provjerite <strong>Chroma Docker</strong> prije sata (DIO 2).</li>
<li>Procitajte naglas blokove <code>govori-predavac</code>.</li>
<li><strong>DIO 4</strong> — zajednicko pisanje koda (60–90 min).</li>
<li>Wow moment: upit <em>"elektrane na vodi"</em> bez rijeci "hidro" u dokumentu.</li>
</ul>
</div>

<div class="step">
<span class="step-num">2</span><h3>Studenti — kako uciti</h3>
<ul>
<li>Kurikulum: <a href="../../docs/dan7.html">docs/dan7.html</a></li>
<li>Preduslov: zavrsen <a href="../dan6-rag/uputstvo.html">Poglavlje 6 RAG</a> (keyword)</li>
<li>Drzite IDE otvoren paralelno s HTML vodicem.</li>
</ul>
</div>

<div class="warning">
<strong>Bez LLM-a u ovom projektu:</strong>
<p>Projekat 1 namjerno <em>ne</em> poziva DeepSeek/Ollama. Fokus je na vektorizaciji i pretrazi.
Projekat 2 (<code>dan7-rag-chroma</code>) dodaje LLM.</p>
</div>

<p><strong>Povezani materijali:</strong></p>
<ul>
<li><a href="../../docs/dan7.html">docs/dan7.html</a> — kurikulum Poglavlja 7</li>
<li><a href="../dan6-rag/uputstvo.html">dan6-rag/uputstvo.html</a> — keyword RAG</li>
<li><a href="../dan7-rag-chroma/uputstvo.html">dan7-rag-chroma/uputstvo.html</a> — Projekat 2</li>
</ul>
"""


def dio1() -> str:
    parts = ['<h2 id="dio-1">DIO 1 — Teorija: Od keyword do semantike</h2>']

    parts.append(govori(
        "U Poglavlju 6 ste pretrazivali dokument po <strong>istim rijecima</strong>. Danas ucimo "
        "<strong>semanticku pretragu</strong>: racunar pretvara tekst u brojeve (embedding), "
        "a ChromaDB trazi odlomke sa slicnim znacenjem — cak i kad rijeci nisu iste."
    ))

    parts.append(concept(
        "Analogija: mapa umjesto indeksa knjige",
        "Keyword pretraga je kao traziti rijec 'hidro' u kazalu. Semanticka pretraga je kao "
        "traziti mjesta na mapi blizu rijeke — pronadjete i 'Neretvu', i 'hidroelektranu', "
        "i 'vodeni potencijal'."
    ))

    parts.append(table(
        ["Aspekt", "Poglavlje 6 (keyword)", "Poglavlje 7 Projekat 1 (Chroma)"],
        [
            ["Dokument", "bih_turizam.txt", "bih_resursi.txt"],
            ["Indeks", "lista stringova u RAM-u", "vektori u ChromaDB"],
            ["Upit", "zajednicke rijeci", "embedding upita vs chunkova"],
            ["Skor", "bod (broj match rijeci)", "udaljenost (manja = slicnije)"],
            ["LLM", "da (RAG)", "ne — samo pretraga"],
            ["Port", "8006", "8007"],
        ],
        "comparison-table",
    ))

    parts.append("""
<h3>Dijagram — tok Projekta 1</h3>
<div class="ascii-box">
  STARTUP (jednom):
  bih_resursi.txt --> dokument.py (chunkovi) --> chroma_indeks.indeksiraj()
                                                      |
                                                      v
                                              Chroma kolekcija "bih_resursi"
                                              (svaki chunk = vektor)

  SVAKI UPIT:
  Korisnik: "elektrane na vodi" --> embedding upita --> Chroma.query()
                                                              |
                                                              v
                                              top 3 najbliza chunka + udaljenost
</div>
""")

    parts.append(govori(
        "Pratite dijagram: indeksiranje se desava pri pokretanju servera. "
        "Svaki novi upit samo trazi u vec spremljenim vektorima — brzo je."
    ))

    parts.append(checkpoint(
        "Zasto multilingual embedding model za bosanski tekst?",
        "Default engleski model lose hvata cczszd i sinonime na bs."
    ))

    theory = [
        ("Embedding", "Tekst postaje niz brojeva (npr. 384 dimenzije). Slican smisao = bliski vektori."),
        ("Udaljenost", "Chroma vraca distance; manja vrijednost = relevantniji odlomak (ovisno o metriki)."),
        ("Chunking", "Isti paragraf-split kao Poglavlje 6 — jednostavno i dovoljno za demo."),
        ("top_k", "Koliko odlomaka vracamo (default 3)."),
        ("HttpClient", "Python aplikacija se spaja na Chroma server u Dockeru — port 8000."),
        ("Upsert", "Ponovno pokretanje ne duplira podatke — azurira po ID-u."),
    ]
    for title, body in theory:
        parts.append(f"<h4>{title}</h4><p>{body}</p>")

    return "\n".join(parts)


def dio2() -> str:
    parts = ['<h2 id="dio-2">DIO 2 — ChromaDB u Dockeru</h2>']

    parts.append(govori(
        "Prije nego otvorite Python, pokrenite Chroma server. Bez njega aplikacija "
        "vraca gresku 503 sa jasnom porukom."
    ))

    parts.append(docker_step(1, "Otvorite terminal u repou", """
<p>Putanja: <code>docker/chroma/</code></p>
"""))

    parts.append(docker_step(2, "Pokrenite Chroma", pre_block(
        "cd docker/chroma\ndocker compose up -d\ndocker compose ps", "bash"
    )))

    parts.append(docker_step(3, "Provjera heartbeat", pre_block(
        "curl http://localhost:8000/api/v1/heartbeat", "bash"
    )))

    parts.append(tip(
        "Prvi put Docker preuzima image — moze potrajati 2–5 min. "
        "Studenti neka pokrenu ovo u pauzi ili prije pocetka sata."
    ))

    parts.append(warning(
        "Port 8000 mora biti slobodan. Ako je zauzet, promijenite mapiranje u docker-compose "
        "i CHROMA_PORT u .env."
    ))

    parts.append("""
<h3>.env konfiguracija</h3>
<p>Kopirajte <code>.env.example</code> u <code>.env</code>:</p>
""")
    parts.append(pre_block(read_src_p1(".env.example"), "bash"))

    parts.append(checkpoint(
        "Sta vraca heartbeat ako Chroma radi?",
        "JSON sa statusom — npr. nanosecond timestamp."
    ))

    return "\n".join(parts)


def dio3() -> str:
    parts = ['<h2 id="dio-3">DIO 3 — Postavljanje projekta</h2>']

    parts.append("""
<div class="step">
<span class="step-num">1</span><h3>Struktura foldera</h3>
<pre><code>dan7-chroma-pretraga/
├── main.py
├── dokument.py
├── chroma_indeks.py
├── static/index.html
├── cli/pretraga.py
├── notebooks/chroma_pretraga.ipynb
├── requirements.txt
└── .env</code></pre>
</div>
""")

    parts.append(docker_step(1, "venv i paketi", pre_block(
        "cd projekti\\dan7-chroma-pretraga\n"
        "python -m venv venv\n"
        ".\\venv\\Scripts\\Activate.ps1\n"
        "pip install -r requirements.txt", "powershell"
    )))

    parts.append(warning(
        "pip install preuzima sentence-transformers model (~400 MB) pri prvom indeksiranju. "
        "Planirajte 5–15 min na sporijoj mrezi."
    ))

    parts.append(docker_step(2, "Pokretanje servera", pre_block(
        "uvicorn main:app --reload --port 8007", "powershell"
    )))

    parts.append(tip("Ocekivani log: 'Indeksiranje N odlomaka u Chroma... Gotovo.'"))

    parts.append(checkpoint(
        "Koji port koristi FastAPI, a koji Chroma?",
        "FastAPI 8007, Chroma 8000."
    ))

    return "\n".join(parts)


def dio4() -> str:
    parts = ['<h2 id="dio-4">DIO 4 — Kod linija po linija</h2>']

    parts.append(govori(
        "Sada prolazimo kroz svaki fajl projekta. Predavac kuca ili studenti prate "
        "i prekucavaju. Svaka linija ima objasnjenje ispod."
    ))

    files = [
        ("dokument.py", "dokument.py — ucitavanje i chunking"),
        ("chroma_indeks.py", "chroma_indeks.py — Chroma + embeddings"),
        ("main.py", "main.py — FastAPI i startup indeks"),
        ("static/index.html", "static/index.html — web klijent"),
        ("cli/pretraga.py", "cli/pretraga.py — CLI klijent"),
    ]
    for rel, title in files:
        parts.append(line_by_line_file(rel, title))

    return "\n".join(parts)


def dio5() -> str:
    parts = ['<h2 id="dio-5">DIO 5 — Eksperimenti</h2>']

    experiments = [
        ("Sinonimski upit", 'Probajte "elektrane na vodi", "hidroenergija", "vodenica". Usporedite udaljenosti.'),
        ("Promjena top_k", "U main.py promijenite TOP_K na 1 i 5. Koliko odlomaka vidite?"),
        ("Prazan rezultat", "Upit potpuno van teme — npr. recept za pizzu. Sta Chroma vrati?"),
        ("CLI vs Web", "Isti upit u browseru i <code>python cli/pretraga.py \"...\"</code>."),
        ("Usporedba Poglavlje 6", "Isti konceptualni upit u dan6-rag keyword — koja pretraga je bolja?"),
        ("Ponovni start", "Restartujte uvicorn — upsert ne duplira chunkove."),
    ]
    for i, (title, body) in enumerate(experiments, 1):
        parts.append(
            f'<div class="exp"><span class="exp-label">Eksperiment {i}</span>'
            f"<h3>{title}</h3><p>{body}</p></div>"
        )

    return "\n".join(parts)


def dio6() -> str:
    parts = ['<h2 id="dio-6">DIO 6 — Troubleshooting i most ka Projektu 2</h2>']

    parts.append(table(
        ["Simptom", "Uzrok", "Rjesenje"],
        [
            ["503 Chroma nije dostupan", "Docker nije pokrenut", "docker compose up -d u docker/chroma"],
            ["ModuleNotFoundError chromadb", "venv / pip", "Activate.ps1, pip install -r requirements.txt"],
            ["Spor prvi start", "Download embedding modela", "Sacekajte; pre-download u pauzi"],
            ["Connection refused :8000", "Chroma nije listen", "docker compose ps, logs"],
            ["Prazni rezultati", "Kolekcija prazna", "Provjeri startup log indeksiranja"],
        ],
        "comparison-table",
    ))

    parts.append(govori(
        "Cestitamo — razumijete semanticku pretragu. U Projektu 2 dodajemo LLM sloj: "
        "isti Chroma retrieval, ali odgovor generise AI — puni RAG kao Poglavlje 6."
    ))

    parts.append("""
<h3>Sljedeci korak</h3>
<ul class="checklist">
<li>Chroma radi na portu 8000</li>
<li>Pretraga vraca odlomke s udaljenoscu</li>
<li>Razumijem razliku keyword vs embedding</li>
<li>Spreman/na za <a href="../dan7-rag-chroma/uputstvo.html">dan7-rag-chroma</a></li>
</ul>
""")

    parts.append(checkpoint(
        "Sta dodaje Projekat 2 u odnosu na Projekat 1?",
        "LLM generacija odgovora (RAG) nad pronadenim chunkovima."
    ))

    return "\n".join(parts)


def build_html() -> str:
    _patch_read()
    css = load_base_css()
    body = "\n".join([dio0(), dio1(), dio2(), dio3(), dio4(), dio5(), dio6()])

    toc = """
<nav class="toc">
<h3>Sadrzaj</h3>
<ol>
<li><a href="#dio-0">DIO 0 — Kako koristiti uputstvo</a></li>
<li><a href="#dio-1">DIO 1 — Teorija</a></li>
<li><a href="#dio-2">DIO 2 — Chroma Docker</a></li>
<li><a href="#dio-3">DIO 3 — Postavljanje</a></li>
<li><a href="#dio-4">DIO 4 — Kod linija po linija</a></li>
<li><a href="#dio-5">DIO 5 — Eksperimenti</a></li>
<li><a href="#dio-6">DIO 6 — Troubleshooting</a></li>
</ol>
</nav>
"""

    return f"""<!DOCTYPE html>
<html lang="bs">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Uputstvo — Chroma pretraga | Poglavlje 7 Projekat 1</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
{css}
{EXTRA_CSS}
    </style>
</head>
<body>
    <nav class="top-nav">
        <a href="../../docs/index.html">AI u praksi Dokumentacija</a>
        <span class="sep">&rsaquo;</span>
        <a href="../../docs/dan7.html">Poglavlje 7</a>
        <span class="sep">&rsaquo;</span>
        <span style="color: var(--text-dim);">Chroma pretraga</span>
        <span class="sep">&rsaquo;</span>
        <a href="../dan7-rag-chroma/uputstvo.html">Projekat 2</a>
    </nav>

    <div class="container">
        <div class="badge">Poglavlje 7 — Projekat 1</div>
        <h1>Uputstvo: Semanticka pretraga — Resursi BiH</h1>
        <p class="subtitle">ChromaDB + multilingual embeddings nad <code>bih_resursi.txt</code>.
        Port <strong>8007</strong>. Bez LLM-a — fokus na vektorizaciju i pretragu.</p>

        {toc}

        {body}
    </div>
<footer style="max-width:960px;margin:48px auto 24px;padding:16px;border-top:1px solid rgba(128,128,128,.35);text-align:center;font-size:.85rem;opacity:.8;">AI u praksi — Primjena LLM-ova i AI alata u IT-u · Pripremio: doc. dr. Erkan Islamović</footer>
</body>
</html>
"""


def main() -> None:
    html_out = build_html()
    OUTPUT.write_text(html_out, encoding="utf-8")
    line_count = html_out.count("\n") + (0 if html_out.endswith("\n") else 1)
    print(f"Generisano: {OUTPUT}")
    print(f"Broj linija: {line_count}")
    if line_count < MIN_LINES:
        print(f"UPOZORENJE: ispod cilja {MIN_LINES} linija.")
    else:
        print(f"OK: >= {MIN_LINES} linija.")


if __name__ == "__main__":
    main()
