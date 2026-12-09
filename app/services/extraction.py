from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


def extract_text(filename: str, content: bytes) -> str:
    """Extract plain text from a .pdf or .txt file."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        return content.decode("utf-8")
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() for page in reader.pages)
    raise ValueError("Only .pdf and .txt files are supported.")
