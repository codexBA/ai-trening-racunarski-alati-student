"""
Adresar Agent — CLI chat s vidljivim function calling trace-om.
Stateless: svako pitanje šalje samo system + user poruku.

# OVO JE KLIJENT (poput frontend aplikacije)
# Povezuje se direktno na DeepSeek API, ali kada mu DeepSeek kaže
# "Pozovi alat lookup_person", on će alat pokrenuti lokalno, a
# onda će alat zvati zaseban adresar REST API na portu 8020!

Pokretanje (adresar API mora raditi na portu 8020):
    python cli/adresar_agent.py
"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import httpx
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent.parent / ".env")

# Pošto smo u podfolderu 'cli', prvo smo gore u liniji 14 rekli Pythonu
# "uključi folder iznad nas u pretragu" (sys.path.insert).
# Sada mozemo direktno ucitavati fajlove iz agent foldera.
# Ovdje otvaramo 'main.py' i iz njega učitavamo varijable DEFAULT_SYSTEM i TOOLS.
from main import DEFAULT_SYSTEM, TOOLS

# Ovdje ulazimo u folder 'tools', otvaramo 'adresar.py'
# i izvlacimo funkciju 'execute_tool'.
from tools.adresar import execute_tool


def get_client():
    key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if key and key.startswith("sk-") and key != "sk-vas-kljuc-ovdje":
        print("  Model: DeepSeek (cloud)")
        return OpenAI(api_key=key, base_url="https://api.deepseek.com"), "deepseek-chat"

    url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    try:
        httpx.get(f"{url}/api/tags", timeout=2.0)
        model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
        print(f"  Model: Ollama ({model})")
        return OpenAI(api_key="ollama", base_url=f"{url}/v1"), model
    except Exception:
        print("  GRESKA: Nema DeepSeek key ni Ollama!")
        raise SystemExit(1)


def main():
    print("=" * 60)
    print("  Mini Adresar API — Function Calling CLI")
    print("  Primjer: Gdje radi Emin?")
    print("  /quit za izlaz")
    print("=" * 60)

    klijent, model = get_client()
    max_iter = 3

    while True:
        try:
            pitanje = input("\nVi: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nDovidjenja!")
            break

        if not pitanje:
            continue
        if pitanje.lower() == "/quit":
            print("Dovidjenja!")
            break

        messages = [
            {"role": "system", "content": DEFAULT_SYSTEM},
            {"role": "user", "content": pitanje},
        ]

        pocetak = time.monotonic()
        for _ in range(max_iter):
            response = klijent.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.3,
                max_tokens=500,
            )
            msg = response.choices[0].message

            if not msg.tool_calls:
                print(f"\nAI: {msg.content}")
                print(f"  [{int((time.monotonic() - pocetak) * 1000)} ms]")
                break

            messages.append(msg.model_dump(exclude_none=True))

            for tc in msg.tool_calls:
                fn = tc.function.name
                args = tc.function.arguments or "{}"
                print(f"\n  [TOOL CALL] {fn}")
                print(f"  [ARGS] {args}")

                # Ovdje klijentska aplikacija priziva alat (koji telefonira adresar API-ju)
                result = execute_tool(fn, args)
                preview = result[:200] + ("..." if len(result) > 200 else "")
                print(f"  [RESULT] {preview}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })
        else:
            print("\nAI: Previše koraka alata — prekinuto.")


if __name__ == "__main__":
    main()
