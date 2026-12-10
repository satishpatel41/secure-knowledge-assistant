from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ska.auth import allowed_teams
from ska.constants import NOT_FOUND_MESSAGE
from ska.embeddings import TfidfEmbedder, build_embedder
from ska.ingestion import SectionChunk
from ska.lexical import content_terms, coverage, term_in
from ska.store import KnowledgeStore, get_store


@dataclass
class SearchHit:
    chunk: SectionChunk
    score: float


def _embed_query(query: str, store: KnowledgeStore) -> np.ndarray:
    embedder = build_embedder()
    if isinstance(embedder, TfidfEmbedder):
        texts = [f"{c.title}\n{c.section_title}\n{c.text}" for c in store.chunks]
        embedder.fit(texts)
    return embedder.embed_query(query)


def _keyword_score(query: str, chunk: SectionChunk) -> float:
    terms = content_terms(query)
    if not terms:
        return 0.0
    blob = f"{chunk.title} {chunk.section_title} {chunk.text}"
    return sum(1 for term in terms if term_in(term, blob)) / len(terms)


RERANK_POOL = 20


def _heading_overlap(query: str, chunk: SectionChunk) -> float:
    terms = content_terms(query)
    if not terms:
        return 0.0
    # Section headings only: a document title is shared by all its sections, so matching it
    # would boost every section equally and not help choose between them.
    return coverage(query, chunk.heading_path)


def rerank(query: str, hits: list[SearchHit], top_k: int) -> list[SearchHit]:
    """Second-stage rerank: boost hits whose heading matches the query terms.

    Lexical on purpose, so no extra model dependency is needed. A broad FAQ
    heading with no query terms is nudged down so a specific section can win a tie.
    """
    rescored: list[SearchHit] = []
    for hit in hits:
        overlap = _heading_overlap(query, hit.chunk)
        score = hit.score + 0.2 * overlap
        heading = hit.chunk.heading_path.lower()
        if "frequently asked" in heading and overlap == 0:
            score -= 0.08
        rescored.append(SearchHit(hit.chunk, score))
    rescored.sort(key=lambda h: h.score, reverse=True)
    return rescored[:top_k]


def search_knowledge_impl(
    team: str,
    query: str,
    *,
    top_k: int = 5,
    store: KnowledgeStore | None = None,
) -> list[SearchHit]:
    store = store or get_store()
    visible = allowed_teams(team)
    candidates = [c for c in store.chunks if c.team in visible]
    if not candidates:
        return []
    idx_map = [store.chunks.index(c) for c in candidates]
    try:
        qvec = _embed_query(query, store)
        scores = []
        for c, gi in zip(candidates, idx_map):
            vec = store.vectors[gi]
            sim = float(np.dot(qvec, vec) / (np.linalg.norm(qvec) * np.linalg.norm(vec) + 1e-9))
            sim += 0.1 * _keyword_score(query, c)
            scores.append(SearchHit(c, sim))
        scores.sort(key=lambda h: h.score, reverse=True)
        return rerank(query, scores[:RERANK_POOL], top_k)
    except Exception:
        scored = [SearchHit(c, _keyword_score(query, c)) for c in candidates]
        scored.sort(key=lambda h: h.score, reverse=True)
        scored.sort(key=lambda h: h.score, reverse=True)
        return scored[:top_k]


def get_document_section_impl(
    team: str,
    doc_id: str,
    section_id: str,
    *,
    store: KnowledgeStore | None = None,
) -> tuple[bool, str | None, SectionChunk | None]:
    """Returns (found, message, chunk). Generic NOT_FOUND when missing or restricted."""
    store = store or get_store()
    visible = allowed_teams(team)
    matches = [
        c
        for c in store.chunks
        if c.doc_id == doc_id and c.section_id == section_id and c.team in visible
    ]
    if not matches:
        return False, NOT_FOUND_MESSAGE, None
    matches.sort(key=lambda c: c.version, reverse=True)
    return True, None, matches[0]


def list_sources_impl(team: str, *, store: KnowledgeStore | None = None) -> list[dict]:
    store = store or get_store()
    visible = allowed_teams(team)
    by_doc: dict[str, SectionChunk] = {}
    for c in store.chunks:
        if c.team not in visible:
            continue
        prev = by_doc.get(c.doc_id)
        if prev is None or c.version > prev.version:
            by_doc[c.doc_id] = c
    out = [
        {
            "doc_id": c.doc_id,
            "title": c.title,
            "team": c.team,
            "version": c.version,
            "date": c.date,
        }
        for c in sorted(by_doc.values(), key=lambda x: (x.team, x.title))
    ]
    return out