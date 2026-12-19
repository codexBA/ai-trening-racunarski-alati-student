"""
Ista pretraga kao web, bez browsera.

Iz foldera projekta:

    python cli/chat.py --pretraga "Stari most"
    python cli/chat.py --poruka "Gdje je Stari most?"

--pretraga ne zove model. --poruka zove model i trazi .env.
"""

import argparse
import asyncio
import os
import sys

from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from main import answer, get_llm_client, retrieve


def print_hits(result):
    words = ", ".join(item["rijec"] for item in result.rijeci_upita) or "(nijedna poznata rijec)"
    print(f"Riječi upita koje baza poznaje: {words}")
    for index, hit in enumerate(result.pronadeno, start=1):
        print(f"\n{index}. sličnost={hit.slicnost}")
        print(hit.tekst)


async def ask(question: str):
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        print(f"Greska: {exc}")
        sys.exit(1)
    result = await answer(client, model, question)
    print_hits(result)
    print(f"\nOdgovor ({model}): {result.odgovor}")


def main():
    parser = argparse.ArgumentParser(description="Mini RAG iz konzole")
    parser.add_argument("--pretraga", help="Samo kosinus, bez modela")
    parser.add_argument("--poruka", help="Puni RAG: pretraga pa odgovor modela")
    args = parser.parse_args()

    if args.pretraga:
        print_hits(retrieve(args.pretraga))
        return
    if args.poruka:
        asyncio.run(ask(args.poruka))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
