import os, time
from functools import lru_cache
from google import genai
from google.genai import errors


class MissingKey(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _client(key: str):
    return genai.Client(api_key=key)


def client():
    key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not key:
        raise MissingKey("Falta GOOGLE_API_KEY. Copia .env.example a .env, pega tu clave y reinicia la API.")
    return _client(key)


def with_retry(call, attempts: int = 4):
    """Reintenta cuando se agota la cuota por minuto (429) o hay saturación (503)."""
    for i in range(attempts):
        try:
            return call()
        except errors.APIError as e:
            if e.code not in (429, 503) or i == attempts - 1:
                raise
            time.sleep(15 * (i + 1))
