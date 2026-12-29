"""Central configuration loaded from .env with fail-fast key validation."""

import os
from dotenv import load_dotenv

# Why: load .env once at import time so every module shares identical settings.
load_dotenv()

PROVIDER = os.getenv("PROVIDER", "ollama").strip().lower()
MODEL = os.getenv("MODEL", "llama3.2:3b").strip()
MAX_STEPS = int(os.getenv("MAX_STEPS", "6"))

# Cloud providers require an API key; fail early instead of crashing mid-chat.
_REQUIRED_KEYS = {
    "openai": "OPENAI_API_KEY",
    "groq": "GROQ_API_KEY",
    "google_genai": "GOOGLE_API_KEY",
}

if PROVIDER in _REQUIRED_KEYS:
    key_name = _REQUIRED_KEYS[PROVIDER]
    if not os.getenv(key_name):
        raise SystemExit(
            f"Missing {key_name} for provider '{PROVIDER}'. "
            f"Set it in code/module-3/.env or switch PROVIDER=ollama."
        )
