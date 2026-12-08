def chunk_text(text: str, size: int = 220, overlap: int = 50) -> list[str]:
    """Parte el texto en ventanas de `size` palabras que se solapan `overlap` palabras."""
    if not 0 <= overlap < size:
        raise ValueError("El overlap debe ser menor que el tamaño del chunk.")
    words = text.split()
    chunks = []
    for start in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks
