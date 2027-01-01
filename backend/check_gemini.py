import sys

from google import genai

from app.config.settings import settings

if not settings.gemini_api_key:
    sys.exit("GEMINI_API_KEY is missing. Add it to backend/.env")

client = genai.Client(api_key=settings.gemini_api_key)

try:
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents="Hello! Introduce yourself.",
    )
except Exception as error:
    sys.exit(f"Gemini request failed: {error}")

print(response.text)
