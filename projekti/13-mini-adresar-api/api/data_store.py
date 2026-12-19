"""
Učitavanje i pretraga korisnika iz lokalnog JSON fajla.
Servira adresar REST API — AI nikad ne čita ovaj fajl direktno.
"""

import json
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent / "data" / "korisnici.json"


def _normalize(text: str) -> str:
    return text.strip().lower()


def load_korisnici() -> list[dict[str, Any]]:
    """Učitava listu korisnika iz JSON fajla (svaki put — za dev jednostavnost)."""
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("korisnici", [])


def find_person(query: str) -> dict[str, Any]:
    """
    Traži osobu po imenu, prezimenu ili punom imenu.
    Vraća dict s pronadjen i osoba ili greska.
    """
    q = _normalize(query)
    if not q:
        return {"pronadjen": False, "greska": "Prazan upit za pretragu."}

    korisnici = load_korisnici()
    matches: list[dict[str, Any]] = []

    for k in korisnici:
        ime = _normalize(k.get("ime", ""))
        prezime = _normalize(k.get("prezime", ""))
        puno = _normalize(k.get("puno_ime", ""))

        if q == ime or q == prezime or q == puno:
            matches.append(k)
        elif q in puno or puno.startswith(q) or ime.startswith(q):
            matches.append(k)

    if not matches:
        return {
            "pronadjen": False,
            "greska": f"Osoba '{query}' nije u adresaru.",
            "upit": query,
        }

    if len(matches) > 1:
        imena = [m["puno_ime"] for m in matches]
        return {
            "pronadjen": False,
            "greska": f"Pronađeno više osoba za '{query}'. Precizirajte: {', '.join(imena)}",
            "upit": query,
            "kandidati": imena,
        }

    osoba = matches[0]
    return {
        "pronadjen": True,
        "osoba": {
            "puno_ime": osoba["puno_ime"],
            "posao": osoba["posao"],
            "ustanova": osoba["ustanova"],
            "grad": osoba["grad"],
        },
    }


def list_people() -> dict[str, Any]:
    """Vraća skraćenu listu svih osoba u adresaru."""
    korisnici = load_korisnici()
    osobe = [
        {
            "ime": k["ime"],
            "puno_ime": k["puno_ime"],
            "grad": k["grad"],
        }
        for k in korisnici
    ]
    return {"osobe": osobe, "ukupno": len(osobe)}
