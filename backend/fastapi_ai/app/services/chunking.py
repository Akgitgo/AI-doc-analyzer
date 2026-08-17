import tiktoken

from ..config import settings

_encoder = tiktoken.get_encoding("cl100k_base")


def chunk_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    """Sliding-window token chunking, so chunk boundaries respect model context limits."""
    chunk_size = chunk_size or settings.chunk_size_tokens
    overlap = overlap or settings.chunk_overlap_tokens

    if not text.strip():
        return []

    tokens = _encoder.encode(text)
    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + chunk_size, len(tokens))
        chunk_tokens = tokens[start:end]
        chunks.append(_encoder.decode(chunk_tokens))
        if end == len(tokens):
            break
        start = end - overlap

    return chunks
