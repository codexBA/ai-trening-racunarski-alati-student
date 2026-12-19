"""
Usporedba modela — isti prompt na DeepSeek (cloud) i Ollama (lokalno).
Demonstrira razliku u brzini, kvalitetu i privatnosti.

Pokretanje:
    python cli/compare_models.py
    python cli/compare_models.py "Objasni GDPR za firme."
"""

import os
import sys
import time

import httpx
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

DEFAULT_SYSTEM = "Odgovaraj na bosanskom, kratko (max 3 recenice)."


def ollama_url() -> str:
    return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")


def poziv(klijent, model, izvor, prompt):
    pocetak = time.monotonic()
    try:
        odgovor = klijent.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": DEFAULT_SYSTEM},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=250,
        )
        ms = int((time.monotonic() - pocetak) * 1000)
        tekst = (odgovor.choices[0].message.content or "").strip()
        tin = odgovor.usage.prompt_tokens if odgovor.usage else 0
        return {"izvor": izvor, "model": model, "tekst": tekst, "ms": ms, "tin": tin, "greska": None}
    except Exception as exc:
        ms = int((time.monotonic() - pocetak) * 1000)
        return {"izvor": izvor, "model": model, "tekst": "", "ms": ms, "tin": 0, "greska": str(exc)}


def main():
    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("Prompt za usporedbu: ").strip()
    if not prompt:
        print("Prazan prompt.")
        return

    print("\n" + "=" * 70)
    print("  USPOREDBA: DeepSeek (cloud) vs Ollama (lokalno)")
    print("=" * 70)
    print(f"\nPrompt: {prompt}\n")

    # Ollama
    url = ollama_url()
    try:
        httpx.get(f"{url}/api/tags", timeout=2.0)
        ollama_klijent = OpenAI(api_key="ollama", base_url=f"{url}/v1")
        ollama_model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
        ol = poziv(ollama_klijent, ollama_model, "Ollama", prompt)
    except Exception as exc:
        ol = {"izvor": "Ollama", "model": "?", "tekst": "", "ms": 0, "greska": str(exc)}

    # DeepSeek
    key = os.getenv("DEEPSEEK_API_KEY", "")
    if key and key.startswith("sk-"):
        ds_klijent = OpenAI(api_key=key, base_url="https://api.deepseek.com")
        ds = poziv(ds_klijent, "deepseek-chat", "DeepSeek", prompt)
    else:
        ds = {"izvor": "DeepSeek", "model": "deepseek-chat", "tekst": "", "ms": 0,
              "greska": "DEEPSEEK_API_KEY nije u .env"}

    for rez in [ds, ol]:
        print("-" * 70)
        print(f"  {rez['izvor']} ({rez['model']})")
        if rez["greska"]:
            print(f"  GRESKA: {rez['greska']}")
        else:
            print(f"  {rez['tekst']}")
            print(f"  Trajanje: {rez['ms']} ms | input tokeni: {rez['tin']}")
        print()

    if not ds["greska"] and not ol["greska"]:
        brzi = "DeepSeek" if ds["ms"] < ol["ms"] else "Ollama"
        print(f"Brzi odgovor: {brzi} ({min(ds['ms'], ol['ms'])} ms vs {max(ds['ms'], ol['ms'])} ms)")


if __name__ == "__main__":
    main()
