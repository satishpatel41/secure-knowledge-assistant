from __future__ import annotations

import json
import pickle
from dataclasses import asdict
from pathlib import Path

import numpy as np

from ska.embeddings import TfidfEmbedder, build_embedder
from ska.ingestion import SectionChunk, load_sample_docs
from ska.settings import get_settings


def _cosine(a: np.ndarray, b: np.ndarray) -> float:
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


class KnowledgeStore:
    def __init__(self, chunks: list[SectionChunk], vectors: np.ndarray) -> None:
        self.chunks = chunks
        self.vectors = vectors

    @classmethod
    def build(cls, handbook_level: str = "subsection") -> "KnowledgeStore":
        settings = get_settings()
        docs_dir = settings.resolved_sample_docs()
        chunks = load_sample_docs(docs_dir, handbook_level=handbook_level)
        texts = [f"{c.title}\n{c.section_title}\n{c.text}" for c in chunks]
        embedder = build_embedder()
        if isinstance(embedder, TfidfEmbedder):
            embedder.fit(texts)
            vectors = embedder.embed_documents(texts)
        else:
            vectors = embedder.embed_documents(texts)
        return cls(chunks, vectors)

    def save(self, path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True)
        with (path / "chunks.pkl").open("wb") as f:
            pickle.dump(self.chunks, f)
        np.save(path / "vectors.npy", self.vectors)
        meta = {"count": len(self.chunks)}
        (path / "meta.json").write_text(json.dumps(meta))

    @classmethod
    def load(cls, path: Path) -> "KnowledgeStore":
        with (path / "chunks.pkl").open("rb") as f:
            chunks = pickle.load(f)
        vectors = np.load(path / "vectors.npy")
        return cls(chunks, vectors)


_STORE: KnowledgeStore | None = None


def get_store(handbook_level: str | None = None) -> KnowledgeStore:
    global _STORE
    settings = get_settings()
    level = handbook_level or settings.handbook_chunk_level
    index_path = settings.resolved_index_dir() / level
    if _STORE is None:
        if (index_path / "chunks.pkl").exists():
            _STORE = KnowledgeStore.load(index_path)
        else:
            _STORE = KnowledgeStore.build(handbook_level=level)
            _STORE.save(index_path)
    return _STORE


def reset_store() -> None:
    global _STORE
    _STORE = None