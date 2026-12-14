"""Settings and limits."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", encoding="utf-8-sig")  # real environment variables win over the file


MODEL = os.environ.get("QUIZLY_MODEL", "openai/gpt-oss-120b")
MAX_PROMPT_CHARS = 16_000  # Groq's free plan allows about 8,000 tokens a minute

FILE_TYPES = ("pdf", "docx", "pptx", "txt", "md")
MAX_FILE_BYTES = 50 * 1024 * 1024
CHARS_PER_PAGE = 3_000  # for formats that have no pages


def has_api_key() -> bool:
    return bool(os.environ.get("GROQ_API_KEY", "").strip())
