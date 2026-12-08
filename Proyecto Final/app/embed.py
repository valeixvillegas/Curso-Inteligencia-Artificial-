from google.genai import types
from .config import EMBED_MODEL
from .google_client import client, with_retry


def _embed(texts: list[str], task: str) -> list[list[float]]:
    vectors = []
    for i in range(0, len(texts), 20):  # lotes pequeños para respetar la cuota
        batch = texts[i:i + 20]
        result = with_retry(lambda: client().models.embed_content(
            model=EMBED_MODEL, contents=batch, config=types.EmbedContentConfig(task_type=task)))
        vectors.extend(e.values for e in result.embeddings)
    return vectors


def embed_documents(texts: list[str]) -> list[list[float]]:
    return _embed(texts, "RETRIEVAL_DOCUMENT")


def embed_query(text: str) -> list[float]:
    return _embed([text], "RETRIEVAL_QUERY")[0]
