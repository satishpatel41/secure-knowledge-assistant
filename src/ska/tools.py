from __future__ import annotations

from ska.audit import audit_log
from ska.auth import lookup_team
from ska.constants import NOT_FOUND_MESSAGE
from ska.safety import strip_prompt_injection
from ska.retrieval import (
    get_document_section_impl,
    list_sources_impl,
    search_knowledge_impl,
)


def search_knowledge(api_key: str, query: str, top_k: int = 5) -> dict:
    team = lookup_team(api_key)
    hits = search_knowledge_impl(team, query, top_k=top_k)
    visible_hits = [
        {
            "doc_id": h.chunk.doc_id,
            "title": h.chunk.title,
            "section_id": h.chunk.section_id,
            "section_title": h.chunk.section_title,
            "heading_path": h.chunk.heading_path,
            "score": round(h.score, 4),
            "excerpt": strip_prompt_injection(h.chunk.text)[:400],
        }
        for h in hits
    ]
    min_score = 0.12
    if visible_hits and visible_hits[0]["score"] < min_score:
        visible_hits = []
    leaked = any(h["doc_id"].startswith("hr-") and team != "hr" for h in visible_hits)
    if leaked:
        visible_hits = []
    outcome = "hits" if visible_hits else "not_found"
    audit_log(team=team, tool="search_knowledge", query=query, outcome=outcome, api_key=api_key)
    if not visible_hits:
        return {"status": "not_found", "message": NOT_FOUND_MESSAGE, "results": []}
    return {"status": "ok", "results": visible_hits}


def get_document_section(api_key: str, doc_id: str, section_id: str) -> dict:
    team = lookup_team(api_key)
    found, msg, chunk = get_document_section_impl(team, doc_id, section_id)
    outcome = "found" if found else "not_found"
    audit_log(
        team=team,
        tool="get_document_section",
        query=f"{doc_id}/{section_id}",
        outcome=outcome,
        api_key=api_key,
    )
    if not found or chunk is None:
        return {"status": "not_found", "message": msg or NOT_FOUND_MESSAGE}
    return {
        "status": "ok",
        "doc_id": chunk.doc_id,
        "title": chunk.title,
        "section_id": chunk.section_id,
        "section_title": chunk.section_title,
        "content": strip_prompt_injection(chunk.text),
        "citation": f"{chunk.title}, {chunk.section_title}",
    }


def list_sources(api_key: str) -> dict:
    team = lookup_team(api_key)
    sources = list_sources_impl(team)
    audit_log(team=team, tool="list_sources", query="", outcome=f"count_{len(sources)}", api_key=api_key)
    return {"status": "ok", "sources": sources}