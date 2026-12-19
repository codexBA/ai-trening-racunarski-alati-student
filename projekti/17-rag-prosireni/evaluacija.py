"""
Evaluacija RAG pretrage — testira kvalitetu keyword retrievala.

Pokreni: python evaluacija.py

Ovaj fajl pokazuje gdje keyword pretraga radi dobro,
a gdje zakazuje (sinonimi, parafraze). Služi kao motivacija
za prelazak na embeddings.
"""

from dokument import DIJELOVI
from pretraga import pronadi_relevantne

# Zlatni standard: pitanja za koja unaprijed znamo šta bi trebalo da se nađe.
TEST_PITANJA = [
    {
        "pitanje": "Zašto javni Wi-Fi nije isto što i kućna mreža?",
        "ocekivano": "Wi-Fi",
        "komentar": "direktan keyword match — svakodnevni_zivot.txt",
    },
    {
        "pitanje": "Šta radi univerzitetska biblioteka?",
        "ocekivano": "bibliotek",
        "komentar": "ključna riječ biblioteka",
    },
    {
        "pitanje": "Šta je DNS?",
        "ocekivano": "DNS",
        "komentar": "internet_osnove.txt — drugi txt dokument",
    },
    {
        "pitanje": "Čemu služi dvofaktorska prijava?",
        "ocekivano": "Dvofaktorska",
        "komentar": "internet_osnove.txt",
    },
    {
        "pitanje": "Šta je backup?",
        "ocekivano": "backup",
        "komentar": "PDF dokument digitalni_alati.pdf",
    },
    {
        "pitanje": "Zašto se seminarski rad predaje kao PDF?",
        "ocekivano": "PDF",
        "komentar": "PDF — izgled stranice ostaje isti",
    },
    {
        "pitanje": "Kako formula u tabeli računa prosjek?",
        "ocekivano": "prosjek",
        "komentar": "PDF — tabela i proračun",
    },
    {
        "pitanje": "Zašto mjesečna karta može biti jeftinija?",
        "ocekivano": "Mjesečna",
        "komentar": "javni prevoz",
    },
    # Primjeri gdje keyword zakazuje:
    {
        "pitanje": "alat za slajdove",
        "ocekivano": "Prezentacija",
        "komentar": "SLAB: sinonim — slajdove nije isto što i Prezentacija",
    },
    {
        "pitanje": "zašto ne koristiti istu šifru svuda",
        "ocekivano": "lozink",
        "komentar": "SLAB: šifra nije ista riječ kao lozinka",
    },
    {
        "pitanje": "kako vratiti stariju verziju dokumenta",
        "ocekivano": "Historija",
        "komentar": "SLAB: parafraza — historija verzija nije u pitanju",
    },
]


def evaluiraj():
    """Pokreće testove i ispisuje rezultate. Testira samo R korak, bez LLM-a."""
    izvori = sorted({d["izvor"] for d in DIJELOVI})
    print("Evaluacija RAG pretrage")
    print(f"  {len(DIJELOVI)} odlomaka iz {len(izvori)} dokumenata: {', '.join(izvori)}")
    print(f"  {len(TEST_PITANJA)} test pitanja\n")

    tacni = 0
    for t in TEST_PITANJA:
        rez = pronadi_relevantne(t["pitanje"], DIJELOVI, top_k=3)
        pogodak = any(
            t["ocekivano"].lower() in r["tekst"].lower() for r in rez
        )
        status = "OK" if pogodak else "PROMASAJ"
        if pogodak:
            tacni += 1

        print(f"  [{status}] '{t['pitanje']}'")
        if rez:
            print(f"         bod={rez[0]['bod']}  izvor={rez[0]['izvor']}  ({t['komentar']})")
        else:
            print(f"         (nema rezultata)  ({t['komentar']})")

    print(f"\nRezultat: {tacni}/{len(TEST_PITANJA)} ({100 * tacni // len(TEST_PITANJA)}%)")

    if tacni < len(TEST_PITANJA):
        print("\nPromašaji su očekivani — keyword ne razumije sinonime ni parafraze.")
        print("Embeddings rješavaju ovaj problem jer traže slično značenje, ne samo iste riječi.")


if __name__ == "__main__":
    evaluiraj()
