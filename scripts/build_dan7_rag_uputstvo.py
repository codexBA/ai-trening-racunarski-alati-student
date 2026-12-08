# -*- coding: utf-8 -*-
"""Generise projekti/dan7-rag-chroma/uputstvo.html — RAG + Chroma (1500+ linija)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROJECT = REPO / "projekti" / "dan7-rag-chroma"
OUTPUT = PROJECT / "uputstvo.html"
MIN_LINES = 1500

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
    table,
    tip,
    warning,
)


def read_src_p2(rel: str) -> str:
    path = PROJECT / rel
    if not path.exists():
        return f"# Fajl {rel} nije pronadjen"
    return path.read_text(encoding="utf-8")


def _patch_read():
    import build_dan6_uputstvo as m

    m.PROJECT = PROJECT
    m.read_src = read_src_p2


def dio0() -> str:
    return """
<h2 id="dio-0">DIO 0 — Kako koristiti ovo uputstvo</h2>

<div class="alert-info">
<p><strong>Poglavlje 7 — Projekat 2: RAG s ChromaDB</strong> (<code>projekti/dan7-rag-chroma/</code>).
Naslanja se na <a href="../dan7-chroma-pretraga/uputstvo.html">Projekat 1</a> (semanticka pretraga).
Dodajemo LLM sloj — puni RAG pipeline.</p>
</div>

<div class="step">
<span class="step-num">1</span><h3>Preduslovi</h3>
<ul class="checklist">
<li>Zavrsen Projekat 1 ili razumijevanje <code>chroma_indeks.py</code></li>
<li>Chroma Docker na portu 8000</li>
<li>DeepSeek API kljuc ili Ollama</li>
<li>Zavrsen Poglavlje 6 (RAG tok R-A-G)</li>
</ul>
</div>

<p><a href="../../docs/dan7.html">docs/dan7.html</a> · Port <strong>8071</strong></p>
"""


def dio1() -> str:
    parts = ['<h2 id="dio-1">DIO 1 — RAG s embedding pretragom</h2>']

    parts.append(govori(
        "Poglavlje 6 je koristilo keyword pretragu. Projekat 1 je dodao Chroma embeddings. "
        "Sada spajamo sve: Chroma pronadje odlomke, LLM odgovori samo iz njih."
    ))

    parts.append(concept(
        "Ista R-A-G formula, drugi retrieval",
        "R — Chroma semanticka pretraga. A — chunkovi u prompt. G — DeepSeek/Ollama. "
        "Jedina promjena u odnosu na Poglavlje 6 je zamjena pretraga.py s chroma_indeks.py."
    ))

    parts.append("""
<div class="ascii-box">
  Korisnik pitanje --> pretrazi() [Chroma embedding]
                              |
                              v
                    top_k odlomaka + udaljenost
                              |
                              v
                    KONTEKST + PITANJE --> LLM --> odgovor
</div>
""")

    parts.append(table(
        ["", "Poglavlje 6", "Poglavlje 7 Projekat 2"],
        [
            ["Retrieval", "keyword bod", "Chroma udaljenost"],
            ["Dokument", "bih_turizam.txt", "bih_ekonomija.txt"],
            ["API", "/api/chat + /api/pretraga + /api/info", "samo /api/chat"],
            ["CLI debug", "--pretraga HTTP", "--pretraga direktno u Pythonu"],
            ["Port", "8006", "8071"],
        ],
        "comparison-table",
    ))

    parts.append(checkpoint(
        "Zasto nema /api/pretraga u FastAPI?",
        "Jednostavniji API; CLI poziva chroma_indeks.pretrazi() direktno."
    ))

    return "\n".join(parts)


def dio2() -> str:
    return """
<h2 id="dio-2">DIO 2 — Docker i .env (kratko)</h2>
<p>Ako ste zavrsili Projekat 1, Chroma vec radi. Inace:</p>
""" + pre_block(
        "cd docker/chroma\ndocker compose up -d", "bash"
    ) + pre_block(read_src_p2(".env.example"), "bash") + tip(
        "Postavite DEEPSEEK_API_KEY ili LLM_PROVIDER=ollama prije pokretanja."
    )


def dio3() -> str:
    return """
