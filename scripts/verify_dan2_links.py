"""Verify dan2.html and uputstvo links."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def check_file(html_path: Path, base_for_rel: Path):
    text = html_path.read_text(encoding="utf-8")
    ids = set(re.findall(r'id="([^"]+)"', text))
    broken = sorted({m.group(1) for m in re.finditer(r'href="#([^"]+)"', text) if m.group(1) not in ids})
    missing = []
    for m in re.finditer(r'href="(\.\./[^"]+)"', text):
        target = (html_path.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append(m.group(1))
    return broken, missing

dan2 = ROOT / "docs" / "dan2.html"
b, m = check_file(dan2, ROOT / "docs")
print(f"dan2.html ({len(dan2.read_text(encoding='utf-8').splitlines())} lines)")
print("  broken anchors:", b or "none")
print("  missing files:", m or "none")

for rel in [
    "projekti/dan2-saljivi-asistent/uputstvo.html",
    "projekti/dan2-kviz-majstor/uputstvo.html",
    "projekti/dan2-film-chat/uputstvo.html",
]:
    p = ROOT / rel
    b, m = check_file(p, p.parent)
    print(f"{rel} ({len(p.read_text(encoding='utf-8').splitlines())} lines)")
    print("  broken anchors:", b or "none")
    print("  missing files:", m or "none")

# Check dan2 uputstvo targets exist
dan2_text = dan2.read_text(encoding="utf-8")
for href in re.findall(r'href="(\.\./projekti/[^"]+)"', dan2_text):
    t = (ROOT / "docs" / href).resolve()
    if not t.exists():
        print("dan2 -> missing:", href)
