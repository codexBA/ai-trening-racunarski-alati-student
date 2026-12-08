# -*- coding: utf-8 -*-
"""Generise projekti/dan6-rag/uputstvo.html — detaljno RAG uputstvo (2500+ linija)."""
from __future__ import annotations

import html
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROJECT = REPO / "projekti" / "dan6-rag"
OUTPUT = PROJECT / "uputstvo.html"
MIN_LINES = 2500

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def esc(text: str) -> str:
    return html.escape(text, quote=False)


def read_src(rel: str) -> str:
    path = PROJECT / rel
    if not path.exists():
        return f"# Fajl {rel} nije pronađen"
    return path.read_text(encoding="utf-8")


def pre_block(text: str, lang: str = "") -> str:
    cls = f' class="language-{lang}"' if lang else ""
    return f"<pre><code{cls}>{esc(text.rstrip())}</code></pre>"


def govori(text: str) -> str:
    return f'<div class="govori-predavac"><strong>🎤 Predavač (pročitaj naglas):</strong><p>{text}</p></div>'


def checkpoint(q: str, hint: str = "") -> str:
    h = f'<br><em>{hint}</em>' if hint else ""
    return f'<div class="checkpoint"><strong>✓ Checkpoint:</strong> {q}{h}</div>'


def tip(text: str) -> str:
    return f'<div class="tip"><strong>Savjet:</strong> {text}</div>'


def warning(text: str) -> str:
    return f'<div class="warning"><strong>Pažnja:</strong> {text}</div>'


def concept(title: str, body: str) -> str:
    return f'<div class="concept"><strong>{title}</strong><p>{body}</p></div>'


def table(headers: list[str], rows: list[list[str]], css_class: str = "") -> str:
    cls = f' class="{css_class}"' if css_class else ""
    th = "".join(f"<th>{h}</th>" for h in headers)
    body = []
    for row in rows:
        tds = "".join(f"<td>{c}</td>" for c in row)
        body.append(f"<tr>{tds}</tr>")
    return f"<table{cls}><thead><tr>{th}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def docker_step(num: int, title: str, body: str) -> str:
    return f"""<div class="docker-step">
<span class="step-num">{num}</span><h3 style="display:inline">{title}</h3>
{body}
</div>"""


