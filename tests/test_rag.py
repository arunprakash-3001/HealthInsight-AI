from src.rag.chunking import chunk_text


def test_chunk_text_creates_overlapping_chunks():
    chunks = chunk_text("a " * 1000, chunk_size=100, overlap=20)

    assert len(chunks) > 1
    assert all(chunks)

