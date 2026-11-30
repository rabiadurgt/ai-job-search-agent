"""CV text extraction for PDF and DOCX files."""

from pathlib import Path

from docx import Document
from pypdf import PdfReader

from job_search_agent.core.exceptions import ApplicationError


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def extract_text_from_pdf(file_path: Path) -> str:
    """Extract text from a PDF file."""

    try:
        reader = PdfReader(file_path)

        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]

        text = "\n".join(pages).strip()

        if not text:
            raise ApplicationError(
                "No readable text found in the PDF file."
            )

        return text

    except ApplicationError:
        raise
    except Exception as exc:
        raise ApplicationError(
            f"Failed to extract text from PDF: {exc}"
        ) from exc



def extract_text_from_docx(file_path: Path) -> str:
    """Extract text from paragraphs and tables in a DOCX file."""

    try:
        document = Document(file_path)

        text_parts = []

        # Extract paragraph text.
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text.strip())

        # Extract text from tables.
        for table in document.tables:
            for row in table.rows:
                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if row_text:
                    text_parts.append(" | ".join(row_text))

        text = "\n".join(text_parts).strip()

        if not text:
            raise ApplicationError(
                "No readable text found in the DOCX file."
            )

        return text

    except ApplicationError:
        raise
    except Exception as exc:
        raise ApplicationError(
            f"Failed to extract text from DOCX: {exc}"
        ) from exc



def extract_cv_text(file_path: str | Path) -> str:
    """Extract text from a supported CV file."""

    path = Path(file_path)

    if not path.exists():
        raise ApplicationError(
            f"CV file not found: {path.name}"
        )

    if not path.is_file():
        raise ApplicationError(
            "The provided path is not a file."
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(path)

    if extension == ".docx":
        return extract_text_from_docx(path)

    supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))

    raise ApplicationError(
        f"Unsupported CV format: {extension}. "
        f"Supported formats: {supported}"
    )