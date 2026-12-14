# Quizly

Study app: upload notes or textbooks, get summaries, flashcards, quizzes and grounded Q&A. Streamlit + Gemini API (free tier), Python 3.11+.

This project is spec-driven. Read in this order before changing code:

1. `specs/constitution.md`: rules that always apply
2. `specs/001-quizly/spec.md`: what it must do
3. `specs/001-quizly/plan.md`: how it is built
4. `specs/001-quizly/tasks.md`: what is next

## Working here

- Take the next unticked task. Do only that task, with its tests, and tick it when "Done when" is met.
- If the spec is unclear or wrong, stop and ask, then update the spec before the code.
- New feature: add `specs/002-<name>/` with the same three files.
- `quizly/` never imports `streamlit`.
- `pytest` must pass offline.
- Never read, print or commit `.env`; it holds the API key.
