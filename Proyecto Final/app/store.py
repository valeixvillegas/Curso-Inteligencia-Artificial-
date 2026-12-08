import chromadb
from .config import CHROMA_DIR, EMBED_MODEL

_collection = None


def collection():
    global _collection
    if _collection is None:
        db = chromadb.PersistentClient(path=str(CHROMA_DIR))
        # Una colección por modelo: así nunca se mezclan vectores incompatibles.
        _collection = db.get_or_create_collection(
            name=f"componentes_{EMBED_MODEL}".replace("/", "_"),
            configuration={"hnsw": {"space": "cosine"}},
            embedding_function=None)
    return _collection


def replace_document(source: str, title: str, chunks: list[str], vectors: list[list[float]]):
    col = collection()
    col.delete(where={"source": source})  # volver a ingerir no duplica
    col.add(ids=[f"{source}::{i}" for i in range(len(chunks))], documents=chunks, embeddings=vectors,
            metadatas=[{"source": source, "title": title, "chunk": i} for i in range(len(chunks))])


def search(vector: list[float], top_k: int) -> list[dict]:
    col = collection()
    if col.count() == 0:
        return []
    r = col.query(query_embeddings=[vector], n_results=min(top_k, col.count()),
                  include=["documents", "metadatas", "distances"])
    return [{"id": i, "source": m["source"], "title": m["title"], "chunk": m["chunk"],
             "text": d, "score": round(1 - dist, 4)}
            for i, d, m, dist in zip(r["ids"][0], r["documents"][0], r["metadatas"][0], r["distances"][0])]


def stats() -> dict:
    metas = collection().get(include=["metadatas"])["metadatas"]
    return {"chunks": len(metas), "sources": sorted({m["source"] for m in metas})}
