"""Settings and limits."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", encoding="utf-8-sig")  # real environment variables win over the file


MODEL = os.environ.get("QUIZLY_MODEL", "gemini-3.5-flash-lite")  # fast; gemini-3.8-flash is stronger but often busy

GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_MAX_CHARS = 16_000  # its free plan allows about 8,000 tokens a minute

FILE_TYPES = ("pdf", "docx", "pptx", "txt", "md")
MAX_FILE_BYTES = 50 * 1024 * 1024
CHARS_PER_PAGE = 3_000  # for formats that have no pages


MAX_MATERIAL_CHARS = 600_000  # roughly 150,000 to 200,000 tokens



def has_gemini_key() -> bool:
    return any(os.environ.get(n, "").strip() for n in ("GEMINI_API_KEY", "GOOGLE_API_KEY"))


def has_groq_key() -> bool:
    return bool(os.environ.get("GROQ_API_KEY", "").strip())
