"""
Učitavanje i dijeljenje dokumenta za RAG.
Čita jedan .txt ili .pdf fajl i dijeli ga na odlomke (chunkove).
"""

from pathlib import Path

from pypdf import PdfReader

# Jedan opšti dokument, bez vezivanja za jednu državu.
# Za PDF demonstraciju zamijenite ime fajla sa "digitalni_alati.pdf".
DOKUMENT_PATH = (
    Path(__file__).resolve().parent.parent.parent / "podaci" / "svakodnevni_zivot.txt"
)


def ucitaj_pdf(putanja: Path) -> str:
    """Iz PDF-a izvuče tekstualni sloj. Skenirani PDF bez teksta vraća prazan string."""
    reader = PdfReader(str(putanja))
    stranice = [stranica.extract_text() or "" for stranica in reader.pages]
    return _pdf_u_odlomke("\n".join(stranice))


def _pdf_u_odlomke(sirovi: str) -> str:
    """
    pypdf često vraća jedan newline između redova.
    Ovdje se redovi spoje u odlomke, da chunking radi kao kod .txt fajla.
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
        # Kratki red bez tačke tretiramo kao naslov novog odlomka.
        if trenutni and len(linija) < 40 and not linija.endswith("."):
            blokovi.append(" ".join(trenutni))
            trenutni = [linija]
        else:
            trenutni.append(linija)
    if trenutni:
        blokovi.append(" ".join(trenutni))
    return "\n\n".join(blokovi)


def ucitaj_dokument(putanja: Path = DOKUMENT_PATH) -> str:
    """Čita .txt ili .pdf i vraća tekst kao jedan string."""
    if not putanja.exists():
        raise FileNotFoundError(f"Dokument nije pronađen: {putanja}")
    if putanja.suffix.lower() == ".pdf":
        return ucitaj_pdf(putanja)
    return putanja.read_text(encoding="utf-8")


def podijeli_na_dijelove(tekst: str) -> list[str]:
    """
    Dijeli tekst na odlomke po praznom redu.
    Preskače NAPOMENA blokove i prekratke odlomke.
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
    """Učita novi TXT ili PDF i zamijeni odlomke u memoriji. Koristi ga upload stranica."""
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


# CLI učitava istu listu odlomaka kao web server.
DIJELOVI = podijeli_na_dijelove(ucitaj_dokument(DOKUMENT_PATH))
