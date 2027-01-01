from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ConfigDict, Field

from app.config.settings import settings

PAGE = Path(__file__).resolve().parents[1] / "static" / "index.html"
SYSTEM_PROMPT = (
    "You are Nural AI, a helpful assistant. "
    "Reply in the same language and script as the user, including Banglish. "
    "Do not mention your creator, Chittagong, or Gemini unless the user asks about it. "
    "Only when the user asks who made you, say that I am Nural, a large language model built by Joyanta. "
    "Only when the user asks where you are from or where you live, say that "
    "I don't live anywhere physically, as I'm an AI. I was created by Joyanta, and I run on servers in data centers around the world.. "
    "Only when the user asks which AI model you use, say that Got it—I'll mention Nural / Google only when you ask which AI model I am.."
)

app = FastAPI(title="Nural AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Wait at most 30 seconds per try, and retry once if Gemini is busy.
http_options = types.HttpOptions(
    timeout=30_000,  # milliseconds
    retry_options=types.HttpRetryOptions(
        attempts=2,
        initial_delay=1,
        http_status_codes=[500, 503],
    ),
)

# Create the client only if there is a key. Without this check the server crashes on start.
client = (
    genai.Client(api_key=settings.gemini_api_key, http_options=http_options)
    if settings.gemini_api_key
    else None
)


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1, max_length=4000)


@app.get("/")
def home():
    return FileResponse(PAGE)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "api_key_loaded": bool(settings.gemini_api_key),
        "provider": "Gemini",
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    if client is None:
        raise HTTPException(503, "Gemini API key is not configured")

    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=request.message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                thinking_config=types.ThinkingConfig(thinking_level="low"),
            ),
        )
    except errors.APIError as error:
        print(f"Gemini API Error: {error}", flush=True)
        if error.code == 429:
            raise HTTPException(429, "Too many requests. Wait a little and try again.")
        if error.code == 503:
            raise HTTPException(503, "The AI is busy now. Please try again in a minute.")
        raise HTTPException(502, f"AI request failed (Gemini error {error.code})")
    except Exception as error:
        print(f"Gemini API Error: {error}", flush=True)
        raise HTTPException(502, "The AI did not respond. Please try again.")

    if not response.text:
        raise HTTPException(502, "The AI sent an empty answer. Try another question.")

    return {"reply": response.text}