from __future__ import annotations

from typing import Protocol

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from ska.settings import get_settings


class Embedder(Protocol):
    def embed_documents(self, texts: list[str]) -> np.ndarray: ...

    def embed_query(self, text: str) -> np.ndarray: ...


class TfidfEmbedder:
    def __init__(self) -> None:
        self._vectorizer = TfidfVectorizer(max_features=20000, ngram_range=(1, 2))
        self._fitted = False
        self._matrix: np.ndarray | None = None

    def fit(self, texts: list[str]) -> None:
        self._matrix = self._vectorizer.fit_transform(texts).astype(np.float32).toarray()
        self._fitted = True

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        if not self._fitted:
            self.fit(texts)
        return self._vectorizer.transform(texts).astype(np.float32).toarray()

    def embed_query(self, text: str) -> np.ndarray:
        return self._vectorizer.transform([text]).astype(np.float32).toarray()[0]


class OpenAIEmbedder:
    def __init__(self) -> None:
        settings = get_settings()
        if not settings.openai_configured():
            raise RuntimeError("OPENAI_API_KEY required for OpenAI embeddings")
        from openai import OpenAI

        self._client = OpenAI(api_key=settings.openai_api_key)
        self._model = settings.openai_embedding_model

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        out: list[list[float]] = []
        batch = 64
        for i in range(0, len(texts), batch):
            chunk = texts[i : i + batch]
            resp = self._client.embeddings.create(model=self._model, input=chunk)
            out.extend([d.embedding for d in resp.data])
        return np.array(out, dtype=np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        resp = self._client.embeddings.create(model=self._model, input=[text])
        return np.array(resp.data[0].embedding, dtype=np.float32)


def build_embedder() -> Embedder:
    settings = get_settings()
    if settings.openai_configured():
        return OpenAIEmbedder()
    return TfidfEmbedder()