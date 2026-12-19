"""
Učitavanje više dokumenata za RAG.

Učitava opšte .txt i .pdf fajlove iz podaci/.
Fajlovi čije ime počinje sa bih_ se preskaču, da vježba ostane univerzalna.
Uz svaki odlomak pamti se ime izvornog fajla.
"""

from pathlib import Path

from pypdf import PdfReader

PODACI_DIR = Path(__file__).resolve().parent.parent.parent / "podaci"


def _koristi_fajl(putanja: Path) -> bool:
    """BiH tekstovi ostaju u folderu za druge vježbe, ali ovaj RAG ih ne učitava."""
    return not putanja.name.lower().startswith("bih_")


def _pdf_u_odlomke(sirovi: str) -> str:
    """pypdf često vraća jedan newline; ovdje se redovi spoje u odlomke."""
    blokovi: list[str] = []
    trenutni: list[str] = []
    for linija in sirovi.splitlines():
        linija = " ".join(linija.split())
        if not linija:
            if trenutni:
                blokovi.append(" ".join(trenutni))
                trenutni = []
            continue
        if trenutni and len(linija) < 40 and not linija.endswith("."):
            blokovi.append(" ".join(trenutni))
            trenutni = [linija]
        else:
            trenutni.append(linija)
    if trenutni:
        blokovi.append(" ".join(trenutni))
    return "\n\n".join(blokovi)


def ucitaj_pdf(putanja: Path) -> str:
    """
    Iz PDF-a izvuče tekstualni sloj.
    Skenirani PDF bez teksta vraća prazan string — takav fajl ovaj primjer ne čita.
    """
    reader = PdfReader(str(putanja))
    stranice = [stranica.extract_text() or "" for stranica in reader.pages]
    return _pdf_u_odlomke("\n".join(stranice))


def _dodaj_odlomke(dijelovi: list[dict], tekst: str, izvor: str) -> None:
    for blok in tekst.split("\n\n"):
        blok = blok.strip()
        if not blok:
            continue
        if blok.startswith("NAPOMENA:"):
            continue
        if len(blok) < 30:
            continue
        dijelovi.append({
            "tekst": blok,
            "izvor": izvor,
            "redni_broj": len(dijelovi) + 1,
        })


def ucitaj_sve_dokumente(folder: Path = PODACI_DIR) -> list[dict]:
    """Učitava .txt i .pdf fajlove i dijeli ih na odlomke s izvorom."""
    if not folder.exists():
        raise FileNotFoundError(f"Folder nije pronađen: {folder}")

    dijelovi: list[dict] = []

    for txt_path in sorted(folder.glob("*.txt")):
        if not _koristi_fajl(txt_path):
            continue
        _dodaj_odlomke(dijelovi, txt_path.read_text(encoding="utf-8"), txt_path.name)

    for pdf_path in sorted(folder.glob("*.pdf")):
        if not _koristi_fajl(pdf_path):
            continue
        _dodaj_odlomke(dijelovi, ucitaj_pdf(pdf_path), pdf_path.name)

    return dijelovi


DIJELOVI = ucitaj_sve_dokumente()
