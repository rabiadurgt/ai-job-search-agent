import pytest
from docx import Document
from pypdf import PdfWriter

from job_search_agent.core.exceptions import ApplicationError
from job_search_agent.services.cv_parser import extract_cv_text


def test_extract_text_from_docx(tmp_path):
    file_path = tmp_path / "sample_cv.docx"

    document = Document()
    document.add_paragraph("Rabia Durgut")
    document.add_paragraph("Computer Engineering")
    document.save(file_path)

    text = extract_cv_text(file_path)

    assert "Rabia Durgut" in text
    assert "Computer Engineering" in text


def test_extract_text_from_pdf(tmp_path):
    file_path = tmp_path / "sample_cv.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)

    with open(file_path, "wb") as file:
        writer.write(file)

    with pytest.raises(ApplicationError):
        extract_cv_text(file_path)


def test_extract_cv_text_with_missing_file(tmp_path):
    file_path = tmp_path / "missing_cv.pdf"

    with pytest.raises(ApplicationError, match="CV file not found"):
        extract_cv_text(file_path)


def test_extract_cv_text_with_unsupported_format(tmp_path):
    file_path = tmp_path / "sample_cv.txt"
    file_path.write_text("Sample CV", encoding="utf-8")

    with pytest.raises(ApplicationError, match="Unsupported CV format"):
        extract_cv_text(file_path)


def test_extract_cv_text_with_empty_docx(tmp_path):
    file_path = tmp_path / "empty_cv.docx"

    document = Document()
    document.save(file_path)

    with pytest.raises(ApplicationError, match="No readable text"):
        extract_cv_text(file_path)