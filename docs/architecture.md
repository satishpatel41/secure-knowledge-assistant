# Architecture

```mermaid
flowchart LR
  Client[API client / MCP host]
  UI[Static SPA frontend/]
  API[FastAPI POST /ask]
  MCP[MCP tools]
  Auth[API key to team]
  Agent[LangGraph agent]
  Rewrite[Optional query rewrite x1]
  Retrieve[Team-filtered retrieval]
  Index[(Section index + OpenAI embeddings)]
  Audit[(audit.jsonl)]

  Client --> API
  Client --> MCP
  UI --> API
  UI --> MCP
  API --> Auth
  MCP --> Auth
  API --> Agent
  Agent --> Retrieve --> Index
  Retrieve --> Check{Relevant?}
  Check -- no, first try --> Rewrite[Query rewrite x1] --> Retrieve
  Check -- yes or already rewritten --> Answer[Answer with citations or refuse]
  Agent --> Audit
  MCP --> Retrieve
  Retrieve --> Index
  MCP --> Audit
```

## Components

| Piece | Location |
| --- | --- |
| Submission demo UI (static HTML/CSS/JS) | `frontend/` mounted at `/` in `src/ska/api.py` |
| Ingestion (`##` docs, handbook `###` default) | `src/ska/ingestion.py` |
| OpenAI embeddings (`text-embedding-3-small`) | `src/ska/embeddings.py` |
| Team filter (server-side only) | `src/ska/auth.py`, `src/ska/retrieval.py` |
| MCP tools | `src/ska/tools.py`, `src/ska/mcp_server.py` |
| LangGraph (route → retrieve → check → optional rewrite once → answer) | `src/ska/agent.py` |
| Second-stage lexical rerank (no extra model) | `src/ska/retrieval.py` (`rerank`) |
| Audit log (no raw keys / restricted bodies) | `src/ska/audit.py` |

## Security

- Team is derived from `X-API-Key` only (`hr_key`, `finance_key`, `general_key`). The demo UI stores the selected key in browser **sessionStorage** only; production should use proper auth.
- Restricted and missing sections return the same reply: `I don't know`.
- Superseded `hr_leave_policy_v1.md` is excluded at ingest (`status: superseded`).
- `test_questions_all.md` is never indexed.