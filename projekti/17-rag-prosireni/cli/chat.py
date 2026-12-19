"""
CLI (Command Line Interface) za RAG chat — proširena verzija s izvorima.
Omogućava korištenje RAG logike iz terminala, bez potrebe za pokretanjem web servera.

Primjeri korištenja iz komandne linije:
  python cli/chat.py --pretraga "backup"            # Samo pretražuje i ispisuje odlomke i njihove izvore
  python cli/chat.py --poruka "Šta je DNS?"         # Pita pitanje, daje jedan LLM odgovor i izlazi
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
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dokument import DIJELOVI
from main import get_llm_client, pitaj_rag
from pretraga import pronadi_relevantne


def ispisi_pronadjene(pronadeni: list[dict]) -> None:
    """
    Pomoćna funkcija za ispisivanje rezultata pretrage u terminal.
    U proširenoj verziji ispisuje i iz kojeg dokumenta dolazi odlomak.
    """
    if not pronadeni:
        print("  (nema odlomaka iznad praga)")
        return
        
    for d in pronadeni:
        # Skraćujemo tekst radi lakšeg čitanja u konzoli
        skraceno = d["tekst"][:120] + ("…" if len(d["tekst"]) > 120 else "")
        # Izdvajamo naziv izvornog fajla
        izvor = d.get("izvor", "?")
        print(f"  [{izvor}] bod={d['bod']}: {skraceno}")


async def main_async():
    """Glavna asinhrona funkcija CLI alata."""
    
    # Argparse je standardna biblioteka za dodavanje CLI zastavica (flags)
    parser = argparse.ArgumentParser(description="RAG chat — CLI (prošireni)")
    parser.add_argument("--poruka", help="Puno RAG pitanje (jedan poziv)")
    parser.add_argument("--pretraga", help="Samo keyword pretraga (bez LLM)")
    parser.add_argument("--temperatura", type=float, default=0.3)
    args = parser.parse_args()

    # Prebrojavamo jedinstvene fajlove iz kojih smo učitali odlomke
    izvori = sorted({d["izvor"] for d in DIJELOVI})
    print(f"=== Poglavlje 6 — RAG Prošireni ===")
    print(f"    {len(DIJELOVI)} odlomaka iz {len(izvori)} dokumenata\n")

    # Režim 1: Samo pretraga (korisno za testiranje algoritma)
    if args.pretraga:
        pronadeni = pronadi_relevantne(args.pretraga, DIJELOVI, top_k=3)
        print(f"Upit: {args.pretraga}\n[Pronađeno {len(pronadeni)} odlomka]")
        ispisi_pronadjene(pronadeni)
        # Izlaz bez pozivanja LLM-a
        return

    # Režim 2: Single-shot pitanje (postavi pitanje, ispiši odgovor i završi)
    if args.poruka:
        try:
            client, model = get_llm_client()
        except RuntimeError as exc:
            print(f"Greška: {exc}")
            sys.exit(1)
            
        # Poziv asinkrone funkcije koja obavlja cijeli RAG korak
        odgovor, pronadeni = await pitaj_rag(
            client, model, args.poruka, args.temperatura
        )
        print(f"Ti: {args.poruka}\n[Pronađeno {len(pronadeni)} odlomka]")
        ispisi_pronadjene(pronadeni)
        print(f"\nAsistent: {odgovor}")
        return

    # Režim 3: Interaktivni Chat loop (pokreće se ako nisu proslijeđeni argumenti)
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        print(f"Greška: {exc}")
        sys.exit(1)

    print("Unesi 'izlaz' za prekid.\n")
    
    # Beskonačna petlja za konverzaciju
    while True:
        poruka = input("Ti: ").strip()
        if not poruka:
            continue
        if poruka.lower() == "izlaz":
            break
            
        try:
            # Puni RAG ciklus za svaku poslanu poruku
            odgovor, pronadeni = await pitaj_rag(
                client, model, poruka, args.temperatura
            )
            print(f"[Pronađeno {len(pronadeni)} odlomka]")
            ispisi_pronadjene(pronadeni)
            print(f"Asistent: {odgovor}\n")
        except Exception as exc:
            print(f"Greška: {exc}\n")


if __name__ == "__main__":
    # Inicijalizacija event loopa za AsyncOpenAI klijenta
    asyncio.run(main_async())
