from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ska.agent import ask
from ska.audit import audit_log
from ska.auth import AuthError, lookup_team
from ska.constants import API_KEY_HEADER
from ska.tools import get_document_section, list_sources, search_knowledge

app = FastAPI(title="Secure Knowledge Assistant", version="0.1.0")


class AskBody(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class ToolSearchBody(BaseModel):
    query: str
    top_k: int = 5


class ToolSectionBody(BaseModel):
    doc_id: str
    section_id: str


def _authorize(api_key: str | None, tool: str, query: str = "") -> str:
    """Resolve the team from the API key; audit and reject unauthenticated calls."""
    try:
        return lookup_team(api_key)
    except AuthError as e:
        audit_log(team="unknown", tool=tool, query=query, outcome="denied", api_key=api_key)
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask")
def post_ask(
    body: AskBody,
    api_key: str | None = Header(default=None, alias=API_KEY_HEADER),
):
    team = _authorize(api_key, "ask", body.question)
    result = ask(body.question, team)
    audit_log(
        team=team,
        tool="ask",
        query=body.question,
        outcome="refused" if result["refused"] else "answered",
        api_key=api_key,
    )
    return result


@app.post("/mcp/search_knowledge")
def mcp_search(
    body: ToolSearchBody,
    api_key: str | None = Header(default=None, alias=API_KEY_HEADER),
):
    _authorize(api_key, "search_knowledge", body.query)
    return search_knowledge(api_key, body.query, top_k=body.top_k)


@app.post("/mcp/get_document_section")
def mcp_section(
    body: ToolSectionBody,
    api_key: str | None = Header(default=None, alias=API_KEY_HEADER),
):
    _authorize(api_key, "get_document_section", f"{body.doc_id}/{body.section_id}")
    return get_document_section(api_key, body.doc_id, body.section_id)


@app.get("/mcp/list_sources")
def mcp_list(api_key: str | None = Header(default=None, alias=API_KEY_HEADER)):
    _authorize(api_key, "list_sources")
    return list_sources(api_key)


_FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
if _FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIR), html=True), name="frontend")
