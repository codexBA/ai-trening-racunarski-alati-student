"""
CLI (Command Line Interface) za RAG chat.
Omogućava korištenje RAG logike iz terminala, bez potrebe za pokretanjem web servera (main.py).
Koristi postojeće funkcije iz main.py modula tako da izbjegava dupliranje koda.

Primjeri korištenja iz komandne linije:
  python cli/chat.py --pretraga "biblioteka"        # Samo pretražuje i ispisuje odlomke
  python cli/chat.py --poruka "Zašto javni Wi-Fi nije isto što i kućna mreža?" # Pita pitanje, daje jedan LLM odgovor i izlazi
  python cli/chat.py                                # Pokreće interaktivni chat loop u terminalu
"""

import argparse
import asyncio
import os
import sys

from dotenv import load_dotenv

# Učitavanje enviroment varijabli iz roditeljskog direktorija (gdje se nalazi .env)
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

# Dodavanje roditeljskog direktorija u sys.path
# Ovo omogućava da iz 'cli' foldera možemo importovati fajlove (main, dokument, pretraga)
# koji se nalaze folder iznad (u root folderu dan6-rag).
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dokument import DIJELOVI
from main import get_llm_client, pitaj_rag
from pretraga import pronadi_relevantne


def ispisi_pronadjene(pronadeni: list[dict]) -> None:
    """
    Pomoćna funkcija za ispisivanje rezultata pretrage (odlomaka) u terminal,
    kako bi se vidio kontekst na osnovu kojeg će LLM odgovarati.
    """
    if not pronadeni:
        print("  (nema odlomaka s bodom > 0)")
        return
        
    for d in pronadeni:
        # Skraćujemo tekst na prvih 120 karaktera za bolju čitljivost u terminalu, dodajemo '...' ako je duže
        skraceno = d["tekst"][:120] + ("…" if len(d["tekst"]) > 120 else "")
        # Ispisujemo broj bodova koji je dodijeljen i skraćeni isječak teksta
        print(f"  bod={d['bod']}: {skraceno}")


async def main_async():
    """Glavna asinhrona funkcija CLI alata."""
    
    # Argparse je standardna Python biblioteka za čitanje argumenata iz komandne linije (zastavica)
    parser = argparse.ArgumentParser(description="RAG chat — CLI")
    parser.add_argument("--poruka", help="Puno RAG pitanje (jedan poziv)")
    parser.add_argument("--pretraga", help="Samo keyword pretraga (bez LLM)")
    parser.add_argument("--temperatura", type=float, default=0.3)
    args = parser.parse_args()

    print("=== Poglavlje 6 — RAG (keyword) ===\n")

    # Režim 1: Samo pretraga. Korisnik želi vidjeti koji odlomci odgovaraju ključnoj riječi.
    if args.pretraga:
        # Pozivamo funkciju iz pretraga.py (R iz RAG-a)
        pronadeni = pronadi_relevantne(args.pretraga, DIJELOVI, top_k=2)
        print(f"Upit: {args.pretraga}\n[Pronađeno {len(pronadeni)} odlomka]")
        ispisi_pronadjene(pronadeni)
        # Izlazimo bez pokretanja LLM-a
        return

    # Režim 2: Single-shot pitanje. Postavljamo pitanje kao argument i aplikacija se gasi poslije odgovora.
    if args.poruka:
        try:
            client, model = get_llm_client()
        except RuntimeError as exc:
            print(f"Greška: {exc}")
            sys.exit(1)
            
        # Pozivamo asinhronu funkciju iz main.py koja vrši cijeli RAG proces
        odgovor, pronadeni = await pitaj_rag(
            client, model, args.poruka, args.temperatura
        )
        print(f"Ti: {args.poruka}\n[Pronađeno {len(pronadeni)} odlomka]")
        ispisi_pronadjene(pronadeni)
        print(f"\nAsistent: {odgovor}")
        return

    # Režim 3: Interaktivni Chat loop. Pokreće se ako se CLI alat pozove bez argumenata.
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        print(f"Greška: {exc}")
        sys.exit(1)

    print("Unesi 'izlaz' za prekid.\n")
    
    # Beskonačna petlja u kojoj čekamo unos korisnika
    while True:
        poruka = input("Ti: ").strip()
        if not poruka:
            continue
        # Prekid loopa ukoliko korisnik upiše 'izlaz'
        if poruka.lower() == "izlaz":
            break
            
        try:
            # Ponovo izvršavamo puni RAG korak za svaku novu poruku
            odgovor, pronadeni = await pitaj_rag(
                client, model, poruka, args.temperatura
            )
            print(f"[Pronađeno {len(pronadeni)} odlomka]")
            ispisi_pronadjene(pronadeni)
            print(f"Asistent: {odgovor}\n")
        except Exception as exc:
            print(f"Greška: {exc}\n")


if __name__ == "__main__":
    # Budući da LLM pozivi koriste asyncio (zbog AsyncOpenAI biblioteke),
    # main rutinu moramo pokrenuti koristeći asyncio.run()
    asyncio.run(main_async())
