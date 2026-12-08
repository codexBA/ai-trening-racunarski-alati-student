"""
Mini-projekat: Pogodi Prompt
Svrha: Igra koja uči prompt engineering — AI generiše tekst iz skrivenog prompta,
       igrač pogađa koji prompt je korišten.

Pokretanje:
    uvicorn main:app --reload --port 8011
"""

import json
import random
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

app = FastAPI(
    title="Mini-projekat — Pogodi Prompt",
    description="Igra: AI generiše tekst, vi pogađate prompt",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

PROMPTS = json.loads(Path("prompts.json").read_text(encoding="utf-8"))


def get_llm_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and api_key != "sk-vas-kljuc-ovdje":
        return AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1"), "deepseek-chat"

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    return AsyncOpenAI(api_key="ollama", base_url=f"{ollama_url}/v1"), model


class GenerateResponse(BaseModel):
    round_id: int
    generated_text: str
    category: str
    difficulty: int
    model: str


class GuessRequest(BaseModel):
    round_id: int
    guess: str


class GuessResponse(BaseModel):
    score: int
    original_prompt: str
    feedback: str


active_rounds: dict[int, dict] = {}


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.post("/api/generisi", response_model=GenerateResponse)
async def generate():
    prompt_data = random.choice(PROMPTS)
    client, model = get_llm_client()

    response = await client.chat.completions.create(
        model=model,
        temperature=0.7,
        messages=[
            {"role": "system", "content": "Odgovori na bosanskom jeziku. Budi koncizan i jasan."},
            {"role": "user", "content": prompt_data["prompt"]},
        ],
    )

    generated = response.choices[0].message.content.strip()
    round_id = random.randint(10000, 99999)

    active_rounds[round_id] = {
        "prompt": prompt_data["prompt"],
        "generated": generated,
        "category": prompt_data["category"],
        "difficulty": prompt_data["difficulty"],
    }

    return GenerateResponse(
        round_id=round_id,
        generated_text=generated,
        category=prompt_data["category"],
        difficulty=prompt_data["difficulty"],
        model=model,
    )


@app.post("/api/provjeri", response_model=GuessResponse)
async def check_guess(req: GuessRequest):
    round_data = active_rounds.get(req.round_id)
    if not round_data:
        return GuessResponse(score=0, original_prompt="Runda nije pronađena.", feedback="Greška")

    original = round_data["prompt"].lower().strip()
    guess = req.guess.lower().strip()

    original_words = set(original.split())
    guess_words = set(guess.split())
    common = original_words & guess_words
    filler_words = {"napiši", "napisi", "na", "u", "i", "sa", "za", "o", "je", "se", "da", "od", "do", "koji", "koja", "koje", "kratki", "kratku", "jednu"}
    meaningful_common = common - filler_words
    meaningful_original = original_words - filler_words

    if not meaningful_original:
        score = 50
    else:
        score = min(100, int((len(meaningful_common) / len(meaningful_original)) * 100))

    if guess in original or original in guess:
        score = max(score, 90)

    if score >= 80:
        feedback = "Odlično! Gotovo ste pogodili prompt!"
    elif score >= 50:
        feedback = "Dobro! Na pravom ste tragu, ali ima razlika."
    elif score >= 25:
        feedback = "Djelimično tačno. Probajte biti precizniji."
    else:
        feedback = "Daleko od originala. Pogledajte originalni prompt i pokušajte ponovo!"

    active_rounds.pop(req.round_id, None)

    return GuessResponse(
        score=score,
        original_prompt=round_data["prompt"],
        feedback=feedback,
    )
