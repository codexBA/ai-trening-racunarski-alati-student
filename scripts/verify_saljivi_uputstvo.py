"""Verify saljivi uputstvo anchors."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "projekti/dan2-saljivi-asistent/uputstvo.html"
text = p.read_text(encoding="utf-8")
ids = set(re.findall(r'id="([^"]+)"', text))
broken = sorted({m.group(1) for m in re.finditer(r'href="#([^"]+)"', text) if m.group(1) not in ids})
print(f"lines: {len(text.splitlines())}")
print("broken anchors:", broken or "none")
