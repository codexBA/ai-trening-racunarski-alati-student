"""
Direktni HTTP klijent za testiranje adresar API-ja.
# OVO SLUŽI DA POKAŽE DA JE ADRESAR API PRAVI VANJSKI SERVIS
# Ovdje nema nikakvog AI-ja. Obična Python skripta pravi HTTP zahtjev na
# zaseban uvicorn proces (port 8020), tačno onako kako bi pravila zahtjev prema Google Maps API-ju.

Pokretanje (API mora biti pokrenut na portu 8020):
    python cli/lookup_direct.py Emin
    python cli/lookup_direct.py --list
"""

import json
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent.parent / ".env")

ADRESAR_API_BASE = os.getenv("ADRESAR_API_BASE_URL", "http://127.0.0.1:8020").rstrip("/")
TIMEOUT = float(os.getenv("ADRESAR_API_TIMEOUT", "5.0"))


def list_all():
    url = f"{ADRESAR_API_BASE}/osobe"
    print(f"GET {url}\n")
    response = httpx.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def lookup(name: str):
    # Ovdje se kuca tačna adresa (URL) adresar API-ja iz .env fajla
    url = f"{ADRESAR_API_BASE}/osoba/{name}"
    print(f"GET {url}\n")
    # Šaljemo mrežni zahtjev, server će ga obraditi u api/main.py
    response = httpx.get(url, timeout=TIMEOUT)
    if response.status_code == 404:
        print(json.dumps(response.json().get("detail", response.json()), indent=2, ensure_ascii=False))
        return
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Upotreba:")
        print("  python cli/lookup_direct.py <ime>")
        print("  python cli/lookup_direct.py --list")
        print(f"\nAdresar API: {ADRESAR_API_BASE}")
        return

    if sys.argv[1] == "--list":
        list_all()
        return

    lookup(sys.argv[1])


if __name__ == "__main__":
    main()
