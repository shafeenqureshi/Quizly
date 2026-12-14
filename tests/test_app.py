import io
from types import SimpleNamespace

import docx
import pptx
import pypdf
import pytest
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from streamlit.testing.v1 import AppTest

from quizly import llm
from quizly.errors import QuizlyError
from quizly.extract import extract
from quizly.models import Flashcard, FlashcardSet, Question, Quiz, Section, Summary

PARTS = [("bio.pdf, page 1", "Photosynthesis takes place in the chloroplast."), ("bio.pdf, page 2", "It releases oxygen.")]


def fake(monkeypatch, text):
    monkeypatch.setattr(llm, "_call", lambda *args: text)


def question(**changes):
    base = dict(kind="mcq", prompt="Where?", options=["a", "b", "c", "d"], correct_index=2, explanation="e", source=1, quote="takes place in the CHLOROPLAST")
    return Question(**base | changes)


def test_extract_office_and_text():
    out = io.BytesIO()
    document = docx.Document()
    document.add_paragraph("Hello")
    document.add_table(1, 1).cell(0, 0).text = "Cell"
    document.save(out)
    assert extract("a.docx", out.getvalue()) == [("a.docx, part 1", "Hello\nCell")]

    out = io.BytesIO()
    deck = pptx.Presentation()
    deck.slides.add_slide(deck.slide_layouts[5]).shapes.title.text = "Cells"
    deck.save(out)
    assert extract("a.pptx", out.getvalue()) == [("a.pptx, slide 1", "Cells")]
    assert extract("a.txt", "اردو".encode()) == [("a.txt, part 1", "اردو")]


def test_extract_pdf_keeps_page_numbers():
    writer = pypdf.PdfWriter()
    for text in (b"", b"BT /F1 12 Tf 50 700 Td (Cells divide) Tj ET"):
        page = writer.add_blank_page(600, 800)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        stream = DecodedStreamObject()
        stream.set_data(text)
        page[NameObject("/Contents")] = writer._add_object(stream)
    out = io.BytesIO()
    writer.write(out)
    assert extract("a.pdf", out.getvalue()) == [("a.pdf, page 2", "Cells divide")]


@pytest.mark.parametrize("name, data", [("a.exe", b"x"), ("a.pdf", b"broken"), ("a.txt", b"  ")])
def test_bad_files(name, data):
    with pytest.raises(QuizlyError):
        extract(name, data)


def test_quiz_drops_bad_questions_and_keeps_the_right_answer(monkeypatch):
    items = [question(), question(quote="invented"), question(source=9), question(options=["a", "a", "b", "c"]), question(correct_index=4)]
    fake(monkeypatch, Quiz(items=items).model_dump_json())
    result = llm.quiz(PARTS, 5, "easy", "English").items
    assert len(result) == 1
    assert result[0].options[result[0].correct_index] == "c"


def test_ask(monkeypatch):
    fake(monkeypatch, "In the chloroplast [1, 2] [7].")
    assert llm.ask(PARTS, [], "Where?") == ("In the chloroplast [1][2] .", [1, 2])
    fake(monkeypatch, "Oxygen【2】.")
    assert llm.ask(PARTS, [], "What?") == ("Oxygen[2].", [2])
    fake(monkeypatch, "NOT_IN_MATERIAL")
    assert llm.ask(PARTS, [], "World Cup?")[1] == []


def test_groq_is_the_backup(monkeypatch):
    def broken(*args):
        raise QuizlyError("Gemini is busy.")

    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setenv("GROQ_API_KEY", "x")
    monkeypatch.setattr(llm, "_groq", lambda *args: "from groq")
    monkeypatch.setattr(llm, "_gemini", lambda *args: "from gemini")
    assert llm._call("s", "p") == "from gemini"
    monkeypatch.setattr(llm, "_gemini", broken)
    assert llm._call("s", "p") == "from groq"
    with pytest.raises(QuizlyError, match="busy.*smaller file"):
        llm._call("s", "p" * 20_000)


def test_whole_app(monkeypatch):
    monkeypatch.setattr(llm, "summary", lambda *a: Summary(overview="Overview!", items=[Section(title="T", body="B", source=1, quote="x")]))
    monkeypatch.setattr(llm, "flashcards", lambda *a: FlashcardSet(items=[Flashcard(front="F", back="BACK", source=2, quote="x")]))
    monkeypatch.setattr(llm, "quiz", lambda *a: Quiz(items=[question()]))
    monkeypatch.setattr(llm, "ask", lambda *a: ("Answer [1]", [1]))
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not app.exception and "Tick the box" in app.info[0].value
    app.checkbox[0].check().run()
    app.file_uploader[0].upload("bio.txt", b"Photosynthesis. " * 300, "text/plain").run()

    def click(label):
        next(b for b in app.button if b.label == label).click().run()
        assert not app.exception

    def shown():
        return " ".join(m.value for m in app.markdown)

    click("Create summary")
    assert "Overview!" in shown()
    click("Create flashcards")
    assert "BACK" not in shown()
    click("Flip")
    assert "BACK" in shown()
    click("Create quiz")
    assert "Correct answer" not in shown()
    app.radio[0].set_value("c")
    click("Submit (blank counts as wrong)")
    assert app.metric[0].value == "1 / 1"
    click("Try again")
    assert app.radio[0].value is None
    app.chat_input[0].set_value("Where?").run()
    assert not app.exception and "Answer [1]" in shown()
