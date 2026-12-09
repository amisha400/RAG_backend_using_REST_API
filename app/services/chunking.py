import re

from app.schemas import ChunkingStrategy

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def fixed_size_chunks(text: str) -> list[str]:
    """Split text into fixed-size character windows with overlap."""
    step = CHUNK_SIZE - CHUNK_OVERLAP
    return [text[i : i + CHUNK_SIZE] for i in range(0, len(text), step)]


def sentence_chunks(text: str) -> list[str]:
    """Group whole sentences into chunks of at most CHUNK_SIZE characters."""
    chunks: list[str] = []
    current = ""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if current and len(current) + len(sentence) + 1 > CHUNK_SIZE:
            chunks.append(current)
            current = ""
        current = f"{current} {sentence}".strip()
        # A single sentence longer than the limit has to be cut.
        while len(current) > CHUNK_SIZE:
            chunks.append(current[:CHUNK_SIZE])
            current = current[CHUNK_SIZE:]
    if current:
        chunks.append(current)
    return chunks


def chunk_text(text: str, strategy: ChunkingStrategy) -> list[str]:
    splitter = (
        fixed_size_chunks if strategy == ChunkingStrategy.FIXED else sentence_chunks
    )
    return [chunk.strip() for chunk in splitter(text) if chunk.strip()]
