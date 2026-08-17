from app.services.chunking import chunk_text


def test_chunk_text_splits_long_text():
    text = "word " * 2000
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    assert len(chunks) > 1
    assert all(isinstance(c, str) and c.strip() for c in chunks)


def test_chunk_text_empty_returns_empty_list():
    assert chunk_text("") == []


def test_chunk_text_short_text_single_chunk():
    chunks = chunk_text("A short document.", chunk_size=400, overlap=50)
    assert len(chunks) == 1
