"""LLM provider abstraction — currently backed by Google Gemini."""
import os

import google.generativeai as genai

CHAT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "models/gemini-embedding-001")

_genai_configured = False


def _configure():
    global _genai_configured
    if not _genai_configured:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set. Add it to your .env file.")
        genai.configure(api_key=api_key)
        _genai_configured = True


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Return embedding vectors for a list of strings."""
    _configure()
    result = genai.embed_content(model=EMBED_MODEL, content=texts)
    # genai.embed_content returns {'embedding': [[...], [...]]} for batch input
    vectors = result["embedding"] if isinstance(result, dict) else result.embedding
    # Single-input responses may be flattened to one vector; normalize to list of vectors
    if vectors and isinstance(vectors[0], float):
        vectors = [vectors]
    return vectors


def chat(system_prompt: str, user_prompt: str, temperature: float = 0.4) -> str:
    """Single-turn chat completion."""
    _configure()
    model = genai.GenerativeModel(CHAT_MODEL)
    full = f"{system_prompt}\n\n{user_prompt}"
    resp = model.generate_content(full, generation_config={"temperature": temperature})
    return resp.text
