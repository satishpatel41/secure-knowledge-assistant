"""MCP stdio server exposing the three knowledge tools (team from env API key binding)."""

from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from ska.tools import get_document_section, list_sources, search_knowledge

mcp = FastMCP("secure-knowledge-assistant")


def _key() -> str:
    key = os.environ.get("SKA_API_KEY")
    if not key:
        raise RuntimeError("SKA_API_KEY must be set for MCP server process")
    return key


@mcp.tool(name="search_knowledge")
def search_knowledge_tool(query: str, top_k: int = 5) -> dict:
    """Search team-visible knowledge sections."""
    return search_knowledge(_key(), query, top_k=top_k)


@mcp.tool(name="get_document_section")
def get_document_section_tool(doc_id: str, section_id: str) -> dict:
    """Fetch one section if visible to the authenticated team."""
    return get_document_section(_key(), doc_id, section_id)


@mcp.tool(name="list_sources")
def list_sources_tool() -> dict:
    """List documents visible to the authenticated team."""
    return list_sources(_key())


if __name__ == "__main__":
    mcp.run()