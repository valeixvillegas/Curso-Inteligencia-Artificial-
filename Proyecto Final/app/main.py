import io
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from google.genai import errors
from pydantic import BaseModel, Field
from pypdf import PdfReader

from . import config, store
from .chunk import chunk_text
from .embed import embed_documents, embed_query
from .generate import ABSTAIN, generate_answer
from .google_client import MissingKey

app = FastAPI(title="RAG de componentes de PC")
EXTENSIONS = {".md", ".txt", ".pdf"}


@app.exception_handler(MissingKey)
def missing_key(_: Request, exc: MissingKey):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(errors.APIError)
def google_error(_: Request, exc: errors.APIError):
    return JSONResponse(status_code=502, content={"detail": f"Error de Google AI ({exc.code}): {exc.message}"})


def read_text(name: str, raw: bytes) -> str:
    if Path(name).suffix.lower() == ".pdf":
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages)
    return raw.decode("utf-8", errors="replace")


@app.get("/health")
def health():
    try:
        info = store.stats()
    except Exception as e:  # Chroma inaccesible
        return {"status": "degraded", "chroma": str(e)}
    return {"status": "ok", "chroma": "ok", **info,
            "embedding_model": config.EMBED_MODEL, "generation_model": config.GEN_MODEL}


@app.post("/ingest")
def ingest(files: list[UploadFile] = File(default=[]), path: str | None = Form(default=None)):
    """Recibe archivos, o `path`: un archivo o carpeta dentro de data/ ('.' = todo el corpus)."""
    docs = [(Path(f.filename).name, f.file.read()) for f in files]
    if path:
        base = config.DATA_DIR.resolve()
        target = (base / path).resolve()
        if not target.is_relative_to(base) or not target.exists():
            raise HTTPException(400, "La ruta debe existir dentro de la carpeta data/.")
        found = [target] if target.is_file() else sorted(target.rglob("*"))
        docs += [(p.name, p.read_bytes()) for p in found if p.is_file() and p.suffix.lower() in EXTENSIONS]
    if not docs:
        raise HTTPException(400, "No se recibió ningún documento.")

    documents, total, skipped = 0, 0, []
    for name, raw in docs:
        if Path(name).suffix.lower() not in EXTENSIONS:
            skipped.append(f"{name}: formato no admitido")
            continue
        try:
            text = read_text(name, raw)
        except Exception:
            skipped.append(f"{name}: no se pudo leer")
            continue
        chunks = chunk_text(text, config.CHUNK_SIZE, config.CHUNK_OVERLAP)
        if not chunks:
            skipped.append(f"{name}: sin texto (¿PDF escaneado?)")
            continue
        title = text.strip().splitlines()[0].lstrip("# ")[:100]
        store.replace_document(name, title, chunks, embed_documents(chunks))
        documents += 1
        total += len(chunks)
    return {"documents": documents, "chunks": total, "skipped": skipped}


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=4, ge=1, le=10)


@app.post("/query")
def query(q: Query):
    if not q.question.strip():
        raise HTTPException(422, "La pregunta está en blanco.")
    if store.collection().count() == 0:
        return {"answer": ABSTAIN + " El índice está vacío: primero carga documentos.",
                "citations": [], "abstained": True}
    hits = store.search(embed_query(q.question), q.top_k)
    evidence = [h for h in hits if h["score"] >= config.MIN_SCORE]
    if not evidence:
        return {"answer": ABSTAIN, "citations": [], "abstained": True}
    answer, abstained = generate_answer(q.question, evidence)
    return {"answer": answer, "citations": [] if abstained else evidence, "abstained": abstained}