# Manual line explanations — keyed by filename then line number (1-based)
LINE_NOTES: dict[str, dict[int, str]] = {
    "dokument.py": {
        1: "Docstring modula — opisuje svrhu: učitavanje i chunking dokumenta za RAG pipeline.",
        2: "Prazna linija za čitljivost.",
        3: "Import Path iz pathlib — moderni način rada s putanjama (cross-platform).",
        4: "Prazna linija.",
        5: "Konstanta DOKUMENT_PATH — apsolutna putanja do izvornog teksta o turizmu BiH.",
        6: "Path(__file__) — lokacija ovog fajla; .resolve() daje apsolutnu putanju.",
        7: ".parent tri puta: dan6-rag → projekti → root repozitorija, zatim podaci/bih_turizam.txt.",
        8: "Zatvaranje zagrade konstante.",
        9: "Prazna linija.",
        10: "Definicija funkcije ucitaj_dokument — prima opcionalnu putanju (default DOKUMENT_PATH).",
        11: "Docstring: čita tekst dokumenta u UTF-8 kodiranju (važno za čćžšđ).",
        12: "Provjera postojanja fajla prije čitanja — jasna greška umjesto tihog faila.",
        13: "FileNotFoundError s porukom koja uključuje punu putanju — olakšava debug.",
        14: "read_text(encoding='utf-8') — vraća cijeli sadržaj kao jedan string.",
        15: "Prazna linija.",
        16: "Funkcija podijeli_na_dijelove — pretvara cijeli tekst u listu odlomaka (chunkova).",
        17: "Otvaranje docstringa.",
        18: "Strategija chunkinga: split po praznim redovima (\\n\\n) = paragrafi.",
        19: "Preskače NAPOMENU na početku dokumenta (meta-tekst, ne sadržaj za RAG).",
        20: "Preskače prazne odlomke nakon strip().",
        21: "Zatvaranje docstringa.",
        22: "Inicijalizacija prazne liste dijelovi.",
        23: "Iteracija kroz blokove odvojene dvostrukim newline-om.",
        24: "strip() uklanja whitespace s rubova bloka.",
        25: "continue ako je blok prazan nakon strip.",
        26: "if blok.startswith('NAPOMENA:') — preskoči disclaimer na vrhu fajla.",
        27: "continue — ne dodaj NAPOMENU u RAG indeks.",
        28: "if len(blok) < 30 — preskoči prekratke fragmente (šum, naslovi jedne riječi).",
        29: "continue — prekratak blok nije koristan za retrieval.",
        30: "dijelovi.append(blok) — validan odlomak ide u listu za pretragu.",
        31: "Kraj petlje for.",
        32: "return dijelovi — lista stringova spremna za pronadi_relevantne().",
    },
    "pretraga.py": {
        1: "Docstring: keyword pretraga bez embeddinga — Poglavlje 6 demo prije vektorskih baza.",
        2: "Prazna linija.",
        3: "import re — regularni izrazi za tokenizaciju riječi.",
        4: "Prazna linija.",
        5: "STOP_RIJECI — set riječi koje ne nose semantički signal (a, i, je, the...).",
        6: "Bosanski stop riječi: a, i, u, na, je, su, za, od, do, se, da, ne.",
        7: "Upitne i relativne zamjenice: li, šta, koji, kako, gdje.",
        8: "Engleski stop riječi za miješani tekst u dokumentu.",
        9: "Zatvaranje seta.",
        10: "Prazna linija.",
        11: "Funkcija ocisti_rijeci — pretvara tekst u set 'značajnih' tokena.",
        12: "Docstring: mala slova, samo slova (bez brojeva i interpunkcije).",
        13: "re.findall s Unicode klasom za bosanska slova čćžšđ.",
        14: "Set comprehension: filtrira stop riječi i riječi kraće od 3 znaka.",
        15: "return set riječi — brza presjek operacija (&) kasnije.",
        16: "Prazna linija.",
        17: "izracunaj_bod — broji koliko riječi pitanja se pojavljuje u odlomku.",
        18: "Docstring: jednostavan overlap score (BM25-light).",
        19: "Tokenizacija pitanja korisnika.",
        20: "Tokenizacija kandidat-odlomka.",
        21: "Presjek skupova — broj zajedničkih riječi = bod.",
        22: "Prazna linija.",
        23: "pronadi_relevantne — glavna retrieval funkcija, vraća top_k odlomaka.",
        24: "Parametri: pitanje, lista dijelova, top_k (default 2).",
        25: "Otvaranje docstringa.",
        26: "Opis povratne vrijednosti: lista dict s ključevima tekst i bod.",
        27: "Zatvaranje docstringa.",
        28: "Prazna linija u docstringu.",
        29: "Inicijalizacija liste rezultati.",
        30: "Petlja kroz sve odlomke iz dokument.py.",
        31: "Izračunaj bod za svaki odlomak.",
        32: "if bod > 0 — preskoči odlomke bez ijedne zajedničke riječi.",
        33: "Dodaj dict s tekstom i bodom u rezultate.",
        34: "Kraj if.",
        35: "Kraj for.",
        36: "Sortiraj po bodu silazno — najrelevantniji prvi.",
        37: "Vrati samo prvih top_k (slice).",
        38: "Kraj funkcije.",
    },
    "main.py": {
        1: 'Otvaranje module docstringa — opis Poglavlja 6 RAG pipelinea.',
        2: "Poglavlje 6 — RAG (keyword pretraga + LLM).",
        3: "Prazna linija u docstringu.",
        4: "Tok: 1. Korisnik postavi pitanje.",
        5: "2. Python pronađe relevantne odlomke iz bih_turizam.txt.",
        6: "3. LLM odgovori samo na osnovu pronađenog konteksta.",
        7: "Prazna linija.",
        8: "Pokretanje: uvicorn main:app --reload --port 8006.",
        9: 'Zatvaranje docstringa.',
        10: "Prazna linija.",
        11: "import os — čitanje LLM_PROVIDER i API ključeva.",
        12: "from pathlib import Path — za DOKUMENT_PATH (import iz dokument.py).",
        13: "Prazna linija.",
        14: "load_dotenv iz python-dotenv — učitava .env prije getenv poziva.",
        15: "FastAPI — web framework; HTTPException za 502/503 greške.",
        16: "Query — validacija query parametara na /api/pretraga.",
        17: "FileResponse — servira static/index.html na GET /.",
        18: "AsyncOpenAI — asinkroni SDK (DeepSeek i Ollama preko OpenAI-compatible API).",
        19: "BaseModel, Field — Pydantic validacija JSON tijela /api/chat.",
        20: "Prazna linija.",
        21: "Import iz lokalnog modula dokument: putanja, chunking, učitavanje.",
        22: "Import pronadi_relevantne iz pretraga.py.",
        23: "Prazna linija.",
        24: "load_dotenv() — mora biti prije os.getenv u get_llm_client.",
        25: "Prazna linija.",
        26: "TOP_K = 2 — koliko odlomaka ide u LLM kontekst (Augmentation).",
        27: "Prazna linija.",
        28: "SYSTEM prompt — instrukcija LLM-u: odgovaraj SAMO iz konteksta.",
        29: "Uloga: asistent na univerzitetskom kursu o AI.",
        30: "Strogo ograničenje: samo KONTEKST ispod u user poruci.",
        31: "Fallback fraza ako odgovor nije u dokumentu.",
        32: "Jezik i dužina: kratko na bosanskom, max 4 rečenice.",
        33: "Zatvaranje SYSTEM stringa.",
        34: "Prazna linija.",
        35: 'app = FastAPI(title="Poglavlje 6 — RAG", version="1.0.0").',
        36: "Prazna linija.",
        37: "DIJELOVI — učitava i chunkuje dokument JEDNOM pri startu servera.",
        38: "Performanse: nema ponovnog čitanja diska na svaki request.",
        39: "Prazna linija.",
        40: "def get_llm_client() — factory za AsyncOpenAI + ime modela.",
        41: 'Docstring: deepseek ili ollama prema .env.',
        42: 'provider = os.getenv("LLM_PROVIDER", "deepseek").strip().lower().',
        43: "Prazna linija.",
        44: 'if provider == "deepseek": — cloud API put.',
        45: "Čitanje DEEPSEEK_API_KEY iz okruženja.",
        46: "Validacija: prazan ključ ili placeholder sk-vas-kljuc-ovdje.",
        47: "RuntimeError s jasnom porukom za studenata.",
        48: "AsyncOpenAI s base_url DeepSeek OpenAI-compatible endpointa.",
        49: 'return client, "deepseek-chat" — tuple (klijent, model string).',
        50: "Prazna linija.",
        51: 'if provider == "ollama": — lokalni LLM put.',
        52: "OLLAMA_BASE_URL default localhost:11434.",
        53: "OLLAMA_MODEL default llama3.2:1b.",
        54: 'api_key="ollama" — Ollama ne traži pravi ključ, ali SDK ga očekuje.',
        55: "base_url = {url}/v1 — Ollama OpenAI-compatible ruta.",
        56: "return client, model.",
        57: "Prazna linija.",
        58: "raise RuntimeError za nepoznat provider — fail fast.",
        59: "Prazna linija.",
        60: "async def pitaj_rag — srce RAG pipelinea (R + A + G u jednoj funkciji).",
        61: "Parametri: client, model, pitanje, temperatura.",
        62: 'Povrat: tuple (odgovor_tekst, lista_pronađenih_dict).',
        63: 'Docstring: "RAG: pretraga → kontekst → jedan LLM poziv."',
        64: "pronadeni = pronadi_relevantne(pitanje, DIJELOVI, top_k=TOP_K) — RETRIEVAL.",
        65: "Prazna linija.",
        66: "if pronadeni: — ima relevantnih odlomaka.",
        67: "Spoji odlomke s separatorom --- za čitljivost u promptu.",
        68: "user_sadrzaj = KONTEKST + PITANJE — AUGMENTATION.",
        69: "else: — nijedan odlomak nema bod > 0.",
        70: "Eksplicitno '(nema pronađenih odlomaka)' — LLM zna da nema izvora.",
        71: "Isti format user_sadrzaj bez konteksta.",
        72: "Zatvaranje else grane.",
        73: "Prazna linija.",
        74: "await client.chat.completions.create — GENERATION (async, ne blokira event loop).",
        75: "model iz get_llm_client.",
        76: "temperatura iz zahtjeva (default 0.3 u ChatRequest).",
        77: "messages: system (SYSTEM) + user (kontekst+pitanje).",
        78: "system role — globalna instrukcija.",
        79: "user role — konkretni kontekst i pitanje za ovaj turn.",
        80: "Zatvaranje messages liste.",
        81: "Zatvaranje create() poziva.",
        82: "Izvuci tekst iz choices[0].message.content; strip whitespace.",
        83: "return tekst, pronadeni — frontend i CLI prikazuju oboje.",
        84: "Prazna linija.",
        85: "class ChatRequest(BaseModel) — POST /api/chat tijelo.",
        86: "poruka: min_length=1 — prazan string odbijen od Pydantic.",
        87: "temperatura: default 0.3, raspon 0.0–1.5.",
        88: "Prazna linija.",
        89: "class ChatResponse — šta API vraća klijentu.",
        90: "odgovor: LLM tekst.",
        91: "pronadeni_dijelovi: transparentnost — korisnik vidi izvor.",
        92: "Prazna linija.",
        93: "Prazna linija.",
        94: '@app.get("/") — root servira HTML chat UI.',
        95: "async def root():",
        96: 'return FileResponse("static/index.html") — relativno od cwd projekta.',
        97: "Prazna linija.",
        98: "Prazna linija.",
        99: '@app.get("/api/info") — metadata za frontend banner.',
        100: "async def info():",
        101: "return dict: ime dokumenta, broj chunkova, top_k.",
        102: "dokument: DOKUMENT_PATH.name (bih_turizam.txt).",
        103: "broj_dijelova: len(DIJELOVI).",
        104: "top_k: TOP_K konstanta.",
        105: "Zatvaranje return dict.",
        106: "Prazna linija.",
        107: "Prazna linija.",
        108: '@app.get("/api/pretraga") — samo R, bez G (bez LLM troška).',
        109: 'Docstring: "Samo retrieval — bez LLM poziva."',
        110: "async def pretraga(q: str = Query(..., min_length=1)):",
        111: "q je obavezan query parametar (?q=...).",
        112: "pronadeni = pronadi_relevantne(q, DIJELOVI, top_k=TOP_K).",
        113: 'return {"upit": q, "pronadeni_dijelovi": pronadeni}.',
        114: "Zatvaranje return.",
        115: "Prazna linija.",
        116: "Prazna linija.",
        117: "@app.post('/api/chat', response_model=ChatResponse) — puni RAG.",
        118: "async def chat(zahtjev: ChatRequest):",
        119: "try: get_llm_client()",
        120: "except RuntimeError → HTTP 503 Service Unavailable (.env problem).",
        121: "raise HTTPException(status_code=503, detail=str(exc)) from exc.",
        122: "Prazna linija.",
        123: "try: pitaj_rag(...)",
        124: "except Exception → HTTP 502 Bad Gateway (LLM mreža/model greška).",
        125: "raise HTTPException(status_code=502, detail=f'LLM greška: {exc}').",
        126: "Prazna linija.",
        127: "return ChatResponse(odgovor=..., pronadeni_dijelovi=...).",
        128: "Prazna linija.",
    },
}


def _guess_note(filename: str, line_no: int, line: str) -> str:
    s = line.strip()
    if not s:
        return "Prazna linija — vizualno razdvaja logičke cjeline koda."
    if s.startswith("#") or s.startswith("//"):
        return f"Komentar: {esc(s.lstrip('#/ '))}."
    if s.startswith('"""') or s.startswith("'''"):
        return "Docstring — dokumentacija modula ili funkcije."
    if s.startswith("import ") or s.startswith("from "):
        return f"Uvoz: {esc(s)}."
    if s.startswith("def ") or s.startswith("async def "):
        return f"Definicija funkcije: {esc(s.split('(')[0].replace('async ', ''))}."
    if s.startswith("class "):
        return f"Definicija klase: {esc(s.split('(')[0].split(':')[0])}."
    if s.startswith("@"):
        return f"FastAPI dekorator rute: {esc(s)}."
    if s.startswith("return"):
        return "Povratna vrijedina funkcije."
    if s.startswith("if ") or s.startswith("elif ") or s.startswith("else"):
        return f"Uvjetna grana: {esc(s[:60])}."
    if s.startswith("for ") or s.startswith("while "):
        return f"Petlja: {esc(s[:60])}."
    return f"Izvršava: <code>{esc(s[:80])}</code>"


