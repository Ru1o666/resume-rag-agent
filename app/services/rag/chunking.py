def chunk_text(text: str, chunk_size: int = 600, overlap: int = 80) -> list[str]:
    clean_text = " ".join(text.split())
    if not clean_text:
        return []

    chunks: list[str] = []
    start = 0
    while start < len(clean_text):
        end = start + chunk_size
        chunks.append(clean_text[start:end])
        if end >= len(clean_text):
            break
        start = max(end - overlap, start + 1)
    return chunks
