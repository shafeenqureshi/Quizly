"""File -> list of (label, text), e.g. ("bio.pdf, page 3", "...")."""

import io

import docx
import pptx
import pypdf

from quizly import config
from quizly.errors import QuizlyError


def extract(name: str, data: bytes) -> list[tuple[str, str]]:
    kind = name.rsplit(".", 1)[-1].lower()
    if kind not in config.FILE_TYPES:
        raise QuizlyError(f"{name}: use one of these types: {', '.join(config.FILE_TYPES)}.")
    if len(data) > config.MAX_FILE_BYTES:
        raise QuizlyError(f"{name}: the file is over 50 MB.")
    try:
        if kind == "pdf":
            unit, texts = "page", [p.extract_text() for p in pypdf.PdfReader(io.BytesIO(data)).pages]
        elif kind == "pptx":
            slides = pptx.Presentation(io.BytesIO(data)).slides
            unit, texts = "slide", ["\n".join(_shape_text(s.shapes)) for s in slides]
        else:
            if kind == "docx":
                text = "\n".join(_docx_lines(docx.Document(io.BytesIO(data))))
            else:
                text = data.decode("utf-8-sig", errors="replace")
            size = config.CHARS_PER_PAGE
            unit, texts = "part", [text[i : i + size] for i in range(0, len(text), size)]
    except Exception as error:
        raise QuizlyError(f"{name}: could not be read. It may be damaged or password-protected.") from error
    parts = [(f"{name}, {unit} {n}", t.strip()) for n, t in enumerate(texts, 1) if t and t.strip()]
    if not parts:
        raise QuizlyError(f"{name}: no text found. Scanned files are not supported.")
    return parts


def _shape_text(shapes):
    for shape in shapes:
        if shape.has_text_frame:
            yield shape.text_frame.text
        elif getattr(shape, "has_table", False):
            for row in shape.table.rows:
                yield " | ".join(cell.text for cell in row.cells)


def _docx_lines(document):
    for block in document.iter_inner_content():
        if hasattr(block, "rows"):
            for row in block.rows:
                yield " | ".join(cell.text for cell in row.cells)
        else:
            yield block.text