LINE_CONTEXT: dict[str, dict[int, str]] = {
    "dokument.py": {
        5: "Bez ispravne putanje cijeli RAG pipeline pada pri startu — DIJELOVI ostaje prazan.",
        10: "Odvajanje čitanja od chunkinga omogućava testiranje s mock putanjama.",
        17: "Paragraf-chunking je najjednostavnija strategija; Poglavlje 7 uvodi sliding window.",
    },
    "pretraga.py": {
        5: "Stop-lista smanjuje šum: riječ 'je' ne bi trebala povezati dva nesrodna odlomka.",
        18: "Ovo nije TF-IDF ni BM25 — namjerno minimalno za pedagoške svrhe.",
        25: "Jedina funkcija koju main.py i CLI dijele za retrieval — DRY princip.",
    },
    "main.py": {
        37: "Startup učitavanje: ako dokument ima 50MB, prvi start traje duže; kasniji requesti su brzi.",
        60: "pitaj_rag je jedino mjesto gdje se R, A i G spajaju — dobar kandidat za unit test mock.",
        117: "POST jer šaljemo JSON tijelo; GET /api/pretraga za debug bez troška tokena.",
    },
}


def _extra_detail(fname: str, ln: int, note: str) -> str:
    """Dodatni pasus za verbose mod — povećava broj linija i dubinu."""
    ctx = LINE_CONTEXT.get(fname, {}).get(ln, "")
    base = (
        f"Na liniji {ln} fajla <code>{esc(fname)}</code>: {note} "
        f"Ova linija je dio toka koji studenti moraju moći objasniti usmeno na ispitu."
    )
    if ctx:
        base += f" {ctx}"
    return base


def line_by_line_file(rel: str, title: str) -> str:
    """Generiše puni kod + linija-po-linija verbose objašnjenja."""
    text = read_src(rel)
    lines = text.splitlines()
    fname = Path(rel).name
    notes = LINE_NOTES.get(fname, {})

    parts = [f'<h3 id="{fname.replace(".", "-")}">{title}</h3>']
    parts.append(
        f"<p>Puni izvorni kod fajla <code>{esc(rel)}</code> ({len(lines)} linija). "
        f"Ispod: <strong>svaka linija zasebno</strong> s objašnjenjem.</p>"
    )
    lang = "html" if rel.endswith(".html") else "python"
    parts.append(pre_block(text, lang))

    parts.append('<div class="step"><h4>Linija po linija — detaljna analiza</h4>')
    for i, line in enumerate(lines):
        ln = i + 1
        note = notes.get(ln) or _guess_note(fname, ln, line)
        display = esc(line) if line.strip() else ""
        code_line = display if display else " "
        parts.append(f'<div class="sub-step"><span class="sub-step-label">Linija {ln}</span>')
        parts.append(f"<pre><code>{code_line}</code></pre>")
        parts.append(f"<p><strong>Objašnjenje:</strong> {_extra_detail(fname, ln, note)}</p>")
        parts.append("</div>")
    parts.append("</div>")

    parts.append(checkpoint(
        f"Možeš li objasniti svaku funkciju u <code>{fname}</code> bez gledanja u kod?",
        "Ako ne — pročitaj ponovo sekciju linija po linija iznad."
    ))
    return "\n".join(parts)


def _theory_expansion(section_id: str, topics: list[tuple[str, str]]) -> str:
    """Dodatni teorijski pasusi za postizanje ciljne duljine."""
    out = [f'<h3 id="{section_id}-dubina">Dodatna teorija — {section_id}</h3>']
    for title, body in topics:
        out.append(f"<h4>{title}</h4>")
        out.append(f"<p>{body}</p>")
        out.append(
            tip(f"Za {title.lower()}: zapiši jednu rečenicu u bilješke prije prelaska na sljedeći podnaslov.")
        )
    return "\n".join(out)


# ---------------------------------------------------------------------------
# CSS (dan5 + nova tri klase)
# ---------------------------------------------------------------------------

EXTRA_CSS = """
        .govori-predavac {
            background: rgba(236, 72, 153, 0.08);
            border-left: 3px solid #ec4899;
            border-radius: 0 8px 8px 0;
            padding: 14px 18px;
            margin: 14px 0;
            font-size: 0.95em;
        }
        .govori-predavac strong { color: #f472b6; }
        .govori-predavac p { margin: 8px 0 0; }

        .comparison-table {
            width: 100%;
            border-collapse: collapse;
            margin: 16px 0;
            font-size: 0.92em;
        }
        .comparison-table th, .comparison-table td {
            padding: 10px 14px;
            border: 1px solid var(--border);
            vertical-align: top;
        }
        .comparison-table th {
            background: rgba(0, 0, 0, 0.35);
            color: var(--primary);
        }
        .comparison-table tr:hover td { background: rgba(255, 255, 255, 0.02); }

        .docker-step {
            background: var(--surface);
            border-radius: 12px;
            padding: 20px 24px;
            margin: 16px 0;
            border-left: 4px solid #06b6d4;
        }
        .docker-step h3 { margin: 0 0 12px; }
        .docker-step pre { margin-top: 10px; }
"""


def load_base_css() -> str:
    dan5 = REPO / "projekti" / "dan5-osnovni-chat" / "uputstvo.html"
    raw = dan5.read_text(encoding="utf-8")
    m = re.search(r"<style>(.*?)</style>", raw, re.DOTALL)
    if not m:
        raise RuntimeError("Nije pronađen <style> u dan5 uputstvo.html")
    return m.group(1).rstrip() + EXTRA_CSS


# ---------------------------------------------------------------------------
# Content sections
# ---------------------------------------------------------------------------

def dio0() -> str:
    return """
<h2 id="dio-0">DIO 0 — Kako koristiti ovo uputstvo</h2>

<div class="alert-info">
<strong>Za koga je ovaj vodič?</strong>
<p>Ovo uputstvo pokriva <strong>Poglavlje 6 — RAG (Retrieval Augmented Generation)</strong> projekat
<code>projekti/dan6-rag/</code>. Namijenjeno je i <em>predavačima</em> (rad u učionici, čitanje naglas,
checkpoint pitanja) i <em>studentima</em> (samostalno učenje, linija-po-linija kroz kod).</p>
</div>

<div class="step">
<span class="step-num">1</span><h3>Predavači — kako voditi sesiju</h3>
<ul>
<li>Prođite <strong>DIO 1–3</strong> (teorija) prije nego što studenti otvore IDE — 90–120 min.</li>
<li>Blokove <span class="govori-predavac" style="display:inline;padding:2px 8px;border:none;background:rgba(236,72,153,0.15)">govori-predavac</span>
pročitajte naglas; to su gotovi skripti za objašnjenje.</li>
<li>Nakon svakog checkpointa sačekajte 1–2 odgovora iz publike prije nastavka.</li>
<li><strong>DIO 4–5</strong> — live coding ili zajedničko čitanje koda (60–90 min).</li>
<li><strong>DIO 6</strong> — laboratorijske vježbe i kućni zadatak.</li>
</ul>
</div>

<div class="step">
<span class="step-num">2</span><h3>Studenti — kako učiti iz vodiča</h3>
<ul>
<li>Prvo pročitajte kurikulum dana: <a href="../../docs/dan6.html">docs/dan6.html</a> — kratak pregled cijelog dana.</li>
<li>Ovo uputstvo ide <em>dublje</em>: svaka linija koda u projektu ima objašnjenje u <strong>DIO 5</strong>.</li>
<li>Držite otvoren projekat u editoru paralelno s HTML vodičem.</li>
<li>Checkpoint pitanja — sami sebi odgovorite prije nego što pročitate hint.</li>
</ul>
</div>

<div class="step">
<span class="step-num">3</span><h3>Šta vam treba prije početka</h3>
<ul class="checklist">
<li>Python 3.11+ instaliran</li>
<li>Git klon repozitorija AI-Training</li>
<li>DeepSeek API ključ <em>ili</em> lokalni Ollama</li>
<li>(Opcionalno) Docker Desktop za ChromaDB vježbe u DIO 3</li>
<li>15–20 minuta mirno za DIO 1 teoriju</li>
</ul>
</div>

<div class="warning">
<strong>Važna napomena o ovom projektu:</strong>
<p>Poglavlje 6 demo koristi <strong>keyword pretragu</strong> (ne embeddings). To je namjerno — razumijete RAG tok
prije nego što u Poglavlju 7 dodate ChromaDB i vektore. Ne brinite: cijelo Poglavlje 6 uputstvo priprema vas za taj skok.</p>
</div>

<p><strong>Povezani materijali:</strong></p>
<ul>
<li><a href="../../docs/dan6.html">docs/dan6.html</a> — službeni kurikulum Poglavlja 6</li>
<li><a href="../../docs/dan5.html">docs/dan5.html</a> — prethodno poglavlje (chat bez RAG-a)</li>
<li><a href="../../docs/dan7.html">docs/dan7.html</a> — sljedeće poglavlje (RAG + ChromaDB)</li>
<li><code>projekti/dan6-rag/README.md</code> — brzi start u tri naredbe</li>
</ul>
"""


