# Quizly / Quiz Generator

Upload notes or a textbook and get a summary, flashcards, a quiz, and answers based only on that material.

## Setup (Windows, Python 3.11+)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add a free key from [console.groq.com](https://console.groq.com/keys).

**Limit:** about 5 to 8 pages of text at a time, because of Groq's free plan.

## Run

```powershell
.venv\Scripts\python -m streamlit run app.py
```

Tests: `.venv\Scripts\python -m pytest`

**Privacy:** file text is sent to Groq, an online AI service. Do not upload private files.

Built from the [spec](specs/001-quizly/spec.md), [plan](specs/001-quizly/plan.md) and [tasks](specs/001-quizly/tasks.md).