<h2 id="dio-3">DIO 3 — Postavljanje</h2>
""" + docker_step(1, "Instalacija", pre_block(
        "cd projekti\\dan7-rag-chroma\n"
        "python -m venv venv\n"
        ".\\venv\\Scripts\\Activate.ps1\n"
        "pip install -r requirements.txt\n"
        "copy .env.example .env", "powershell"
    )) + docker_step(2, "Pokretanje", pre_block(
        "uvicorn main:app --reload --port 8071", "powershell"
    ))


def dio4() -> str:
    parts = ['<h2 id="dio-4">DIO 4 — Kod linija po linija</h2>']
    parts.append(govori("Fokus na main.py i razlike u odnosu na Poglavlje 6. chroma_indeks.py je isti obrazac kao Projekat 1."))

    files = [
        ("dokument.py", "dokument.py — bih_ekonomija.txt"),
        ("chroma_indeks.py", "chroma_indeks.py — Chroma kolekcija"),
        ("main.py", "main.py — RAG pipeline + FastAPI"),
        ("static/index.html", "static/index.html — web UI"),
        ("cli/chat.py", "cli/chat.py — CLI"),
    ]
    for rel, title in files:
        parts.append(line_by_line_file(rel, title))
    return "\n".join(parts)


def dio5() -> str:
    parts = ['<h2 id="dio-5">DIO 5 — Eksperimenti</h2>']
    exps = [
        ("Pitanje iz dokumenta", "Kolika je nezaposlenost? — provjeri citat iz chunkova."),
        ("Pitanje van dokumenta", "Koliko stanovnika ima Pariz? — ocekuj 'nemam tu informaciju'."),
        ("Temperatura", "Isto pitanje s 0.0 i 1.0 — usporedi odgovore."),
        ("CLI pretraga", "python cli/chat.py --pretraga \"IT sektor\" — bez LLM troska."),
        ("Usporedba Poglavlje 6", "Keyword vs Chroma na sinonimskom upitu."),
    ]
    for i, (t, b) in enumerate(exps, 1):
        parts.append(f'<div class="exp"><h3>Eksperiment {i}: {t}</h3><p>{b}</p></div>')
    return "\n".join(parts)


def dio6() -> str:
    return """
<h2 id="dio-6">DIO 6 — Zakljucak</h2>
""" + table(
        ["Simptom", "Fix"],
        [
            ["503 Chroma", "docker compose up -d"],
            ["503 LLM", "Provjeri .env API kljuc"],
            ["502 LLM", "Mreza / model nedostupan"],
            ["Prazan kontekst", "Promijeni upit ili top_k"],
        ],
        "comparison-table",
    ) + govori(
        "Zavrsili ste Poglavlje 7: znate vektorizirati dokumente, pretrazivati semanticki "
        "i graditi RAG s ChromaDB. Sljedeci korak: vlastiti dokumenti i finalni projekti."
    ) + checkpoint("Navedi tri koraka RAG-a s Chroma.", "Retrieval embedding, augmentation, generation.")


def build_html() -> str:
    _patch_read()
    css = load_base_css()
    body = "\n".join([dio0(), dio1(), dio2(), dio3(), dio4(), dio5(), dio6()])

    toc = """
<nav class="toc"><h3>Sadrzaj</h3><ol>
<li><a href="#dio-0">DIO 0</a></li>
<li><a href="#dio-1">DIO 1 — Teorija</a></li>
<li><a href="#dio-2">DIO 2 — Docker</a></li>
<li><a href="#dio-3">DIO 3 — Setup</a></li>
<li><a href="#dio-4">DIO 4 — Kod</a></li>
<li><a href="#dio-5">DIO 5 — Eksperimenti</a></li>
<li><a href="#dio-6">DIO 6 — Zakljucak</a></li>
</ol></nav>
"""

    return f"""<!DOCTYPE html>
<html lang="bs">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Uputstvo — RAG Chroma | Poglavlje 7 Projekat 2</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
{css}
{EXTRA_CSS}
    </style>
</head>
<body>
    <nav class="top-nav">
        <a href="../../docs/index.html">AI u praksi</a>
        <span class="sep">&rsaquo;</span>
        <a href="../dan7-chroma-pretraga/uputstvo.html">Projekat 1</a>
        <span class="sep">&rsaquo;</span>
        <span style="color: var(--text-dim);">RAG Chroma</span>
    </nav>
    <div class="container">
        <div class="badge">Poglavlje 7 — Projekat 2</div>
        <h1>Uputstvo: RAG s ChromaDB — Ekonomija BiH</h1>
        <p class="subtitle">Semanticka pretraga + LLM. Port <strong>8071</strong>.</p>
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
    n = html_out.count("\n") + 1
    print(f"Generisano: {OUTPUT} ({n} linija)")
    if n < MIN_LINES:
        print(f"UPOZORENJE: ispod {MIN_LINES}")


if __name__ == "__main__":
    main()
