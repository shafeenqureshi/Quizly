# Quizly / Quiz Generator

Upload notes or a textbook and get a summary, flashcards, a quiz, and answers based only on that material.

## Setup (Windows, Python 3.11+)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add a free key from [aistudio.google.com](https://aistudio.google.com).

## Run

```powershell
.venv\Scripts\python -m streamlit run app.py
```

Tests: `.venv\Scripts\python -m pytest`

**Privacy:** file text is sent to Google Gemini, which may use it on the free tier, or to Groq when Gemini fails. Do not upload private files.

Built from the [spec](specs/001-quizly/spec.md), [plan](specs/001-quizly/plan.md) and [tasks](specs/001-quizly/tasks.md).
