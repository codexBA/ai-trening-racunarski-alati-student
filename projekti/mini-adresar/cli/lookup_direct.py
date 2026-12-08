"""
Direktni HTTP klijent za testiranje sim-API-ja.
# OVO SLUŽI DA POKAŽE DA JE SIMULIRANI API PRAVI API
# Ovdje nema nikakvog AI-ja. Obična Python skripta pravi HTTP zahtjev na 
# uvicorn server, tačno onako kako bi pravila zahtjev prema Google Maps API-ju.

Pokretanje (server mora biti pokrenut na portu 8019):
    python cli/lookup_direct.py Emin
    python cli/lookup_direct.py --list
"""

import json
import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

SIM_API_BASE = os.getenv("SIM_API_BASE_URL", "http://127.0.0.1:8019/sim-api").rstrip("/")
TIMEOUT = float(os.getenv("SIM_API_TIMEOUT", "5.0"))


def list_all():
    url = f"{SIM_API_BASE}/osobe"
    print(f"GET {url}\n")
    response = httpx.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def lookup(name: str):
    # Ovdje se kuca tačna adresa (URL) simuliranog API-ja iz .env fajla
    url = f"{SIM_API_BASE}/osoba/{name}"
    print(f"GET {url}\n")
    # Šaljemo mrežni zahtjev, server će ga obraditi u sim_api.py fajlu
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
        print(f"\nSim-API: {SIM_API_BASE}")
        return

    if sys.argv[1] == "--list":
        list_all()
        return

    lookup(sys.argv[1])


if __name__ == "__main__":
    main()
