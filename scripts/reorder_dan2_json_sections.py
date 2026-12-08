import re
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "docs" / "dan2.html"
html = p.read_text(encoding="utf-8")


def extract(sid):
    m = re.search(rf'(\s*<section id="{sid}">.*?</section>)', html, re.DOTALL)
    if not m:
        raise ValueError(sid)
    return m.group(1)


json_baza = extract("json-baza")
rag = extract("rag-lite")
chat_json = extract("chat-vs-json-endpoint")
json_out = extract("json-output")

for sid in ["json-baza", "rag-lite", "chat-vs-json-endpoint", "json-output"]:
    html = re.sub(
        rf'\s*<section id="{sid}">.*?</section>',
        "",
        html,
        count=1,
        flags=re.DOTALL,
    )

insert = json_baza + json_out + rag + chat_json
html = html.replace(
    '<section id="usporedba-modela">',
    insert + "\n\n        <section id=\"usporedba-modela\">",
)

p.write_text(html, encoding="utf-8")
print("Reordered json sections")
