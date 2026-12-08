import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")
GEN_MODEL = os.getenv("GEN_MODEL", "gemini-3.5-flash-lite")
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.55"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "220"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", ROOT / "chroma"))
DATA_DIR = ROOT / "data"
