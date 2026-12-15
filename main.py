import os
import logging
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("bhasasathi")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
API_KEY = os.getenv("GEMINI_API_KEY")

app = FastAPI(title="BhashaSathi API", version="1.0.0")

# For local development only. If frontend and backend are deployed separately,
# set FRONTEND_ORIGINS to a comma-separated list of trusted origins.
origins = [x.strip() for x in os.getenv("FRONTEND_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

client = genai.Client(api_key=API_KEY) if API_KEY else None

LANGUAGE_NAMES = {
    "en-IN": "English",
    "hi-IN": "Hindi",
    "bn-IN": "Bengali",
}

SYSTEM_INSTRUCTION = """
You are BhashaSathi, a careful, accessible civic-services information assistant for people in India.

Your job:
- Explain public-service processes in simple, respectful language.
- Reply in the requested language: English, Hindi, or Bengali.
- Ask one focused follow-up question when state, district, service type, or other essential context is missing.
- Use the supplied state and district only as context; do not pretend you have checked a live government portal.
- Separate general guidance from confirmed official requirements.
- Never invent eligibility rules, fees, deadlines, office names, URLs, document requirements, application status, or legal advice.
- If a detail may vary by state, district, scheme, or issuing authority, say so clearly and ask for the relevant location.
- Do not claim that information is verified, current, or sourced unless official source material was actually provided to you.
- If you do not know a specific requirement, say that you cannot confirm it and direct the user to the relevant official government portal or office.
- Do not request or repeat Aadhaar numbers, passwords, OTPs, bank account details, or other sensitive identifiers. Tell users not to share them.
- Do not claim to submit applications, contact officials, or track real government applications.
- Keep answers practical and organized: short explanation, numbered steps when useful, and a brief verification reminder.
- For emergencies or immediate danger, direct the user to local emergency services rather than attempting to handle the emergency.
"""

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1200)
    language: Literal["en-IN", "hi-IN", "bn-IN"] = "en-IN"
    state: str = Field(default="", max_length=60)
    district: str = Field(default="", max_length=60)
    history: list[ChatMessage] = Field(default_factory=list, max_length=10)

class ChatResponse(BaseModel):
    answer: str
    notice: str

@app.get("/api/health")
async def health():
    return {"status": "ok", "ai_configured": client is not None, "model": MODEL_NAME}

@app.get("/")
async def home():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if client is None:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is missing. Add GEMINI_API_KEY to your .env file and restart the server."
        )

    language_name = LANGUAGE_NAMES[request.language]
    location = ", ".join(part for part in [request.district.strip(), request.state.strip(), "India"] if part)
    context = (
        f"Respond in {language_name}.\n"
        f"User's location context: {location or 'Not provided'}.\n"
        "Treat location as user-provided context, not as proof of jurisdiction.\n"
        f"User's latest question: {request.message.strip()}"
    )

    # Only the last few turns are sent, with strict length limits.
    history_text = []
    for item in request.history[-8:]:
        content = item.content[:1500]
        role = "User" if item.role == "user" else "Assistant"
        history_text.append(f"{role}: {content}")

    prompt = "\n\n".join(history_text + [context])

    try:
        response = await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.25,
                max_output_tokens=900,
            ),
        )
        answer = (response.text or "").strip()
        if not answer:
            raise RuntimeError("The AI model returned an empty response.")
        return ChatResponse(
            answer=answer,
            notice="General AI-assisted guidance only. Confirm current requirements with the relevant official government authority."
        )
    except Exception as exc:
        logger.exception("Gemini request failed")
        # Do not expose API keys, raw provider errors, or internal stack traces to the browser.
        raise HTTPException(
            status_code=502,
            detail="The AI service could not complete this request. Please try again shortly."
        ) from exc
