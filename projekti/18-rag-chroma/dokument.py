"""
Učitavanje i dijeljenje dokumenta za RAG sa Chromom.

Ovaj fajl NE radi pretragu. Samo pripremi tekst:
  1. pročita TXT ili PDF
  2. isiječe ga na odlomke (chunkove)
  3. te odlomke kasnije chroma_indeks.py pretvara u vektore

Zašto odlomci? Embedding model i Chroma rade bolje nad kraćim
pasusima nego nad cijelim PDF-om odjednom. Kad student pita
nešto o backupu, želimo vratiti taj pasus, ne cijeli dokument.
"""

from pathlib import Path

from pypdf import PdfReader

# Podrazumijevani dokument. Isti TXT kao u 16-rag-pdf,
# da se keyword i embedding pretraga mogu uporediti.
DOKUMENT_PATH = (
    Path(__file__).resolve().parent.parent.parent / "podaci" / "svakodnevni_zivot.txt"
)


def ucitaj_pdf(putanja: Path) -> str:
    """
    Iz PDF-a izvuče tekstualni sloj, stranicu po stranicu.
    Ako je PDF samo skenirana slika, extract_text() vrati prazno.
    Ovaj projekat OCR ne radi.
    """
    reader = PdfReader(str(putanja))
    stranice = [stranica.extract_text() or "" for stranica in reader.pages]
    return _pdf_u_odlomke("\n".join(stranice))


def _pdf_u_odlomke(sirovi: str) -> str:
    """
    pypdf često vrati jedan newline između redova, bez praznog reda.
    TXT se dijeli po praznom redu, pa PDF prvo pretvaramo u isti oblik.
    Kratki red bez tačke tretiramo kao naslov novog odlomka.
    """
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


def ucitaj_dokument(putanja: Path = DOKUMENT_PATH) -> str:
    """Čita .txt ili .pdf i vraća cijeli tekst kao jedan string."""
    if not putanja.exists():
        raise FileNotFoundError(f"Dokument nije pronađen: {putanja}")
    if putanja.suffix.lower() == ".pdf":
        return ucitaj_pdf(putanja)
    return putanja.read_text(encoding="utf-8")


def podijeli_na_dijelove(tekst: str) -> list[str]:
    """
    Dijeli tekst na odlomke po praznom redu.
    Preskače NAPOMENA blokove i odlomke kraće od 30 znakova,
    jer takvi komadi rijetko nose koristan odgovor.
    """
    dijelovi: list[str] = []
    for blok in tekst.split("\n\n"):
        blok = blok.strip()
        if not blok:
            continue
        if blok.startswith("NAPOMENA:"):
            continue
        if len(blok) < 30:
            continue
        dijelovi.append(blok)
    return dijelovi


def postavi_dokument(putanja: Path) -> list[str]:
    """
    Učita novi TXT ili PDF i zamijeni odlomke u memoriji.
    Upload stranica zove ovu funkciju, a zatim main.py ponovo
    indeksira odlomke u Chroma.
    """
    global DOKUMENT_PATH, DIJELOVI
    tekst = ucitaj_dokument(putanja)
    dijelovi = podijeli_na_dijelove(tekst)
    if not dijelovi:
        raise ValueError(
            "Iz dokumenta nije izvučen nijedan odlomak. "
            "Ako je PDF skeniran, tekst se ne može označiti i ovaj primjer ga ne čita."
        )
    DOKUMENT_PATH = putanja
    DIJELOVI = dijelovi
    return DIJELOVI


# Pri importu odmah učitamo podrazumijevani dokument.
# Chroma indeksiranje radi main.py pri startu servera, ne ovaj fajl.
DIJELOVI = podijeli_na_dijelove(ucitaj_dokument(DOKUMENT_PATH))
