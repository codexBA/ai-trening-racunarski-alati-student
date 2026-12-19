"""
HTTP klijent za adresar REST API + execute_tool() za function calling.
Alati pozivaju zaseban servis na portu 8020 — kao Open-Meteo u dan4-prognoza.
"""

import json
import logging
import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent.parent / ".env")

logger = logging.getLogger("mini-adresar-api-agent")

# Ovo je URL koji alat slijepo gađa. Ovdje alat uzima telefon i kuca broj.
# Uopšte ga ne zanima na kojem procesu API živi — on ide preko mreže.
ADRESAR_API_BASE = os.getenv("ADRESAR_API_BASE_URL", "http://127.0.0.1:8020").rstrip("/")
REQUEST_TIMEOUT = float(os.getenv("ADRESAR_API_TIMEOUT", "5.0"))


def lookup_person(name: str) -> dict[str, Any]:
    """Dohvata podatke o osobi preko adresar API-ja."""
    if not name or not name.strip():
        return {"pronadjen": False, "greska": "Ime nije navedeno."}

    url = f"{ADRESAR_API_BASE}/osoba/{name.strip()}"
    try:
        # Klijent izlazi na lokalnu mrežu i šalje HTTP GET zahtjev.
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            response = client.get(url)
            if response.status_code == 404:
                return response.json().get("detail", {"pronadjen": False})
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        return {
            "pronadjen": False,
            "greska": "Adresar API timeout — je li API server pokrenut na portu 8020?",
        }
    except httpx.HTTPError as exc:
        return {"pronadjen": False, "greska": f"Adresar API greška: {exc}"}


def list_people() -> dict[str, Any]:
    """Lista svih osoba preko adresar API-ja."""
    url = f"{ADRESAR_API_BASE}/osobe"
    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            response = client.get(url)
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        return {"greska": "Adresar API timeout — je li API server pokrenut na portu 8020?"}
    except httpx.HTTPError as exc:
        return {"greska": f"Adresar API greška: {exc}"}


def execute_tool(name: str, arguments: str) -> str:
    """
    Izvršava alat po imenu — koristi se u function calling petlji.
    arguments je JSON string iz tool_call.
    """
    try:
        args = json.loads(arguments) if arguments else {}
    except json.JSONDecodeError:
        return json.dumps({"greska": "Nevalidan JSON u argumentima alata"}, ensure_ascii=False)

    if name == "lookup_person":
        person_name = args.get("name", "")
        logger.info("lookup_person name=%s", person_name)
        return json.dumps(lookup_person(person_name), ensure_ascii=False)

    if name == "list_people":
        logger.info("list_people")
        return json.dumps(list_people(), ensure_ascii=False)

    return json.dumps({"greska": f"Nepoznat alat: {name}"}, ensure_ascii=False)
