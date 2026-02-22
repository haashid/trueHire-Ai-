"""
File parser utility — extracts plain text from PDF, DOCX, and TXT files.
"""
import io
from typing import Optional


def parse_pdf(data: bytes) -> str:
    """Extract text from a PDF buffer using PyMuPDF."""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=data, filetype="pdf")
        pages = [page.get_text() for page in doc]
        doc.close()
        return "\n".join(pages).strip()
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {e}")


def parse_docx(data: bytes) -> str:
    """Extract text from a DOCX buffer using python-docx."""
    try:
        from docx import Document
        doc = Document(io.BytesIO(data))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs).strip()
    except Exception as e:
        raise ValueError(f"Failed to parse DOCX: {e}")


def parse_txt(data: bytes) -> str:
    """Decode plain text with encoding fallback."""
    for encoding in ["utf-8", "latin-1", "cp1252"]:
        try:
            return data.decode(encoding).strip()
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode text file — try saving as UTF-8")


def parse_file(filename: str, data: bytes) -> str:
    """Auto-detect file type and extract text."""
    name_lower = filename.lower()
    if name_lower.endswith(".pdf"):
        return parse_pdf(data)
    elif name_lower.endswith(".docx"):
        return parse_docx(data)
    elif name_lower.endswith(".txt") or name_lower.endswith(".md"):
        return parse_txt(data)
    else:
        # Try plain text as fallback
        try:
            return parse_txt(data)
        except Exception:
            raise ValueError(f"Unsupported file type: {filename}")
