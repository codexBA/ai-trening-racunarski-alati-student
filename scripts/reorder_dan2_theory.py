"""Reorder dan2.html: theory sections before project blocks."""
import re
from pathlib import Path

DAN2 = Path(__file__).resolve().parent.parent / "docs" / "dan2.html"

THEORY_IDS = [
    "most-dan1-dan2", "arhitektura-chat", "chat-llm", "temperatura-chat",
    "system-prompt", "prompting", "json-baza", "json-output", "rag-lite",
    "chat-vs-json-endpoint", "usporedba-modela",
]
PROJECT_IDS = [
    "zasto-tri-projekta", "blok1", "blok1a-saljivi", "blok1b-kviz", "blok3",
    "blok3b", "blok4", "blok5", "blok6",
]
PREFIX_IDS = ["mapa-dana", "satnica", "blok0-preduslovi"]
SUFFIX_IDS = ["troubleshooting", "vjezbe", "pojmovnik", "resursi"]

TEORIJA_UVOD = '''
        <section id="teorija-uvod">
          <h2>Teorija — chat, uloge i historija (pročitajte prije projekata)</h2>
          <p>
            Poglavlje 2 uvodi tri velike ideje koje morate razumjeti <em>prije</em> nego što otvorite VS Code:
            <strong>messages array</strong> (chat API), <strong>uloge poruka</strong> (<code>system</code>, <code>user</code>, <code>assistant</code>)
            i <strong>stateless historiju</strong> (model ne pamti — vi šaljete cijeli zapisnik).
          </p>

          <div class="info-box tip">
            <div class="info-box-title">Preporučeni redoslijed čitanja</div>
            <ol>
              <li><a href="#chat-llm">Chat API i historija</a> — messages, stateless API, trošak historije</li>
              <li><a href="#system-prompt">System prompt</a> — uloga, persone, granice ponašanja</li>
              <li><a href="#prompting">Prompting</a> — zero-shot, few-shot, chain-of-thought</li>
              <li><a href="#json-output">JSON output</a> — strukturirani odgovori (za Kviz i Film Chat)</li>
              <li><a href="#usporedba-modela">Usporedba modela</a> — DeepSeek, GPT-4o, Ollama</li>
              <li>Zatim: <a href="#zasto-tri-projekta">projekti</a> i hands-on uputstva</li>
            </ol>
          </div>

          <div class="ascii-diagram">TOK UČENJA — TEORIJA → PRAKSA

  TEORIJA (ovaj dokument)              PRAKSA (projekti + uputstva)
  ───────────────────────              ─────────────────────────────
  1. Chat API + uloge poruka    →      Šaljivi Asistent (2 poruke, persona)
  2. System prompt + temperatura →     Šaljivi Asistent (eksperimenti)
  3. JSON output + Pydantic     →      Kviz Majstor
  4. Historija + tokeni         →      Film Chat (sve zajedno + CLI)
          </div>

          <div class="checkpoint-box">
            <strong>Kontrolna tačka teorije:</strong> Možete objasniti razliku <code>system</code> / <code>user</code> / <code>assistant</code>,
            zašto API ne pamti razgovor, i zašto input tokeni rastu sa historijom — prije nego pokrenete port 8017.
          </div>
        </section>
'''

READING_ORDER = '''          <h3>Redoslijed čitanja (dokument)</h3>
          <ol>
            <li><a href="#blok0-preduslovi">Blok 0</a> — preduslovi</li>
            <li><strong>Teorija</strong> — <a href="#teorija-uvod">uvod</a>, zatim <a href="#chat-llm">chat &amp; historija</a> → <a href="#system-prompt">system prompt</a> → <a href="#prompting">prompting</a> → <a href="#json-output">JSON</a> → <a href="#usporedba-modela">modeli</a></li>
            <li><a href="#zasto-tri-projekta">Zašto tri projekta</a> — mapa prakse</li>
            <li><a href="#blok1a-saljivi">Blok 1A</a> → <a href="#blok1b-kviz">1B</a> → <a href="#blok3">3</a> — koncept kartice + link na uputstva</li>
            <li><a href="#blok3b">Blok 3B</a> / <a href="#blok4">Notebook</a> — CLI i Jupyter</li>
            <li><a href="#blok5">Vježbe</a> i <a href="#blok6">refleksija</a></li>
          </ol>
          <p class="text-dim" style="color:var(--text-dim);font-size:0.95em;">
            <strong>Na predavanju</strong> redoslijed sati može biti drugačiji (projekti ujutro, teorija poslije ručka) — vidi <a href="#satnica">satnicu</a>.
            Pri samostalnom učenju uvijek prvo pročitajte teoriju.
          </p>'''


