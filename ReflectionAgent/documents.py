from pathlib import Path

from pypdf import PdfReader


def read_document(path: str) -> str:
    """Return the text of a PDF or plain-text file."""
    # Windows "Copy as path" wraps the path in quotes.
    file = Path(path.strip().strip('"'))
    if file.suffix.lower() == ".pdf":
        text = "\n".join(page.extract_text() for page in PdfReader(file).pages)
    else:
        text = file.read_text(encoding="utf-8-sig")
    if not text.strip():
        raise ValueError(f"No text found in {file}. Is it a scanned image?")
    return text