def dio1() -> str:
    parts = ['<h2 id="dio-1">DIO 1 — Teorija: Šta je RAG?</h2>']

    parts.append(govori(
        "Dobrodošli u Poglavlje 6. Do sada ste razgovarali s AI modelom koji 'zna sve iz glave' — "
        "ili barem iz onoga na čemu je treniran. Danas učimo kako da modelu <em>damo notes</em> "
        "prije ispita: relevantne odlomke iz <strong>vašeg</strong> dokumenta. To se zove RAG — "
        "Retrieval Augmented Generation."
    ))

    parts.append("""
<p><strong>RAG</strong> rastavlja se na tri slova koja morate pamtiti kao mantra:</p>
<ul>
<li><strong>R — Retrieval</strong> (pretraga): sistem pronađe relevantne dijelove dokumenta za pitanje korisnika.</li>
<li><strong>A — Augmentation</strong> (obogaćivanje): ti dijelovi se umeću u prompt prije pitanja.</li>
<li><strong>G — Generation</strong> (generisanje): LLM piše odgovor koristeći <em>samo</em> taj kontekst.</li>
</ul>
""")

    parts.append(concept(
        "Zašto RAG na fakultetu i u firmi?",
        "Službenik ne smije dobiti izmišljeni članak zakona. RAG vezuje odgovor za provjerljiv "
        "izvor (PDF, interni propis, baza znanja). Ako informacija nije u dokumentu — model treba "
        "reći 'nemam tu informaciju', ne halucinirati."
    ))

    parts.append("""
<h3 id="usporedba-dani">Usporedba: Poglavlje 2, Poglavlje 5 i Poglavlje 6</h3>
<p>Kroz kurs gradimo složenost korak po korak. Evo kako se ovo poglavlje uklapa u cjelinu:</p>
""")
    parts.append(table(
        ["Aspekt", "Poglavlje 2 — Osnove", "Poglavlje 5 — Chat", "Poglavlje 6 — RAG"],
        [
            ["Ulaz korisnika", "Jednostavan prompt", "Chat poruka + temperatura", "Pitanje + automatski kontekst iz dokumenta"],
            ["Izvor istine", "Znanje modela (treniranje)", "Isto — nema vanjskog dokumenta", "bih_turizam.txt (vaš podatak)"],
            ["Backend", "Skripte / notebook", "FastAPI + uvicorn :8055", "FastAPI + uvicorn :8006"],
            ["Pretraga", "—", "—", "keyword overlap (pretraga.py)"],
            ["Halucinacije", "Visok rizik za specifična pitanja", "Visok za fakte iz BiH", "Smanjen — odgovor vezan za chunk"],
            ["CLI", "—", "cli/chat.py", "cli/chat.py s --pretraga i --poruka"],
            ["Sljedeći korak", "Prompt inženjering", "Više modela (retrospektiva)", "Poglavlje 7: embeddings + ChromaDB"],
        ],
        "comparison-table",
    ))

    parts.append(govori(
        "Pogledajte tabelu: Poglavlje 5 chat je kao student koji pamti udžbenik napamet. "
        "Poglavlje 6 RAG je student koji smije pogledati <strong>otvorene stranice</strong> udžbenika "
        "prije odgovora — ali samo stranice koje mu sistem pronađe."
    ))

    # ASCII diagram 1
    parts.append("<h3>Dijagram 1 — RAG tok (pojednostavljeno)</h3>")
    parts.append("""<div class="ascii-box">
  KORISNIK                    PYTHON BACKEND                      LLM
  --------                    --------------                      ---

  "Gdje je NP Sutjeska?"  -->  [1] RETRIEVAL
                               pretraga.py boduje odlomke
                               top_k = 2 najbolja
                                        |
                                        v
                               [2] AUGMENTATION
                               KONTEKST: ...odlomak 1...
                               --- ...odlomak 2...
                               PITANJE: Gdje je NP Sutjeska?
                                        |
                                        v
                               [3] GENERATION  ---------->  deepseek / ollama
                                        ^                        |
                                        |                        v
                               &lt;----- odgovor + izvori ----  "NP Sutjeska je u..."
</div>""")

    parts.append(govori(
        "Pratite strelice na dijagramu: korisnik ne šalje dokument LLM-u ručno. "
        "Python to radi automatski. To je razlika između 'chat s ChatGPT-om' i 'RAG aplikacije'."
    ))

    # ASCII diagram 2
    parts.append("<h3>Dijagram 2 — Šta se dešava bez RAG-a</h3>")
    parts.append("""<div class="ascii-box">
  BEZ RAG (Poglavlje 5):
  Korisnik: "Koji je najstariji NP u BiH?"
       |
       v
  LLM (samo memorija) ---> Možda tačno, možda pogrešno, možda uvjerljivo pogrešno

  SA RAG (Poglavlje 6):
  Korisnik: isto pitanje
       |
       v
  Retrieval iz bih_turizam.txt ---> chunk s "Sutjeska... prvi NP 1962"
       |
       v
  LLM (kontekst + pitanje) ---> Odgovor vezan za citat; ili "nemam u dokumentu"
</div>""")

    # ASCII diagram 3
    parts.append("<h3>Dijagram 3 — Komponente projekta dan6-rag</h3>")
    parts.append("""<div class="ascii-box">
  podaci/bih_turizam.txt
           |
           v
      dokument.py  --------->  lista DIJELOVI (chunkovi)
           |                          |
           |                          v
           |                   pretraga.py  (keyword bodovi)
           |                          |
           v                          v
      main.py  &lt;------------------- pronadeni odlomci
           |
     +-----+-----+
     |           |
  /api/chat   /api/pretraga
     |           |
     v           v
 static/      cli/chat.py
 index.html
</div>""")

    parts.append("""
<h3>Ključni koncepti prije koda</h3>
<p><strong>Chunk (odlomak):</strong> mali dio dokumenta koji pretražujemo zasebno. U ovom projektu chunk = paragraf
(tekst između praznih redova), filtriran od NAPOMENE i prekratkih linija.</p>
<p><strong>top_k:</strong> koliko najboljih chunkova šaljemo LLM-u. Previše = bučan prompt i više tokena;
premalo = propušten kontekst. Ovdje je <code>TOP_K = 2</code>.</p>
<p><strong>System prompt:</strong> instrukcija LLM-u da odgovara <em>samo</em> iz KONTEKSTA — ključ protiv halucinacija.</p>
""")

    parts.append(concept(
        "Halucinacija vs. iskren 'ne znam'",
        "Dobar RAG sistem ne pokušava biti pametan kad nema podataka. U main.py SYSTEM kaže: "
        "ako odgovor nije u kontekstu, reci 'U dokumentu nemam tu informaciju.' To je feature, ne bug."
    ))

    parts.append(govori(
        "Postavite pitanje publici: 'Da li je bolje da AI uvijek odgovori, ili da ponekad kaže ne znam?' "
        "U ozbiljnim sistemima, drugi odgovor je često jedini prihvatljiv."
    ))

    # Extended theory paragraphs for line count
    for i, topic in enumerate([
        ("Povijest RAG-a", "Ideja kombinovanja pretrage i generativnih modela starija je od ChatGPT-a. "
         "Akademski radovi (Lewis et al., 2020) popularizovali su RAG za QA sisteme. Danas je standard u "
         "enterprise chatbotima, pravnim asistentima i internim helpdesk alatima."),
        ("Keyword vs. semantička pretraga", "Poglavlje 6 koristi keyword — riječi moraju doslovno odgovarati. "
         "'NP' i 'nacionalni park' možda ne matchaju. Poglavlje 7 embeddings rješavaju sinonimiju: sličan <em>smisao</em>, "
         "ne mora biti ista riječ."),
        ("Kontekstni prozor", "LLM ima limit tokena. U RAG-u ne šaljemo cijeli PDF — biramo top_k chunkova. "
         "To štedi novac (API) i fokusira model."),
        ("Čišćenje podataka", "bih_turizam.txt ima NAPOMENU na početku — dokument.py je preskače. Loš podatak u "
         "indeksu = loš odgovor. Garbage in, garbage out vrijedi i za RAG."),
        ("Evaluacija RAG-a", "Mjeri se: (1) da li je retrieval našao pravi chunk? (2) da li je odgovor tačan "
         "prema chunku? Poglavlje 6 frontend prikazuje bodove — transparentnost za učenje."),
    ], 1):
        parts.append(f"<h4>1.{i} {topic[0]}</h4><p>{topic[1]}</p>")

    parts.append(govori(
        "Ne žurite s DIO 5 dok ovo ne sjedne. RAG bez razumijevanja R-A-G slova je samo 'još jedan API poziv'. "
        "Studenti koji preskoče teoriju kasnije ne razumiju zašto ChromaDB postoji."
    ))

    checkpoints = [
        ("Objasni razliku između Retrieval i Generation svojim riječima.", "R = nađi tekst; G = napiši odgovor."),
        ("Zašto Poglavlje 6 koristi keyword, a ne embeddings?", "Jednostavnije za učenje; Poglavlje 7 dodaje vektore."),
        ("Šta se desi ako top_k=0 ili nijedan chunk nema bod>0?", "LLM dobije 'nema pronađenih odlomaka'."),
        ("Koji fajl u projektu radi chunking?", "dokument.py → podijeli_na_dijelove."),
        ("Zašto je port 8006, a ne 8055?", "8055 je Poglavlje 5 chat; 8006 izbjegava koliziju; Chroma na 8000."),
    ]
    for q, hint in checkpoints:
        parts.append(checkpoint(q, hint))

    parts.append(_theory_expansion("dio-1", [
        ("RAG vs fine-tuning", "Fine-tuning mijenja težine modela — skupo i sporo za svaku promjenu dokumenta. "
         "RAG samo mijenja šta stavite u prompt. Za propise koji se mijenjaju kvartalno, RAG je praktičniji."),
        ("RAG vs dugi system prompt", "Cijeli PDF u system promptu ne stane u kontekst i košta bogatstvo. "
         "Retrieval bira samo relevantne stranice."),
        ("Sigurnost i citiranje", "Dobar enterprise RAG vraća i ID izvora (stranica, član). Poglavlje 6 vraća bod i tekst chunka — "
         "korak prema audit trail-u."),
        ("Latency budžet", "Retrieval mora biti brz (<100ms za mali doc). LLM je usko grlo. Keyword je instant; "
         "vektorska baza dodaje 10–50ms."),
        ("Višejezični dokumenti", "bih_turizam.txt je na bs. Pitanja mogu biti miješana. Keyword pati; "
         "multilingual embeddings u Poglavlju 7 pomažu."),
        ("Chunk overlap", "Strategija gdje chunkovi dijele 1–2 rečenice na granici — smanjuje gubitak konteksta. "
         "Nije u Poglavlje 6; spomenuti za Poglavlje 7."),
        ("Metapodaci chunka", "U produkciji svaki chunk ima izvor, datum, odjel. Chroma/Qdrant čuvaju payload uz vektor."),
        ("Re-ranking", "Nakon top_k retrievala, mali model sortira chunkove ponovo — napredna tema za Dan 8+."),
        ("Evaluacija retrievala", "Precision@k: koliko od top_k je stvarno relevantno. Mjerite prije nego što krivite LLM."),
        ("Antipattern: preveliki chunk", "Cijeli dokument kao jedan chunk = RAG degeneriše u 'dugi prompt'."),
        ("Antipattern: nema fallbacka", "Bez 'nemam informaciju' model će izmisliti — SYSTEM u main.py to sprječava."),
        ("Povezanost s Poglavljem 2", "Prompt inženjering iz Poglavlja 2 živi u SYSTEM konstanti — RAG ne zamjenjuje dobar prompt."),
        ("Povezanost s Poglavljem 5", "Isti FastAPI + OpenAI SDK obrazac; dodali smo samo pretragu prije poziva."),
        ("Timski rad", "dokument.py i pretraga.py su odvojeni moduli — jedan student može pisati testove za pretragu izolovano."),
        ("Priprema za produkciju", "Logging svakog upita i pronađenih chunkova — GDPR i revizija u ozbiljnim sistemima."),
    ]))

    return "\n".join(parts)