def extract_sections(html: str) -> dict[str, str]:
    pattern = re.compile(
        r'(\s*<section id="([^"]+)">.*?</section>)',
        re.DOTALL,
    )
    sections = {}
    for m in pattern.finditer(html):
        sections[m.group(2)] = m.group(1)
    return sections


def main():
    html = DAN2.read_text(encoding="utf-8")
    sections = extract_sections(html)

    missing = [sid for sid in PREFIX_IDS + THEORY_IDS + PROJECT_IDS + SUFFIX_IDS if sid not in sections]
    if missing:
        raise SystemExit(f"Missing sections: {missing}")

    # Split around first section
    start = html.find('<section id="mapa-dana">')
    end_marker = "\n        <nav class=\"chapter-nav\""
    end = html.find(end_marker)
    if start == -1 or end == -1:
        raise SystemExit("Could not find content boundaries")

    head = html[:start]
    tail = html[end:]

    ordered = []
    for sid in PREFIX_IDS:
        ordered.append(sections[sid])
    ordered.append(TEORIJA_UVOD.strip())
    for sid in THEORY_IDS:
        ordered.append(sections[sid])
    for sid in PROJECT_IDS:
        ordered.append(sections[sid])
    for sid in SUFFIX_IDS:
        ordered.append(sections[sid])

    body = "\n".join(ordered) + "\n"

    # Update reading order in mapa-dana
    old_reading = re.search(
        r'          <h3>Redoslijed čitanja</h3>.*?</ol>',
        sections["mapa-dana"],
        re.DOTALL,
    )
    if old_reading:
        new_mapa = sections["mapa-dana"].replace(old_reading.group(0), READING_ORDER.rstrip())
        body = body.replace(sections["mapa-dana"], new_mapa, 1)

    # Update info box about docs usage
    body = body.replace(
        "<strong><code>docs/dan2.html</code></strong> (ovaj dokument) — teorija, zašto radimo projekte, ključni koncepti.",
        "<strong><code>docs/dan2.html</code></strong> (ovaj dokument) — prvo teorija (chat, uloge, historija), zatim koncepti projekata.",
        1,
    )

    # Add satnica note after table
    satnica_note = '''
          <div class="info-box tip">
            <div class="info-box-title">Satnica vs. redoslijed dokumenta</div>
            <p>
              U ovom HTML dokumentu teorija je <strong>na početku</strong> (prije projekata) — pogodno za samostalno učenje.
              Na uživo predavanju predavač može prvo voditi hands-on projekte (1A, 1B), a teoriju produbiti poslije ručka.
              Oba pristupa su validna; bitno je da prije Filma Chata razumijete <a href="#chat-llm">historiju i uloge</a>.
            </p>
          </div>'''
    if "Satnica vs. redoslijed dokumenta" not in body:
        body = body.replace(
            "        </section>\n        <section id=\"blok0-preduslovi\">",
            satnica_note + "\n        </section>\n        <section id=\"blok0-preduslovi\">",
            1,
        )

    DAN2.write_text(head + body + tail, encoding="utf-8")
    print("Reordered dan2.html — theory before projects")
    print("Section order:", PREFIX_IDS + ["teorija-uvod"] + THEORY_IDS + PROJECT_IDS + SUFFIX_IDS)


if __name__ == "__main__":
    main()
