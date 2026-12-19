"""
Ollama Chat — interaktivni CLI chat isključivo preko lokalnog Ollama servera.
Demonstrira: lokalni LLM, izbor modela, historija razgovora.

Pokretanje:
    python cli/ollama_chat.py

Komande:
    /model <naziv>  — promjena modela
    /clear          — briše historiju
    /status         — prikaz RAM i modela
    /quit           — izlaz
"""

import os
import sys
import time

import httpx
import psutil
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

DEFAULT_SYSTEM = (
    "Ti si korisni asistent na univerzitetskom AI kursu. "
    "Odgovaraj na bosanskom, kratko (max 3 rečenice)."
)


def ollama_url() -> str:
    return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")


def preporuci_model() -> str:
    ram_gb = psutil.virtual_memory().available / (1024**3)
    if ram_gb < 3:
        return os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    if ram_gb < 6:
        return os.getenv("OLLAMA_MODEL_MEDIUM", "llama3.2:3b")
    return os.getenv("OLLAMA_MODEL_LARGE", "llama3.1:8b")


def get_client():
    url = ollama_url()
    try:
        httpx.get(f"{url}/api/tags", timeout=2.0)
    except Exception:
        print(f"\n  GRESKA: Ollama nije dostupan na {url}")
        print("  Pokrenite: docker compose up -d ollama (iz root repoa)")
        raise SystemExit(1)
    return OpenAI(api_key="ollama", base_url=f"{url}/v1")


def posalji(klijent, model, historija):
    poruke = [{"role": "system", "content": DEFAULT_SYSTEM}]
    poruke.extend(historija)

    pocetak = time.monotonic()
    odgovor = klijent.chat.completions.create(
        model=model,
        messages=poruke,
        temperature=0.7,
        max_tokens=300,
    )
    trajanje = int((time.monotonic() - pocetak) * 1000)
    tekst = (odgovor.choices[0].message.content or "").strip()
    tin = odgovor.usage.prompt_tokens if odgovor.usage else 0
    tout = odgovor.usage.completion_tokens if odgovor.usage else 0
    return tekst, trajanje, tin, tout


def main():
    print("=" * 60)
    print("  Poglavlje 3 — Ollama Chat (CLI)")
    print("  Podaci ostaju na vasem racunaru — nema cloud API-ja")
    print("=" * 60)

    klijent = get_client()
    model = preporuci_model()
    historija = []

    ram = psutil.virtual_memory().available / (1024**3)
    print(f"\n  Slobodni RAM: {ram:.1f} GB")
    print(f"  Model: {model}")
    print("  Komande: /model, /clear, /status, /quit\n")

    while True:
        try:
            user_input = input("Vi: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nDovidjenja!")
            break

        if not user_input:
            continue

        if user_input.startswith("/"):
            cmd = user_input.lower().split()
            if cmd[0] == "/quit":
                print("Dovidjenja!")
                break
            if cmd[0] == "/clear":
                historija = []
                print("  Historija obrisana.")
                continue
            if cmd[0] == "/status":
                print(f"  RAM: {ram:.1f} GB | Model: {model} | Poruka: {len(historija)}")
                continue
            if cmd[0] == "/model" and len(cmd) > 1:
                model = cmd[1]
                print(f"  Model promijenjen na: {model}")
                continue
            print("  Nepoznata komanda.")
            continue

        historija.append({"role": "user", "content": user_input})
        try:
            tekst, ms, tin, tout = posalji(klijent, model, historija)
        except Exception as exc:
            print(f"  Greska: {exc}")
            historija.pop()
            continue

        historija.append({"role": "assistant", "content": tekst})
        print(f"\nOllama ({model}): {tekst}")
        print(f"  [{ms} ms | in={tin} out={tout} | historija={len(historija)} poruka]\n")


if __name__ == "__main__":
    main()