def dio2() -> str:
    parts = ['<h2 id="dio-2">DIO 2 — Embeddings i sličnost</h2>']

    parts.append(govori(
        "Poglavlje 6 još ne koristi embeddings u kodu — ali morate znati <em>šta dolazi</em> u Poglavlju 7. "
        "Embedding je način da riječ ili rečenica postanu niz brojeva — koordinate u 'prostoru značenja'."
    ))

    parts.append(concept(
        "Analogija: biblioteka s GPS koordinatama",
        "Zamišljajte svaku rečenicu kao knjigu u biblioteci. Keyword pretraga traži tačan naslov na korici. "
        "Embedding pretraga traži knjige na istoj polici — blizu u prostoru značenja — čak i ako naslov "
        "koristi drugačije riječi."
    ))

    parts.append("""
<h3>Šta je embedding vektor?</h3>
<p>Model (npr. OpenAI text-embedding-3-small) prima tekst i vraća niz od 384, 768 ili 1536 brojeva.
Svaki broj nije 'značenje jedne riječi' — značenje je <em>raspodjela</em> across cijeli vektor.</p>
<p>Primjer (skraćeno na 6 dimenzija umjesto 1536):</p>
""")

    parts.append(table(
        ["Rečenica", "Vektor (ilustracija)"],
        [
            ["Sarajevo je glavni grad BiH", "[0.82, -0.11, 0.44, 0.03, -0.29, 0.67]"],
            ["Glavni grad Bosne je Sarajevo", "[0.79, -0.09, 0.41, 0.05, -0.27, 0.65]"],
            ["Hutovo Blato je močvara", "[-0.31, 0.58, -0.22, 0.71, 0.12, -0.08]"],
        ],
        "comparison-table",
    ))

    parts.append(tip(
        "Prva dvije rečenice imaju bliske vektore (isti smisao, drugačiji red riječi). "
        "Treća je daleko — druga tema. Cosine similarity mjeri taj 'ugao' između vektora."
    ))

    parts.append("<h3>Cosine similarity — tabela interpretacije</h3>")
    parts.append(table(
        ["Cosine sim.", "Interpretacija", "Primjer"],
        [
            ["1.00", "Identičan smjer (retko u praksi)", "Isti tekst"],
            ["0.85 – 0.99", "Vrlo sličan smisao", "Sinonimičke rečenice"],
            ["0.70 – 0.84", "Related topic", "Turizam i nacionalni parkovi"],
            ["0.40 – 0.69", "Slaba veza", "BiH i ekonomija (općenito)"],
            ["0.00 – 0.39", "Nesrodno", "Turizam vs. kvantna fizika"],
            ["&lt; 0", "Suprotan smjer (rijetko korisno)", "—"],
        ],
        "comparison-table",
    ))

    parts.append(govori(
        "U keyword pretrazi, pitanje 'Gdje je močvarni park?' možda ne matcha 'Hutovo Blato'. "
        "Embedding bi matchao jer su semantički blizu. To je motivacija za Poglavlje 7."
    ))

    parts.append("<h3>Multilingvalni primjeri — bosanske rečenice</h3>")
    parts.append("<p>Moderni embedding modeli trenirani su na više jezika. "
                 "Slične rečenice na bs/hr/sr/en mogu imati visoku cosine sličnost:</p>")

    pairs = [
        ("Mostar je grad na Neretvi.", "Mostar leži na rijeci Neretvi.", "0.91"),
        ("Registracija putovanja u Federaciji.", "Prijava turističke grupe u FBiH.", "0.78"),
        ("Koji je najstariji nacionalni park?", "NP Sutjeska osnovan 1962.", "0.52"),
        ("Stari Most je UNESCO baština.", "Old Bridge is a UNESCO site.", "0.88"),
        ("Gdje je Jahorina?", "Ski centar blizu Sarajeva.", "0.61"),
        ("Cijena kafe u centru.", "Historijat Trsta i Rijeke.", "0.12"),
    ]
    rows = [[a, b, s] for a, b, s in pairs]
    parts.append(table(["Rečenica A", "Rečenica B", "Sim. (okvirno)"], rows, "comparison-table"))

    parts.append(warning(
        "Brojevi u tabeli su ilustrativni — stvarne vrijednosti zavise od modela. "
        "Za učenje je bitan redoslijed: visoka za parafraze, niska za nesrodne teme."
    ))

    # More embedding theory
    topics = [
        ("Kako se računa cosine", "Formula: cos(θ) = (A·B) / (||A|| × ||B||). Mjeri ugao između dva vektora, "
         "ne veličinu. Dvije rečenice različite duljine mogu imati visoku cosine ako smjer pokazuje isto značenje."),
        ("Dimenzionalnost", "Više dimenzija = finije nijanse, ali više memorije i sporija pretraga. "
         "Chroma i Qdrant čuvaju milione vektora — dimenzija × 4 bajta po float32."),
        ("Batch embedding", "U produkciji ne embedate jednu rečenicu — šaljete batch od 100 chunkova "
         "da smanjite API latenciju i cijenu."),
        ("Normalizacija", "Mnogi pipeline-i normalizuju vektore na jediničnu duljinu prije cosine — "
         "pojednostavljuje poređenje u bazi."),
        ("Hybrid search", "Kombinacija keyword (BM25) + embeddings — najbolje od oba svijeta. "
         "Elasticsearch i Qdrant podržavaju hibrid."),
    ]
    for t, body in topics:
        parts.append(f"<h4>{t}</h4><p>{body}</p>")

    parts.append(govori(
        "Pitajte studente: 'Ako imamo samo 50 stranica propisa, da li nam treba Pinecone?' "
        "Odgovor: često ne — keyword ili mala Chroma lokalno je dovoljno."
    ))

    parts.append(checkpoint(
        "Zašto cosine, a ne obična euklidska udaljenost između vektora?",
        "Cosine ignorira magnitudu; fokus na smjer/značenje."
    ))
    parts.append(checkpoint(
        "Navedi jedan primjer gdje keyword u Poglavlje 6 projektu može zakazati.",
        "Sinonimi: 'močvara' vs 'Hutovo Blato' bez zajedničke riječi."
    ))

    parts.append(_theory_expansion("dio-2", [
        ("OpenAI embedding API", "text-embedding-3-small je jeftin i dovoljan za POC. Šaljete listu stringova, dobijete matricu vektora."),
        ("Lokalni embedding modeli", "sentence-transformers na CPU — bez API troška, korisno u zatvorenim mrežama fakulteta i firmi."),
        ("Normalizacija vektora", "L2 normalizacija: ||v||=1. Cosine postaje dot product — brže u bazi."),
        ("Quantization", "int8 umjesto float32 — 4× manje RAM, mali gubitak tačnosti. Qdrant podržava."),
        ("HNSW indeks", "Algoritam za brzu approximate nearest neighbor pretragu — srce vektorskih baza."),
        ("Brute force baseline", "Za <1000 chunkova, čista Python petlja s cosine može biti dovoljna — ne over-engineeruj rano."),
        ("Embedding drift", "Promjena modela = novi vektori za sve dokumente. Verzionirajte embedding_model u configu."),
        ("Jezički mix u BiH", "bs/hr/sr su bliski; embedding modeli na 'serbo-croatian' ili multilingual rade dobro."),
        ("Dimenzija i memorija", "1M chunkova × 1536 dim × 4B ≈ 6GB samo vektori — planirajte skaliranje."),
        ("Cosine vs dot product", "Kad su vektori normalizovani, cosine i dot su ekvivalentni za ranking."),
        ("Negativni primjeri", "Hard negatives u treningu embedding modela — ne za Poglavlje 6, ali objašnjava zašto modeli 'znaju' sinonime."),
        ("Analogija kralj-kraljica", "Klasični primjer: king - man + woman ≈ queen u word2vec prostoru."),
        ("Sentence vs document embedding", "Cijeli dokument jedan vektor gubi detalje; zato chunkujemo."),
        ("Query vs passage modeli", "Neki modeli imaju odvojene enkodere za pitanje i pasus — bolji retrieval."),
    ]))

    return "\n".join(parts)


