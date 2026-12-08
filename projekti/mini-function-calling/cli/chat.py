"""
Konzola za isti krug kao web.

Pokretanje iz foldera projekta:
    python cli/chat.py

Probajte redom:
    Koliko je 2 + 3?
    Koliko je sati?
    Sta je funkcija u Pythonu?
"""

import asyncio
import os
import sys

from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from main import ask_with_tools, get_llm_client


async def main_async():
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        print(f"Greška: {exc}")
        sys.exit(1)

    print(f"Function calling ({model})")
    print("Unesi 'izlaz' za prekid.\n")

    while True:
        try:
            message = input("Ti: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not message:
            continue
        if message.lower() in {"izlaz", "kraj", "exit", "quit"}:
            break

        try:
            result = await ask_with_tools(client, model, message)
        except Exception as exc:
            print(f"Greška: {exc}\n")
            continue

        if result.pozvana_funkcija:
            print(f"  1. model traži: {result.pozvana_funkcija} {result.argumenti}")
            print(f"  2. Python vrati: {result.rezultat_funkcije}")
        else:
            print("  model nije tražio funkciju")
        print(f"Asistent: {result.odgovor}\n")


if __name__ == "__main__":
    asyncio.run(main_async())
