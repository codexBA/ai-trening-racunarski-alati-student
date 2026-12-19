"""
CLI za RAG sa Chromom.

Prije pretrage CLI sam indeksira trenutni dokument, jer nema uvicorn lifespan.
Chroma mora raditi u Dockeru.

Primjeri:
  python cli/chat.py --pretraga "ista šifra svuda"
  python cli/chat.py --poruka "Šta radi univerzitetska biblioteka?"
  python cli/chat.py
"""

import argparse
import asyncio
import os
import sys

from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import dokument
from chroma_indeks import indeksiraj, pretrazi
from main import get_llm_client, pitaj_rag


def ispisi_pronadjene(pronadeni: list[dict]) -> None:
    """Ispiši odlomke i udaljenost. Manja udaljenost = sličnije značenje."""
    if not pronadeni:
        print("  (nema odlomaka)")
        return
    for d in pronadeni:
        skraceno = d["tekst"][:120] + ("…" if len(d["tekst"]) > 120 else "")
        print(f"  udaljenost={d['udaljenost']}: {skraceno}")


def osiguraj_indeks() -> None:
    print(f"Indeksiranje {len(dokument.DIJELOVI)} odlomaka u Chroma...")
    indeksiraj(dokument.DIJELOVI)


async def main_async():
    parser = argparse.ArgumentParser(description="RAG Chroma — CLI")
    parser.add_argument("--poruka", help="Puno RAG pitanje (jedan poziv)")
    parser.add_argument("--pretraga", help="Samo semantička pretraga (bez LLM)")
    parser.add_argument("--temperatura", type=float, default=0.3)
    args = parser.parse_args()

    print("=== Projekat 18 — RAG Chroma ===\n")
    try:
        osiguraj_indeks()
    except RuntimeError as exc:
        print(f"Greška: {exc}")
        sys.exit(1)

    if args.pretraga:
        pronadeni = pretrazi(args.pretraga, top_k=3)
        print(f"\nUpit: {args.pretraga}\n[Pronađeno {len(pronadeni)} odlomka]")
        ispisi_pronadjene(pronadeni)
        return

    if args.poruka:
        try:
            client, model = get_llm_client()
        except RuntimeError as exc:
            print(f"Greška: {exc}")
            sys.exit(1)
        odgovor, pronadeni = await pitaj_rag(
            client, model, args.poruka, args.temperatura
        )
        print(f"Ti: {args.poruka}\n[Pronađeno {len(pronadeni)} odlomka]")
        ispisi_pronadjene(pronadeni)
        print(f"\nAsistent: {odgovor}")
        return

    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        print(f"Greška: {exc}")
        sys.exit(1)

    print("Unesi 'izlaz' za prekid.\n")
    while True:
        poruka = input("Ti: ").strip()
        if not poruka:
            continue
        if poruka.lower() == "izlaz":
            break
        try:
            odgovor, pronadeni = await pitaj_rag(
                client, model, poruka, args.temperatura
            )
            print(f"[Pronađeno {len(pronadeni)} odlomka]")
            ispisi_pronadjene(pronadeni)
            print(f"Asistent: {odgovor}\n")
        except Exception as exc:
            print(f"Greška: {exc}\n")


if __name__ == "__main__":
    asyncio.run(main_async())