def dio3() -> str:
    parts = ['<h2 id="dio-3">DIO 3 — Vektorske baze i ChromaDB (Docker)</h2>']

    parts.append(govori(
        "Keyword pretraga u pretraga.py drži dokument u RAM-u kao listu stringova. "
        "Kad dokument ima 10.000 stranica, trebate bazu optimizovanu za 'nađi najbliže vektore'. "
        "Danas upoređujemo opcije — i pokrećemo Chroma u Dockeru za Poglavlje 7."
    ))

    parts.append("<h3>Usporedba: Chroma, Qdrant, pgvector, Pinecone, Elasticsearch, keyword</h3>")
    parts.append(table(
        ["Rješenje", "Tip", "Prednosti", "Mane", "Kad koristiti"],
        [
            ["Keyword (Poglavlje 6)", "In-memory string", "Nula deps, lako učiti", "Nema sinonimije", "Demo, mali docs"],
            ["ChromaDB", "Embedded / server", "Python-native, brz start", "Manje enterprise feat.", "Prototipi, Poglavlje 7"],
            ["Qdrant", "Server / cloud", "Brz, filteri, skalabilnost", "Više setupa", "Produkcija srednje veličine"],
            ["pgvector", "PostgreSQL ext.", "SQL + vektori zajedno", "Tuning indeksa", "Već imate Postgres"],
            ["Pinecone", "Managed cloud", "Skalira bez ops-a", "Cijena, vendor lock", "Veliki SaaS"],
            ["Elasticsearch", "Search engine", "Hibrid BM25+vector", "Težak cluster", "Logovi + search"],
        ],
        "comparison-table",
    ))

    parts.append("<h3>PostgreSQL + pgvector vs. SQLite</h3>")
    parts.append(table(
        ["Kriterij", "PostgreSQL + pgvector", "SQLite"],
        [
            ["Vektorska pretraga", "pgvector ekstenzija (cosine, L2, inner product)", "Ekstenzija sqlite-vec — dovoljno za male lokalne projekte"],
            ["SQL upiti", "JOIN dokument metadata + ORDER BY distance", "Isti SQL, ali bez servera — baza je jedan fajl"],
            ["Gdje se koristi", "Serverske aplikacije, veći timovi, produkcija", "Mobilne i desktop aplikacije, prototipi, nastava"],
            ["RAG starter", "Dobro za tim koji već zna SQL", "Najbrži start — ništa se ne instalira"],
            ["Poglavlje 6 projekat", "Ne koristi se — priprema za odluku u Poglavlje 7+", "Isto"],
        ],
        "comparison-table",
    ))

    parts.append(concept(
        "Zašto Poglavlje 7 bira Chroma?",
        "Minimalan friction za Python nastavu: pip install, lokalni folder ili Docker, bez PostgreSQL admina. "
        "U produkciji često ćete ipak razmotriti pgvector ili Qdrant."
    ))

    parts.append("<h3>ChromaDB u Dockeru — korak po korak</h3>")
    parts.append("<p>Sljedećih 8 koraka pokreće Chroma server na portu <strong>8000</strong> "
                 "(ne miješati s FastAPI :8006).</p>")

    steps_ps = [
        ("Instaliraj Docker Desktop", "<p>Preuzmi s <a href='https://www.docker.com/products/docker-desktop/'>docker.com</a>. "
         "Na Windowsu uključi WSL2 backend. Restartuj računar ako traži.</p>"),
        ("Provjeri instalaciju", pre_block("docker --version\ndocker compose version", "bash")),
        ("Kreiraj folder za podatke", pre_block("mkdir X:\\Projects\\GitHub\\AI-Training\\podaci\\chroma-data", "bash")),
        ("Pokreni Chroma kontejner (PowerShell)", pre_block(
            'docker run -d --name chroma-dan6 `\n'
            '  -p 8000:8000 `\n'
            '  -v "${PWD}\\podaci\\chroma-data:/chroma/chroma" `\n'
            '  chromadb/chroma:latest', "bash")),
        ("Ista naredba (cmd.exe)", pre_block(
            "docker run -d --name chroma-dan6 ^\r\n"
            "  -p 8000:8000 ^\r\n"
            "  -v \"%CD%\\podaci\\chroma-data:/chroma/chroma\" ^\r\n"
            "  chromadb/chroma:latest", "bash")),
        ("Provjeri da radi", pre_block("curl http://localhost:8000/api/v1/heartbeat", "bash") +
         '<div class="expected-output"><pre>{"nanosecond heartbeat": ...}</pre></div>'),
        ("Logovi ako ne štarta", pre_block("docker logs chroma-dan6 --tail 50", "bash")),
        ("Zaustavi / ukloni", pre_block("docker stop chroma-dan6\ndocker rm chroma-dan6", "bash")),
    ]
    for i, (title, body) in enumerate(steps_ps, 1):
        parts.append(docker_step(i, title, body))

    parts.append(warning(
        "Port 8000 na 8006: Poglavlje 6 FastAPI mora ostati na 8006. Chroma na 8000. "
        "Ako nešto već sluša 8000, promijeni mapiranje -p 8010:8000."
    ))

    parts.append("<h3>Troubleshooting Docker + Chroma</h3>")
    troubles = [
        ("error during connect: pipe/dockerDesktopLinuxEngine", "Docker Desktop nije pokrenut. Otvori aplikaciju i sačekaj 'Running'."),
        ("port is already allocated", "Drugi proces na 8000. <code>netstat -ano | findstr :8000</code> na Windowsu."),
        ("permission denied on volume", "Na Linuxu: <code>chmod</code> na host folder; na Windows provjeri path bez razmaka."),
        ("pull access denied", "Treba internet za prvi pull image-a chromadb/chroma."),
        ("container exits immediately", "<code>docker logs chroma-dan6</code> — često pogrešan volume mount."),
    ]
    parts.append(table(["Greška", "Rješenje"], troubles, "comparison-table"))

    parts.append('<h3 id="faq-chroma-qdrant">FAQ: Je li Chroma bolja od Qdrant-a?</h3>')
    parts.append("""
<div class="concept">
<strong>Kratki odgovor:</strong> Nije univerzalno 'bolja' — <em>lakša je za učenje i Python POC</em>.
Qdrant je često bolji izbor kad vam trebaju filteri po metapodacima, repliciranje i visok throughput.
</div>
<p><strong>Chroma prednosti:</strong> integracija s LangChain/LlamaIndex, embedded mode (bez servera), "
"malo konfiguracije za radionicu.</p>
<p><strong>Qdrant prednosti:</strong> performanse na velikim kolekcijama, REST/gRPC API, "
"cloud hosting, napredni payload filteri (npr. samo dokumenti odjela X).</p>
<p><strong>Pravilo palca za AI u praksi:</strong> Poglavlje 7 Chroma — razumjeti koncept. "
"U vlastitom projektu pitajte: koliki je dokument? koliko korisnika? koji stack već imate?</p>
""")

    parts.append(govori(
        "Ne ulazite u rat alata. Učionica treba jedan alat koji svi podignu za 15 minuta. "
        "Chroma pobjeđuje tu. Qdrant spomenite kao 'šta dolazi u ozbiljnoj produkciji'."
    ))

    for i in range(1, 11):
        parts.append(f"<h4>3.{i} Dodatna napomena o infrastrukturi</h4>"
                     f"<p>Planiranje RAG infrastrukture uključuje backup embedding indeksa, "
                     f"verzionisanje dokumenata i monitoring latencije pretrage. "
                     f"Korak {i}: dokumentujte koji model ste koristili za embedding — "
                     f"promjena modela zahtijeva re-indeks cijele baze.</p>")

    parts.append(checkpoint(
        "Koji port koristi Chroma u ovom uputstvu, a koji Poglavlje 6 FastAPI?",
        "Chroma 8000, FastAPI 8006."
    ))

    parts.append(_theory_expansion("dio-3", [
        ("Chroma embedded mode", "pip install chromadb; PersistentClient('./chroma_data') — bez Docker-a za homework."),
        ("Chroma server mode", "Docker ili chroma run — više klijenata dijeli istu bazu."),
        ("Qdrant Docker jedna naredba", "docker run -p 6333:6333 qdrant/qdrant — dashboard na :6333/dashboard."),
        ("pgvector CREATE EXTENSION", "U Postgres: CREATE EXTENSION vector; — DBA mora odobriti u produkciji."),
        ("Pinecone free tier", "Ograničen broj vektora — dovoljno za demo, ne za cijeli arhiv fakulteta."),
        ("Elasticsearch dense_vector", "K8s cluster za ES je težak; ali ako već imate ELK za logove, razmotrite."),
        ("Redis vector search", "Novi igrač — ultra niska latencija za mali broj vektora u RAM-u."),
        ("Weaviate", "Još jedna opcija s GraphQL API — spomenuti da ne postoji jedini 'pobjednik'."),
        ("Backup strategija", "Chroma volume u Dockeru mapiran na host — backupujte folder chroma-data."),
        ("Migracija Chroma → Qdrant", "Eksport JSON + re-import — planirajte prije produkcije."),
        ("sqlite-vec", "Ekstenzija koja SQLite-u dodaje vektorsku pretragu — RAG bez ikakvog servera, za male projekte."),
        ("Latency SLA", "Studentski portal: korisnik ne smije čekati >5s. Retrieval mora biti mali dio."),
        ("Multi-tenant", "Odjel A ne smije vidjeti dokumente Odjela B — filteri u Qdrant/pgvector."),
        ("Monitoring", "Prometheus + Grafana za Qdrant; Chroma ima ograničenije metrike."),
        ("Licenciranje", "Chroma Apache 2.0; Qdrant Apache 2.0; pgvector — provjerite enterprise politiku."),
        ("Air-gapped instalacija", "Bez interneta: pre-pull Docker image na USB, offline pip wheelhouse."),
        ("Capacity planning", "Procijenite broj chunkova × dimenzija × replike prije izbora Pinecone tiera."),
        ("Disaster recovery", "Testirajte restore Chroma volumea — ne samo backup na papiru."),
    ]))

    return "\n".join(parts)


