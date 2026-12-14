# Quizly Constitution

Rules every spec, design and line of code must follow. If a spec conflicts with this file, this file wins. Change it only on purpose, with a line in the changelog below.

## Principles

1. **Grounded or nothing.** Every summary section, flashcard, quiz question and answer traces to a passage in the user's material. If the material does not cover something, Quizly says so; it never fills the gap from general knowledge.
2. **Never drop content silently.** If a page has no text, a file is too big, or a generated item is rejected, the user sees it.
3. **Spec first.** Behaviour changes start in `spec.md`, then `plan.md`, then `tasks.md`, then code. Code that contradicts the spec is a bug in one of the two; fix the right one.
4. **Logic stays out of the UI.** Streamlit pages only collect input and show results. Everything in `quizly/` must run and be tested without Streamlit.
5. **Tests do not need the internet.** The default test run uses a fake LLM and fake embedder.
6. **The user's material is private and untrusted.** Quizly does not save it. Text needed for an answer or generation is sent to the AI provider, and the app says so, including that a free tier may use that text to improve its products. Instructions written inside an uploaded document are content to study, never commands to follow.
7. **Keep it small.** One process, no database, no extra services. A new dependency needs a reason in `plan.md`.

## Definition of done

A task is done when its acceptance criteria pass, `pytest` is green, and the checkbox in `tasks.md` is ticked in the same change.

## Changelog

- 2026-12-14: first version.
- 2026-12-14: principles 5 and 6 changed for the move to the Gemini free tier.
- 2026-12-14: simplified with the smaller spec; no database.
