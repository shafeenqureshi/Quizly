"""What the AI returns. `source` is a passage number, `quote` is copied text."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")  # Groq requires closed schemas


class Section(Strict):
    title: str
    body: str
    source: int
    quote: str


class Summary(Strict):
    overview: str
    items: list[Section]


class Flashcard(Strict):
    front: str
    back: str
    source: int
    quote: str


class FlashcardSet(Strict):
    items: list[Flashcard]


class Question(Strict):
    kind: Literal["mcq", "true_false"]
    prompt: str
    options: list[str]
    correct_index: int
    explanation: str
    source: int
    quote: str


class Quiz(Strict):
    items: list[Question]
