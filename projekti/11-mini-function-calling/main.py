"""
Mini-projekat: najosnovniji function calling.

Model ne izvrsava Python. On vrati ime funkcije i argumente u JSON-u.
Ovaj fajl tu funkciju stvarno pokrene, pa rezultat vrati modelu.
Model iz tog rezultata napise recenicu korisniku.

Primjer:
    korisnik: "Koliko je 2 + 3?"
    model:    pozovi add_numbers, a=2, b=3
    Python:   "2 + 3 = 5"
    model:    "Zbir je 5."

Pokretanje (iz ovog foldera, uz aktiviran .venv):
    python -m uvicorn main:app --reload --port 8022

Web:     http://127.0.0.1:8022
Swagger: http://127.0.0.1:8022/docs
"""

import json
import os
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

# .env postaje environment procesa. Bez ovoga API kljuc ostaje samo u fajlu.
load_dotenv()

port = int(os.getenv("APP_PORT", "8022"))

app = FastAPI(
    title="Mini — function calling",
    description=(
        "Model bira ime funkcije i argumente. Python funkciju izvrsi. "
        "Drugi poziv modelu pretvori rezultat u recenicu."
    ),
    version="1.0.0",
)


# KORAK 1 — prave Python funkcije.
# One rade i bez modela. Model ih ne vidi dok ih ne opisemo u TOOLS.


def add_numbers(a: float, b: float) -> str:
    """Zbir dva broja. Rezultat je tekst, jer model cita tekst."""
    a = float(a)
    b = float(b)
    return f"{a:g} + {b:g} = {a + b:g}"


def current_time() -> str:
    """Sat sa ovog racunara. Model nema sat, zato pita ovu funkciju."""
    clock = datetime.now().strftime("%H:%M")
    return f"Trenutno vrijeme na ovom racunaru je {clock}."


# Ime u ovom rjecniku mora biti isto ime koje pise u TOOLS.
TOOL_FUNCTIONS = {
    "add_numbers": add_numbers,
    "current_time": current_time,
}


# KORAK 2 — opis alata za model.
# Ovo nije Python kod. Ovo je JSON koji model cita da bi znao sta smije pozvati.
# "description" je napisano na bosanskom jer student pita na bosanskom.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_numbers",
            "description": "Sabira dva broja. Pozovi kad korisnik trazi zbir, plus ili racunanje.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "Prvi broj"},
                    "b": {"type": "number", "description": "Drugi broj"},
                },
                "required": ["a", "b"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "current_time",
            "description": "Vraca trenutno vrijeme sa racunara na kojem radi server. Pozovi kad korisnik pita koliko je sati.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


# Kratka uputa. Ne nabrajamo podatke: podatke daju funkcije.
SYSTEM = (
    "Ti si asistent na univerzitetskom kursu. "
    "Za zbir dva broja pozovi add_numbers. "
    "Za trenutno vrijeme pozovi current_time. "
    "Ako funkcija nije potrebna, odgovori kratko na bosanskom iz svog znanja. "
    "Kad dobijes rezultat funkcije, prenesi ga korisniku jednom recenicom. Ne mijenjaj broj."
)


def get_llm_client():
    """Vrati (klijent, ime modela) prema LLM_PROVIDER u .env."""
    provider = os.getenv("LLM_PROVIDER", "deepseek").strip().lower()

    if provider == "deepseek":
        api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
        if not api_key or api_key == "sk-vas-kljuc-ovdje":
            raise RuntimeError("U .env postavite DEEPSEEK_API_KEY")
        client = AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1")
        return client, "deepseek-chat"

    if provider == "ollama":
        url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        model = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
        client = AsyncOpenAI(api_key="ollama", base_url=f"{url}/v1")
        return client, model

    raise RuntimeError(f"Nepoznat LLM_PROVIDER: {provider!r}")


def run_tool(name: str, arguments: dict) -> str:
    """Pozove Python funkciju cije ime je model vratio. Model ovdje ne ucestvuje."""
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return f"Nepoznata funkcija: {name}"
    try:
        return function(**arguments)
    except TypeError as exc:
        return f"Argumenti ne odgovaraju funkciji {name}: {exc}"


class ChatRequest(BaseModel):
    poruka: str = Field(min_length=1, examples=["Koliko je 2 + 3?"])


class ChatResponse(BaseModel):
    odgovor: str
    pozvana_funkcija: str | None = None
    argumenti: dict | None = None
    rezultat_funkcije: str | None = None


async def ask_with_tools(client, model: str, message: str) -> ChatResponse:
    """
    Jedan krug function callinga.

    Poziv 1: poruka + TOOLS. Model ili odgovori, ili trazi funkciju.
    Ako trazi funkciju: Python je izvrsi.
    Poziv 2: isti razgovor plus rezultat. Model napise recenicu.
    """
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": message},
    ]

    # tool_choice="auto" znaci: model sam bira hoce li alat ili obican odgovor.
    first = await client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0,
        max_tokens=300,
    )
    reply = first.choices[0].message

    if not reply.tool_calls:
        return ChatResponse(odgovor=(reply.content or "").strip())

    # Mini verzija uzima prvi trazeni poziv. Jedno pitanje, jedna funkcija.
    call = reply.tool_calls[0]
    arguments = json.loads(call.function.arguments or "{}")
    result = run_tool(call.function.name, arguments)

    # Drugi poziv mora vidjeti i modelov zahtjev i nas rezultat.
    # role "tool" je posebna uloga: "ovo je vratio program, ne korisnik".
    messages.append(reply.model_dump(exclude_none=True))
    messages.append(
        {
            "role": "tool",
            "tool_call_id": call.id,
            "content": result,
        }
    )

    second = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
        max_tokens=300,
    )
    return ChatResponse(
        odgovor=(second.choices[0].message.content or "").strip(),
        pozvana_funkcija=call.function.name,
        argumenti=arguments,
        rezultat_funkcije=result,
    )


@app.get("/")
def home():
    """Web stranica koja crta tri koraka: odluka, Python, recenica."""
    return FileResponse("static/index.html")


@app.get("/uputstvo")
def guide():
    """Isti vodič kao uputstvo.html, da se otvori iz browsera uz server."""
    return FileResponse("uputstvo.html")


@app.get("/api/saberi")
def api_add(a: float = Query(examples=[2]), b: float = Query(examples=[3])):
    """Funkcija bez modela. Swagger ovdje pokazuje da Python radi sam."""
    return {"rezultat": add_numbers(a, b)}


@app.get("/api/vrijeme")
def api_time():
    """Sat bez modela."""
    return {"rezultat": current_time()}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(body: ChatRequest):
    """Puni krug: model odluci, Python izvrsi, model napise odgovor."""
    try:
        client, model = get_llm_client()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        return await ask_with_tools(client, model, body.poruka)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=port, reload=True)
