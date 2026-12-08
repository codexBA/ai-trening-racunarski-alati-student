"""Expand dan2-film-chat/uputstvo.html with build content from git dan2.html."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPUTSTVO = ROOT / "projekti" / "dan2-film-chat" / "uputstvo.html"


def git_dan2() -> str:
    r = subprocess.run(
        ["git", "show", "HEAD:docs/dan2.html"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout


def extract_section(html: str, section_id: str) -> str:
    m = re.search(
        rf'<section id="{re.escape(section_id)}">(.*?)</section>',
        html,
        re.DOTALL,
    )
    return m.group(1) if m else ""


def strip_docs_classes(inner: str) -> str:
    """Convert docs markup to uputstvo markup."""
    inner = inner.replace('class="step-card"', 'class="step"')
    inner = inner.replace('class="step-header"', '')
    inner = inner.replace('<span class="step-number">', '<span class="step-number">')
    inner = inner.replace('class="info-box tip"', 'class="alert alert-info"')
    inner = inner.replace('class="info-box warning"', 'class="alert alert-warning"')
    inner = inner.replace('class="checkpoint-box"', 'class="alert alert-success"')
    inner = inner.replace('class="ascii-diagram"', 'pre')
    inner = re.sub(r'<div class="info-box-title">([^<]+)</div>', r'<h4>\1</h4>', inner)
    inner = re.sub(r'class="language-\w+"', '', inner)
    return inner


def build_gradnja_section(git_html: str) -> str:
    blok3 = extract_section(git_html, "blok3")
    # Remove shortcut box at start - keep from step 1
    blok3 = re.sub(r'<div class="info-box tip">.*?Shortcut.*?</div>\s*', "", blok3, flags=re.DOTALL)
    blok3 = strip_docs_classes(blok3)
    blok3 = re.sub(r"<h2>.*?</h2>\s*", "", blok3, count=1)
    blok3 = re.sub(r"<p>\s*Sada kada ste.*?</p>\s*", "", blok3, flags=re.DOTALL)

    return f"""
    <h2 id="gradnja">Gradnja od nule — korak po korak</h2>
    <p>
      Sljedeći koraci vode kroz kreiranje <code>dan2-film-chat</code> u VS Code-u.
      Ako projekat već postoji u repou, možete preskočiti na <a href="#pokretanje">pokretanje</a>.
    </p>
    {blok3}
"""


def build_cli_section(git_html: str) -> str:
    inner = extract_section(git_html, "blok3b")
    inner = strip_docs_classes(inner)
    inner = re.sub(r"<h2>.*?</h2>\s*", "", inner, count=1)
    return f"""
    <h2 id="cli">CLI aplikacije — chat_client.py i json_extractor.py</h2>
    {inner}
"""


def build_notebook_section(git_html: str) -> str:
    inner = extract_section(git_html, "blok4")
    inner = strip_docs_classes(inner)
    inner = re.sub(r"<h2>.*?</h2>\s*", "", inner, count=1)
    return f"""
    <h2 id="notebook">Jupyter notebook — korak po korak</h2>
    {inner}
"""


def build_api_section() -> str:
    return """
    <h2 id="api">API dokumentacija</h2>
    <table>
      <thead><tr><th>Metoda</th><th>Putanja</th><th>Svrha</th></tr></thead>
      <tbody>
        <tr><td>GET</td><td><code>/</code></td><td>Web UI (index.html)</td></tr>
        <tr><td>GET</td><td><code>/api/filmovi</code></td><td>Lista svih filmova</td></tr>
        <tr><td>GET</td><td><code>/api/filmovi/{id}</code></td><td>Jedan film po ID-u</td></tr>
        <tr><td>POST</td><td><code>/api/chat</code></td><td>Chat s historijom — šalje cijeli <code>poruke</code> niz</td></tr>
        <tr><td>POST</td><td><code>/api/preporuci</code></td><td>Strukturirana JSON preporuka</td></tr>
      </tbody>
    </table>
    <p>Interaktivna dokumentacija: <code>http://localhost:8002/docs</code> (Swagger UI).</p>
    <h3>Primjer POST /api/chat</h3>
    <pre><code>{
  "poruke": [{"role": "user", "content": "Preporuči dramu."}],
  "temperature": 0.7
}</code></pre>
    <h3>Primjer POST /api/preporuci</h3>
    <pre><code>{
  "zanr": "drama",
  "raspolozenje": "opusteno",
  "max_trajanje_min": 120
}</code></pre>
"""


def build_toc() -> str:
    return """
    <nav style="background:rgba(0,0,0,0.25);border:1px solid #334155;border-radius:10px;padding:16px 20px;margin:24px 0;">
      <strong style="color:#93c5fd;">Sadržaj</strong>
      <ol style="margin:10px 0 0 20px;columns:2;">
        <li><a href="#gradnja" style="color:#60a5fa;">Gradnja od nule</a></li>
        <li><a href="#pokretanje" style="color:#60a5fa;">Pokretanje i test</a></li>
        <li><a href="#api" style="color:#60a5fa;">API dokumentacija</a></li>
        <li><a href="#cli" style="color:#60a5fa;">CLI alati</a></li>
        <li><a href="#notebook" style="color:#60a5fa;">Jupyter notebook</a></li>
        <li><a href="#stateless" style="color:#60a5fa;">Stateless API</a></li>
      </ol>
    </nav>
"""


def main():
    git_html = git_dan2()
    current = UPUTSTVO.read_text(encoding="utf-8")

    # Update title
    current = current.replace(
        "Detaljno Uputstvo za Predavača",
        "Detaljno Uputstvo — korak po korak",
    )

    # Insert TOC after h1 block (after first alert-narrator we'll insert gradnja before old steps)
    if 'id="gradnja"' not in current:
        gradnja = build_gradnja_section(git_html)
        api = build_api_section()
        cli = build_cli_section(git_html)
        notebook = build_notebook_section(git_html)
        toc = build_toc()

        # Mark pokretanje section
        current = current.replace(
            '<div class="step">\n            <h2><span class="step-number">1</span> Ulazak u projekat',
            f'{toc}\n        <h2 id="pokretanje">Pokretanje i testiranje (gotov projekat)</h2>\n        {gradnja}\n        {api}\n        {cli}\n        {notebook}\n        <div class="step">\n            <h2><span class="step-number">1</span> Ulazak u projekat',
        )

    # Add id to stateless section
    current = current.replace(
        '<h2><span class="step-number">8</span> Kako ovo radi ispod haube',
        '<h2 id="stateless"><span class="step-number">8</span> Kako ovo radi ispod haube',
    )

    UPUTSTVO.write_text(current, encoding="utf-8")
    print(f"Expanded uputstvo: {len(current.splitlines())} lines")


if __name__ == "__main__":
    main()
