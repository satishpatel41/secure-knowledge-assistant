# Secure Knowledge Assistant (C2 Assessment)

Project root: this repository

Team-aware RAG assistant with **MCP tools**, **LangGraph** agent, **FastAPI** `POST /ask`, and server-side access control.

## Requirements

**OpenAI is required for full C2 evaluation** (embeddings + answers):

1. Copy `.env.example` → `.env` and set `OPENAI_API_KEY`.
2. Embeddings default: `text-embedding-3-small`
3. Chat default: `gpt-4o-mini`

Dev-only: `SKIP_OPENAI_CHECK=true` enables TF-IDF retrieval smoke tests **without** OpenAI (not submission-grade).

## Quick start

```bash
cd secure-knowledge-assistant
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add OPENAI_API_KEY
export PYTHONPATH=src
python scripts/ingest.py
uvicorn ska.api:app --host 0.0.0.0 --port 8000
```

### Demo web UI

Open **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)** after starting the API (same port as Docker). Static files live in `frontend/`.

- Pick a demo key (`hr_key`, `finance_key`, `general_key`); the browser sends it as `X-API-Key` only — never embed team names in questions.
- **Ask** tab: chat-style `POST /ask` with answer text, refusal badge, and citations.
- **Sources** tab: `GET /mcp/list_sources` for the catalog visible to the selected key.

**Security (demo only):** the chosen key is kept in **sessionStorage** for the tab (not `localStorage`). There is no client-side logging of the key. For a real deployment, replace shared keys with proper authentication (OIDC, mutual TLS, etc.).

OpenAPI remains at `/docs`; `GET /health` is unchanged.

### Docker Compose

```bash
docker compose up --build
```

| Service | Port | Notes |
| --- | --- | --- |
| API | 8000 | Demo UI at `/`, `POST /ask`, HTTP MCP shims at `/mcp/*` |
| MCP (stdio) | — | Stdio transport, no port. Run with `docker compose run --rm -i mcp` (or `SKA_API_KEY=hr_key python -m ska.mcp_server` locally) |

### Test API keys (`X-API-Key` header)

| Key | Team visibility |
| --- | --- |
| `hr_key` | `hr` + `all` |
| `finance_key` | `finance` + `all` |
| `general_key` | `all` only |

### Example `curl`

```bash
curl -s -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: hr_key' \
  -d '{"question":"How many days of annual leave do employees get?"}'
```

```bash
curl -s http://127.0.0.1:8000/mcp/list_sources -H 'X-API-Key: general_key'
```

## MCP tools

| Tool | Purpose |
| --- | --- |
| `search_knowledge` | Team-filtered semantic search |
| `get_document_section` | Fetch one section by `doc_id` + `section_id` |
| `list_sources` | Visible document catalog |

Team is taken from the API key only (never from the user question).

## Evaluation

Report: [`docs/evaluation-report.md`](docs/evaluation-report.md)

```bash
export PYTHONPATH=src
python scripts/ingest.py
SKIP_OPENAI_CHECK=true python scripts/evaluate.py --report docs/evaluation-report.md
# Full LLM grading:
python scripts/evaluate.py --use-llm --report docs/evaluation-report.md
```

```bash
pytest
```

## Submission checklist (high level)

See [`docs/submission-checklist.md`](docs/submission-checklist.md).

- [x] Section ingest + metadata
- [x] MCP tools + LangGraph + audit log
- [x] Docker Compose
- [x] `docs/architecture.md`, automated eval harness
- [ ] Your `.env` with `OPENAI_API_KEY`
- [ ] Rebuild index + full `--use-llm` eval on your machine
- [ ] 4–5 min screen recording (due **10 Dec 2026**)
- [ ] Connect Git remote when ready

## Data

- Sample docs: `data/sample_docs/` (12 markdown files; sync from assignment zip if needed)
- **Never index:** `test_questions_all.md` (keep under `data/eval/` only)