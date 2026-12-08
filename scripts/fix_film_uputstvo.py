"""Fix HTML issues in expanded film uputstvo."""
import re
from pathlib import Path

UPUTSTVO = Path(__file__).resolve().parent.parent / "projekti" / "dan2-film-chat" / "uputstvo.html"

def main():
    text = UPUTSTVO.read_text(encoding="utf-8")
    text = text.replace("<code >", "<code>")
    text = re.sub(r"<div pre>", "<pre class=\"ascii-box\">", text)
    text = re.sub(r"</div>\s*(?=<div class=\"step\">)", "</pre>\n", text, count=0)
    # Fix orphaned shortcut remnant
    text = re.sub(
        r"\n          <p>\s*Ako želite preskočiti ručno kreiranje.*?</div>\s*\n\n          <div class=\"step\">",
        "\n\n          <div class=\"step\">",
        text,
        flags=re.DOTALL,
    )
    # Reorder: move pokretanje header after notebook section
    pokretanje_h2 = '<h2 id="pokretanje">Pokretanje i testiranje (gotov projekat)</h2>\n        \n'
    if text.count(pokretanje_h2) == 1:
        text = text.replace(pokretanje_h2, "")
        marker = '<div class="step">\n            <h2><span class="step-number">1</span> Ulazak u projekat'
        text = text.replace(
            marker,
            pokretanje_h2 + marker,
        )
    UPUTSTVO.write_text(text, encoding="utf-8")
    print("Fixed uputstvo HTML issues")

if __name__ == "__main__":
    main()
