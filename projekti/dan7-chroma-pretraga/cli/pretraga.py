"""
CLI za semantičku pretragu (bez web servera).

Primjeri:
  python cli/pretraga.py "elektrane na vodi"
  python cli/pretraga.py   # interaktivni režim
"""

import argparse
import os
import sys

from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from chroma_indeks import indeksiraj, pretrazi
from dokument import DOKUMENT_PATH, podijeli_na_dijelove, ucitaj_dokument


def ispisi_pronadjene(pronadeni: list[dict]) -> None:
    if not pronadeni:
        print("  (nema rezultata)")
        return
    for d in pronadeni:
        skraceno = d["tekst"][:120] + ("…" if len(d["tekst"]) > 120 else "")
        print(f"  udaljenost={d['udaljenost']}: {skraceno}")


def osiguraj_indeks() -> None:
    """Indeksira dokument ako CLI radi bez pokrenutog uvicorn servera."""
    dijelovi = podijeli_na_dijelove(ucitaj_dokument(DOKUMENT_PATH))
    print(f"Indeksiranje {len(dijelovi)} odlomaka...")
    indeksiraj(dijelovi)


def main() -> None:
    parser = argparse.ArgumentParser(description="Semantička pretraga — CLI")
    parser.add_argument("upit", nargs="?", help="Tekst upita")
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()

    print("=== Poglavlje 7 — Chroma semantička pretraga ===\n")

    try:
        osiguraj_indeks()
    except RuntimeError as exc:
        print(f"Greška: {exc}")
        sys.exit(1)

    if args.upit:
        pronadeni = pretrazi(args.upit, top_k=args.top_k)
        print(f"Upit: {args.upit}\n[Pronađeno {len(pronadeni)} odlomka]")
        ispisi_pronadjene(pronadeni)
        return

    print("Unesi 'izlaz' za prekid.\n")
    while True:
        upit = input("Upit: ").strip()
        if not upit:
            continue
        if upit.lower() == "izlaz":
            break
        try:
            pronadeni = pretrazi(upit, top_k=args.top_k)
            print(f"[Pronađeno {len(pronadeni)} odlomka]")
            ispisi_pronadjene(pronadeni)
            print()
        except Exception as exc:
            print(f"Greška: {exc}\n")


if __name__ == "__main__":
    main()
