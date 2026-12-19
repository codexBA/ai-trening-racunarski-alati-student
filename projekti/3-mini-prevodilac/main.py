"""
Mini-projekat: AI Prevodilac
Svrha: Demonstrira korištenje system prompta za prevođenje teksta

Pokretanje:
    uvicorn main:app --reload --port 8010
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

app = FastAPI(
    title="Mini-projekat — AI Prevodilac",
    description="Prevođenje teksta između bhs, engleskog, njemačkog i turskog",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")


def get_llm_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key and api_key != "sk-vas-kljuc-ovdje":
        return AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1"), "deepseek-chat"

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL_SMALL", "llama3.2:1b")
    return AsyncOpenAI(api_key="ollama", base_url=f"{ollama_url}/v1"), model


LANGUAGES = {
    "bs": "bhs",
    "en": "engleski",
    "de": "njemački",
    "es": "španski",
}


class TranslateRequest(BaseModel):
    text: str
    source_lang: str
    target_lang: str


class TranslateResponse(BaseModel):
    translation: str
    source_lang: str
    target_lang: str
    model: str


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/api/languages")
async def get_languages():
    return LANGUAGES


@app.post("/api/prevedi", response_model=TranslateResponse)
async def translate(req: TranslateRequest):
    client, model = get_llm_client()

    source_name = LANGUAGES.get(req.source_lang, req.source_lang)
    target_name = LANGUAGES.get(req.target_lang, req.target_lang)

    system_prompt = (
        f"Ti si profesionalni prevodilac. Prevedi tekst s {source_name}og na {target_name} jezik. "
        "Vrati SAMO prevod, bez objašnjenja, bez komentara, bez navodnika. "
        "Zadrži originalni ton i stil teksta."
    )

    response = await client.chat.completions.create(
        model=model,
        temperature=0.3,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": req.text},
        ],
    )

    translation = response.choices[0].message.content.strip()

    return TranslateResponse(
        translation=translation,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
        model=model,
    )
