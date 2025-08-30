import re
from pathlib import Path

import chardet
from PyPDF2 import PdfReader
from bs4 import BeautifulSoup
import markdown as md


def split_text(text: str, chunk_size: int = 900, chunk_overlap: int = 150) -> list[str]:
    """
    Recursively split a long text into smaller chunks of at most chunk_size
    characters, overlapping by chunk_overlap characters.  Attempts to break
    at sentence boundaries.
    """
    text = re.sub(r"\s+", " ", text or "").strip()
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        # Try to find a period close to the end of this chunk to split on
        period = text.rfind(". ", start, end)
        if period != -1 and period > start + 200:
            end = period + 2
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = max(end - chunk_overlap, end)
    return chunks


def read_any(path: Path) -> str:
    """
    Read the contents of a file at the given path and return it as a plain
    text string.  Supports PDF, Markdown, HTML and plain text.  Uses
    chardet to guess the encoding for plain text formats.
    """
    ext = path.suffix.lower()
    if ext == ".pdf":
        reader = PdfReader(str(path))
        return " ".join(page.extract_text() or "" for page in reader.pages)
    elif ext in (".md", ".markdown"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        html = md.markdown(text)
        return BeautifulSoup(html, "html.parser").get_text(" ")
    elif ext in (".html", ".htm"):
        html = path.read_text(encoding="utf-8", errors="ignore")
        return BeautifulSoup(html, "html.parser").get_text(" ")
    else:
        raw = path.read_bytes()
        enc = chardet.detect(raw)["encoding"] or "utf-8"
        return raw.decode(enc, errors="ignore")