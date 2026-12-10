"""RAG pipeline: load approved knowledge docs, chunk, embed, retrieve."""
import re
from pathlib import Path

import numpy as np

import llm

KB_DIR = Path(__file__).parent / "knowledge_base"
CACHE_FILE = Path(__file__).parent / "embeddings_cache.npy"
META_FILE = Path(__file__).parent / "chunks_meta.txt"
CHUNK_SIZE = 600          # characters per chunk
CHUNK_OVERLAP = 120
TOP_K = 3                # retrieved chunks passed to the prompt
SIMILARITY_THRESHOLD = 0.25  # below this, treat as "no relevant evidence"


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks on paragraph/line boundaries."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n|\n", text) if p.strip()]
    chunks, buf = [], ""
    for p in paragraphs:
        if len(buf) + len(p) + 1 <= size:
            buf = f"{buf}\n{p}" if buf else p
        else:
            if buf:
                chunks.append(buf)
            # start new chunk with overlap tail of previous buffer
            buf = (buf[-overlap:] + "\n" + p).strip() if buf else p
    if buf:
        chunks.append(buf)
    return chunks


def _load_chunks() -> list[dict]:
    chunks = []
    for path in sorted(KB_DIR.glob("*.md")):
        source = path.stem.replace("_", " ").title()
        for i, chunk in enumerate(chunk_text(path.read_text(encoding="utf-8"))):
            chunks.append({"text": chunk, "source": source, "chunk_id": f"{source}#{i}"})
    return chunks


def _embed(texts: list[str]) -> np.ndarray:
    return np.array(llm.embed_texts(texts), dtype=np.float32)


def _cosine(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (a @ b.T) / (np.linalg.norm(a, axis=1, keepdims=True) * np.linalg.norm(b, axis=1, keepdims=True) + 1e-9)


class Retriever:
    """Embeds knowledge-base chunks once (cached on disk), then retrieves top-K per query."""

    def __init__(self):
        self.chunks = _load_chunks()
        self.embeddings = self._load_or_build_embeddings()

    def _load_or_build_embeddings(self) -> np.ndarray:
        if CACHE_FILE.exists() and META_FILE.exists():
            meta = META_FILE.read_text(encoding="utf-8")
            current = "\n".join(c["text"] for c in self.chunks)
            if meta == current:
                return np.load(CACHE_FILE)
        emb = _embed([c["text"] for c in self.chunks])
        np.save(CACHE_FILE, emb)
        META_FILE.write_text("\n".join(c["text"] for c in self.chunks), encoding="utf-8")
        return emb

    def retrieve(self, query: str, top_k: int = TOP_K) -> tuple[list[dict], list[float]]:
        q_emb = _embed([query])
        scores = _cosine(q_emb, self.embeddings)[0]
        idx = np.argsort(scores)[::-1][:top_k]
        results = [{**self.chunks[i], "score": float(scores[i])} for i in idx]
        return results, [float(scores[i]) for i in idx]
