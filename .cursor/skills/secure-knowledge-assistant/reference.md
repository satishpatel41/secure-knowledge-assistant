# Layout

| Piece | Path |
| --- | --- |
| API and demo UI mount | `src/ska/api.py`, `frontend/` |
| API key to team | `src/ska/auth.py`, `src/ska/constants.py` |
| Ingest and superseded skip | `src/ska/ingestion.py` |
| Retrieval and rerank | `src/ska/retrieval.py` |
| LangGraph agent | `src/ska/agent.py` |
| MCP stdio server | `src/ska/mcp_server.py` |
| Audit | `src/ska/audit.py` |
| Eval harness | `scripts/evaluate.py` (fixtures loaded from `data/eval/`) |
| Architecture | `docs/architecture.md` |

Agent graph: route → retrieve → relevance check → optional single rewrite → answer or refuse.

Docker: `docker compose up --build` serves the API on port 8000. The MCP service is stdio (`docker compose run --rm -i mcp`) and needs `SKA_API_KEY`.

Publish branch: `cursor/c2-secure-knowledge-assistant`. Remote: `https://github.com/satishpatel41/secure-knowledge-assistant.git`.
