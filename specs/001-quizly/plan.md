# Plan

| File | Job |
|---|---|
| `app.py` | Streamlit screens; results live in the browser session |
| `quizly/extract.py` | File to numbered passages with page, slide or part |
| `quizly/llm.py` | All Groq calls, and checks on the replies |
| `quizly/models.py` | Shape of the replies |
| `quizly/config.py` | Model and limits; loads `.env` |

- The whole text (up to 16,000 characters, set by Groq's free limit) goes with each request, so there is no database or search index.
- Model: `openai/gpt-oss-120b` on Groq. Change it with `QUIZLY_MODEL` in `.env`.