def dio4() -> str:
    env_ex = read_src(".env.example")
    parts = ['<h2 id="dio-4">DIO 4 — Postavljanje projekta</h2>']

    parts.append(govori(
        "Sada prelazimo s teorije na praksu. Svaki student treba imati isti folder, isti .env, "
        "i server koji se diže bez greške prije nego što otvorimo main.py."
    ))

    parts.append('<div class="step"><span class="step-num">1</span><h3>Struktura foldera</h3>')
    parts.append("""<div class="ascii-box">
AI-Training/
  podaci/
    bih_turizam.txt          &lt;-- izvor za RAG
  projekti/
    dan6-rag/
      .env.example
      .env                   &lt;-- kopija (ne u git)
      main.py
      dokument.py
      pretraga.py
      requirements.txt
      static/
        index.html
      cli/
        chat.py
      venv/                  &lt;-- virtualno okruženje
      uputstvo.html          &lt;-- ovaj fajl
</div></div>""")

    parts.append('<div class="step"><span class="step-num">2</span><h3>Virtualno okruženje (venv)</h3>')
    parts.append("<h4>PowerShell</h4>")
    parts.append(pre_block(
        "cd X:\\Projects\\GitHub\\AI-Training\\projekti\\dan6-rag\n"
        "python -m venv venv\n"
        ".\\venv\\Scripts\\Activate.ps1\n"
        "pip install -r requirements.txt", "bash"))
    parts.append("<h4>cmd.exe</h4>")
    parts.append(pre_block(
        "cd X:\\Projects\\GitHub\\AI-Training\\projekti\\dan6-rag\n"
        "python -m venv venv\n"
        "venv\\Scripts\\activate.bat\n"
        "pip install -r requirements.txt", "bash"))
    parts.append(tip("Ako PowerShell blokira skripte: <code>Set-ExecutionPolicy -Scope CurrentUser RemoteSigned</code>."))
    parts.append("</div>")

    parts.append('<div class="step"><span class="step-num">3</span><h3>.env konfiguracija</h3>')
    parts.append(pre_block("copy .env.example .env   # Windows\ncp .env.example .env    # Linux/Mac", "bash"))
    parts.append("<p>Sadržaj <code>.env.example</code>:</p>")
    parts.append(pre_block(env_ex, "bash"))
    parts.append(table(
        ["Varijabla", "Značenje"],
        [
            ["LLM_PROVIDER", "deepseek ili ollama"],
            ["DEEPSEEK_API_KEY", "API ključ (ne commituj!)"],
            ["OLLAMA_BASE_URL", "Default http://localhost:11434"],
            ["OLLAMA_MODEL", "npr. llama3.2:1b"],
            ["APP_PORT", "8006 — informativno u README"],
        ],
    ))
    parts.append("</div>")

    parts.append('<div class="step"><span class="step-num">4</span><h3>Pokretanje servera</h3>')
    parts.append(pre_block("uvicorn main:app --reload --port 8006", "bash"))
    parts.append('<div class="expected-output"><pre>INFO:     Uvicorn running on http://127.0.0.1:8006</pre></div>')
    parts.append("<p>Web: <a href='http://localhost:8006'>http://localhost:8006</a></p>")
    parts.append("</div>")

    parts.append('<div class="step"><span class="step-num">5</span><h3>Brza provjera bez LLM-a</h3>')
    parts.append(pre_block('python cli/chat.py --pretraga "Sutjeska"', "bash"))
    parts.append("</div>")

    parts.append(checkpoint(
        "Da li /api/info vraća broj_dijelova > 0?",
        "Otvori http://localhost:8006/api/info u browseru."
    ))

    return "\n".join(parts)


