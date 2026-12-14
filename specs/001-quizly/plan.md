# Plan

| File | Job |
|---|---|
| `app.py` | Streamlit screens; results live in the browser session |
| `quizly/extract.py` | File to numbered passages with page, slide or part |
| `quizly/llm.py` | All Gemini calls, and checks on the replies |
| `quizly/models.py` | Shape of the replies |
| `quizly/config.py` | Model and limits; loads `.env` |

- The whole text (up to 600,000 characters) goes with each request, so there is no database or search index.
- Model: `gemini-3.5-flash-lite`. On 2026-12-14 it answered in about 2 seconds while `gemini-3.8-flash` was overloaded. Change it with `QUIZLY_MODEL` in `.env`.
- Keep a reference to `genai.Client()` while calling; an unreferenced client closes itself.
- If Gemini fails, Groq (`openai/gpt-oss-120b`) answers, but only for short files (16,000 characters) because of its free limit.
