import asyncio
import os
from pathlib import Path
from typing import Any

from dotenv import dotenv_values, load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

# Load .env into os.environ
load_dotenv(dotenv_path=ENV_PATH, override=True)

try:
    from auth import get_current_user as _auth_get_current_user  # type: ignore
except Exception:
    _auth_get_current_user = None

ALLOW_DEV_NO_AUTH = os.getenv("ALLOW_DEV_NO_AUTH", "true").lower() == "true"


def get_gemini_api_key() -> str:
    """Read GEMINI_API_KEY from .env (preferred) or process environment."""
    file_key = ""
    if ENV_PATH.exists():
        vals = dotenv_values(ENV_PATH)
        file_key = (
            vals.get("GEMINI_API_KEY")
            or vals.get("GOOGLE_API_KEY")
            or ""
        ).strip()
    env_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or ""
    ).strip()
    return file_key or env_key


async def _fallback_current_user(
    authorization: str | None = Header(default=None),
) -> Any:
    if ALLOW_DEV_NO_AUTH:
        return {"mode": "dev-fallback"}
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid bearer token")
    return {"token_present": True}


# Pass directly to Depends() so FastAPI injects auth.py's own dependencies properly
current_user_dep = _auth_get_current_user or _fallback_current_user

app = FastAPI(title="CaloryHealthAdvisor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5000",
        "http://127.0.0.1:5000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


def generate_assistant_reply(user_message: str) -> str:
    api_key = get_gemini_api_key()
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail=f"GEMINI_API_KEY is missing in {ENV_PATH}",
        )

    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

    response = client.models.generate_content(
        model=model,
        contents=user_message,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are CaloryHealthAdvisor, a practical AI nutrition and fitness assistant. "
                "Give concise, safe, actionable answers."
            ),
        ),
    )
    text = (response.text or "").strip()
    return text or "No response generated."


@app.get("/health")
async def health() -> dict[str, Any]:
    key = get_gemini_api_key()
    return {
        "status": "ok",
        "provider": "gemini",
        "model": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite",
        "env_path": str(ENV_PATH),
        "env_exists": ENV_PATH.exists(),
        "gemini_key_loaded": bool(key),
        "key_len": len(key),
    }


@app.post("/api/chat")
async def chat_endpoint(
    req: ChatRequest,
    _user: Any = Depends(current_user_dep),
) -> dict[str, str]:
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    try:
        reply = await asyncio.to_thread(generate_assistant_reply, message)
        return {"reply": reply}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI request failed: {exc}")