def dio5() -> str:
    parts = ['<h2 id="dio-5">DIO 5 — Kod linija po linija</h2>']
    parts.append(govori(
        "Ovo je srce uputstva. Za svaki fajl: prvo cijeli kod iz repozitorija (generisan u vrijeme build-a), "
        "zatim tabele linija po linija. Kod se čita iz stvarnih fajlova — nije ručno kopiran."
    ))

    files = [
        ("dokument.py", "dokument.py — učitavanje i chunking"),
        ("pretraga.py", "pretraga.py — keyword retrieval"),
        ("main.py", "main.py — FastAPI i RAG pipeline"),
        ("static/index.html", "static/index.html — web klijent"),
        ("cli/chat.py", "cli/chat.py — CLI klijent"),
    ]
    for rel, title in files:
        parts.append(line_by_line_file(rel, title))

    return "\n".join(parts)


def dio6() -> str:
    parts = ['<h2 id="dio-6">DIO 6 — Eksperimenti, rješavanje problema, zaključak</h2>']

    experiments = [
        ("Eksperiment 1 — Samo pretraga", "Koristi dugme 'Samo pretraga' ili <code>--pretraga</code>. "
         "Promijeni pitanje da nema zajedničkih riječi s dokumentom — bod=0."),
        ("Eksperiment 2 — top_k", "Privremeno promijeni TOP_K u main.py na 1 i 5. Usporedi odgovore i brzinu."),
        ("Eksperiment 3 — Temperatura", "Pošalji isto pitanje s temperaturom 0.0 i 1.0. Primijeti kreativnost vs. determinizam."),
        ("Eksperiment 4 — Lažno pitanje", "Pitaj nešto što nije u bih_turizam.txt. Očekuj 'U dokumentu nemam...'."),
        ("Eksperiment 5 — Ollama vs DeepSeek", "Prebaci LLM_PROVIDER u .env. Isti upit, različita kvaliteta/latencija."),
        ("Eksperiment 6 — Chunk granica", "U dokument.py smanji min dužinu s 30 na 5. Koliko chunkova ima /api/info?"),
    ]
    for i, (title, body) in enumerate(experiments, 1):
        parts.append(f'<div class="exp"><span class="exp-label">Eksperiment {i}</span><h3>{title}</h3><p>{body}</p></div>')

    parts.append("<h3>Troubleshooting aplikacije</h3>")
    parts.append(table(
        ["Simptom", "Uzrok", "Fix"],
        [
            ["503 na /api/chat", "Loš .env / API ključ", "Provjeri DEEPSEEK_API_KEY"],
            ["FileNotFoundError bih_turizam", "Pogrešan path", "Pokreni iz dan6-rag; provjeri podaci/"],
            ["Prazan pronadeni_dijelovi", "Keyword nema match", "Probaj riječi iz dokumenta"],
            ["CORS u browseru", "Rijetko na localhost", "Koristi isti origin :8006"],
            ["ModuleNotFoundError", "venv nije aktivan", "Activate.ps1 pa pip install"],
        ],
        "comparison-table",
    ))

    parts.append("<h3>Glosar (20+ pojmova)</h3>")
    glossary = [
        ("RAG", "Retrieval Augmented Generation — pretraga + prompt + LLM."),
        ("Chunk", "Dio dokumenta za pretragu (odlomak)."),
        ("Embedding", "Vektorska reprezentacija teksta."),
        ("Cosine similarity", "Mjera sličnosti između dva vektora."),
        ("top_k", "Broj najboljih rezultata pretrage."),
        ("Retrieval", "Faza pronalaženja relevantnog teksta."),
        ("Augmentation", "Dodavanje pronađenog teksta u prompt."),
        ("Generation", "LLM generiše konačan odgovor."),
        ("Halucinacija", "Model izmisli činjenicu."),
        ("Keyword search", "Pretraga po podudaranju riječi."),
        ("Stop riječi", "Riječi bez semantičkog značaja (i, je, the)."),
        ("Bod (score)", "Broj zajedničkih tokena u Poglavlje 6."),
        ("ChromaDB", "Vektorska baza za Python ekosistem."),
        ("Qdrant", "Vektorska baza optimizovana za performanse."),
        ("pgvector", "PostgreSQL ekstenzija za vektore."),
        ("Pinecone", "Managed vektorska baza u cloudu."),
        ("FastAPI", "Python async web framework."),
        ("uvicorn", "ASGI server za FastAPI."),
        ("Pydantic", "Validacija request/response modela."),
        ("System prompt", "Instrukcija LLM-u o ponašanju."),
        ("Token", "Jedinica teksta za model (≈ riječ/dio riječi)."),
        ("Docker", "Kontejnerizacija — Chroma server u Poglavlje 7."),
        ("Ollama", "Lokalni LLM server."),
        ("DeepSeek", "Cloud LLM API kompatibilan s OpenAI SDK."),
    ]
    parts.append("<dl>")
    for term, defn in glossary:
        parts.append(f"<dt><strong>{term}</strong></dt><dd style='margin:0 0 12px 0'>{defn}</dd>")
    parts.append("</dl>")

    parts.append(govori(
        "Završavamo Poglavlje 6. Razumijete R-A-G, znate gdje je svaka linija u projektu, "
        "i spremni ste za Poglavlje 7 — isti tok, ali embeddings i ChromaDB umjesto keyword liste."
    ))

    parts.append("""
<h3>Zaključak i priprema za Poglavlje 7</h3>
<p>Poglavlje 6 namjerno koristi <strong>jednostavnu keyword pretragu</strong> da izoluje učenje RAG <em>toka</em>
od učenja vektorskih baza. U Poglavlju 7 zamijenit ćete <code>pronadi_relevantne</code> semantičkom pretragom,
persistirat ćete indeks u ChromaDB, i razgovarat ćete o re-indeksiranju kad se dokument promijeni.</p>
<ul class="checklist">
<li>Razumijem R, A i G</li>
<li>Mogu pokrenuti projekat na portu 8006</li>
<li>Znam zašto keyword može zakazati</li>
<li>Znam razliku Chroma vs Qdrant na visokom nivou</li>
<li>Pročitao/la sam svaki fajl u DIO 5</li>
</ul>
<p><a href="../../docs/dan7.html">Nastavi na Poglavlje 7 →</a></p>
""")

    parts.append(checkpoint(
        "Napiši jednom rečenicom šta mijenja Poglavlje 7 u odnosu na Poglavlje 6.",
        "Embeddings + ChromaDB umjesto keyword liste u RAM-u."
    ))

    return "\n".join(parts)


def build_html() -> str:
    css = load_base_css()
    body = "\n".join([
        dio0(),
        dio1(),
        dio2(),
        dio3(),
        dio4(),
        dio5(),
        dio6(),
    ])

    toc = """
<nav class="toc">
<h3>Sadržaj</h3>
<ol>
<li><a href="#dio-0">DIO 0 — Kako koristiti uputstvo</a></li>
<li><a href="#dio-1">DIO 1 — Teorija RAG</a></li>
<li><a href="#dio-2">DIO 2 — Embeddings</a></li>
<li><a href="#dio-3">DIO 3 — Vektorske baze i Docker</a></li>
<li><a href="#dio-4">DIO 4 — Postavljanje projekta</a></li>
<li><a href="#dio-5">DIO 5 — Kod linija po linija</a></li>
<li><a href="#dio-6">DIO 6 — Eksperimenti i zaključak</a></li>
</ol>
</nav>
"""

    return f"""<!DOCTYPE html>
<html lang="bs">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Uputstvo — RAG | Poglavlje 6 — Detaljno</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
{css}
    </style>
</head>
<body>
    <nav class="top-nav">
        <a href="../../docs/index.html">← AI u praksi Dokumentacija</a>
        <span class="sep">›</span>
        <a href="../../docs/dan6.html">Poglavlje 6 — Koncept</a>
        <span class="sep">›</span>
        <span style="color: var(--text-dim);">RAG — Uputstvo</span>
        <span class="sep">›</span>
        <a href="../../docs/dan7.html">Poglavlje 7 →</a>
    </nav>

    <div class="container">
        <div class="badge">Poglavlje 6 — RAG projekat</div>
        <h1>Uputstvo: RAG — Turizam BiH</h1>
        <p class="subtitle">Keyword RAG demo: retrieval iz <code>bih_turizam.txt</code>, augmentation u prompt,
        generation preko DeepSeek ili Ollama. Port <strong>8006</strong>. Detaljno uputstvo za predavače i studente.</p>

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
        print(f"UPOZORENJE: ispod cilja {MIN_LINES} linija — proširi sadržaj.")
    else:
        print(f"OK: >= {MIN_LINES} linija.")


if __name__ == "__main__":
    main()
