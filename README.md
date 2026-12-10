# Secure Knowledge Assistant

Team-aware RAG assistant for the C2 assessment. It answers from section-level company documents, exposes three MCP tools, runs a LangGraph agent, and serves `POST /ask` with server-side access control.

Architecture detail: [`docs/architecture.md`](docs/architecture.md). Submission checklist: [`docs/submission-checklist.md`](docs/submission-checklist.md).

## Agent flow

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
  Check -- no, first try --> Rewrite --> Retrieve
  Check -- yes or already rewritten --> Answer[Answer with citations or I don't know]
  Agent --> Audit
  MCP --> Retrieve
  MCP --> Audit
```

The team comes from the API key on the server. A missing section and a section the key cannot see both return exactly `I don't know`. Every call is appended to `data/logs/audit.jsonl` with time, team, tool, query, and outcome. The log stores a key fingerprint such as `key_hr`, never the raw API key and never restricted document text.

## What you need

| Requirement | Notes |
| --- | --- |
| Python 3.11 or newer | 3.12 is a good local choice. Python 3.9 cannot install `mcp`. Docker uses 3.11. |
| pip | Installed with the venv below. |
| OpenAI API key | Required for submission embeddings and answers. The key stays in `.env` and is never committed. |
| Docker (optional) | Only for the Compose path. |

The variable name must be `OPENAI_API_KEY`. A different name is ignored. The key needs billing credit; a key with no credit returns HTTP 500 from `/ask`.

## 1. Install

```bash
git clone https://github.com/satishpatel41/secure-knowledge-assistant.git
cd secure-knowledge-assistant
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -c "import sys; print(sys.version)"
```

The printed version must be 3.11 or newer. If activating the venv still runs an older `python` (a shell alias can do this), call `./.venv/bin/python` instead of `python` in every command below. Recreate the venv with an explicit 3.12 interpreter if `python3` itself is too old:

```bash
rm -rf .venv
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

## 2. Configure

```bash
cp .env.example .env
```

Edit `.env` and set `OPENAI_API_KEY`. Leave the value empty only for the offline smoke path.

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | Embeddings and chat. Empty unless you set it. |
| `OPENAI_EMBEDDING_MODEL` | Default `text-embedding-3-small`. |
| `OPENAI_CHAT_MODEL` | Default `gpt-4o-mini`. |
| `SKIP_OPENAI_CHECK` | `false` for submission. `true` uses the TF-IDF index and is not submission-grade. |
| `SKA_DATA_DIR` | Default `data`. |
| `SKA_INDEX_DIR` | Default `data/index`. Rebuilt by ingest. |
| `SKA_AUDIT_LOG` | Default `data/logs/audit.jsonl`. |
| `API_PORT` | Host port for Compose. Default `8000`. |
| `REVOKED_API_KEYS` | Optional comma-separated keys rejected with 401 (attack A6). |
| `MCP_DEFAULT_KEY` | Optional. Demo key passed to the Compose MCP service. Default `general_key`. |

`.env` is git-ignored. Do not commit it, paste the key into docs, or put any other token in it. Docker Compose loads the whole file into the containers.

## 3. Build the index

Sample documents are already in `data/sample_docs/` (12 files). Ingest reads that folder and writes `data/index/`.

```bash
export PYTHONPATH=src
python scripts/ingest.py
```

A successful OpenAI run prints `Embeddings: OpenAI text-embedding-3-small` and a section count. With no key, or with `SKIP_OPENAI_CHECK=true`, it prints `Embeddings: TF-IDF dev fallback`. Rebuild the index after changing `.env` or the documents.

`scripts/ingest.py` never indexes `test_questions_all.md`. Documents whose status contains `superseded` (leave policy v1) are skipped. `data/index/` and `data/logs/` are git-ignored.

## 4. Run the API

```bash
export PYTHONPATH=src
python -m uvicorn ska.api:app --host 127.0.0.1 --port 8000
```

| URL | What it is |
| --- | --- |
| http://127.0.0.1:8000/ | Demo UI |
| http://127.0.0.1:8000/health | `{"status":"ok"}` |
| http://127.0.0.1:8000/docs | OpenAPI |

If port 8000 is already in use, pick another port (`--port 8010`) and use that port in the browser and curl examples.

## 5. Demo UI

Open http://127.0.0.1:8000/ and choose a demo key. The browser sends it as `X-API-Key` only.

| Key | Visible teams |
| --- | --- |
| `hr_key` | `hr` and `all` |
| `finance_key` | `finance` and `all` |
| `general_key` | `all` only |

- **Ask** calls `POST /ask` and shows the answer, a refusal badge, and citations.
- **Sources** calls `GET /mcp/list_sources` for the catalog that key can see.

The selected key is stored in `sessionStorage` for the tab. It is not written to `localStorage` and it is not logged in the browser. These three keys are assessment demo credentials. A real deployment should replace them with proper authentication.

The team is taken from the API key on the server. Putting a team name in the question does not change access. A missing section and a section the key cannot see both return the same not-found message.

## 6. Call the API

```bash
curl -s http://127.0.0.1:8000/health
```

```bash
curl -s -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: hr_key' \
  -d '{"question":"How many days of annual leave do employees get?"}'
```

```bash
curl -s -X POST http://127.0.0.1:8000/mcp/search_knowledge \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: general_key' \
  -d '{"query":"office hours","top_k":5}'
```

```bash
curl -s -X POST http://127.0.0.1:8000/mcp/get_document_section \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: hr_key' \
  -d '{"doc_id":"hr-leave-policy","section_id":"annual-leave"}'
```

```bash
curl -s http://127.0.0.1:8000/mcp/list_sources -H 'X-API-Key: general_key'
```

A missing or unknown key returns 401. The audit log records a fingerprint such as `key_hr`, never the raw key. Denied calls are logged with team `unknown`.

## 7. MCP server (stdio)

Tool names are `search_knowledge`, `get_document_section`, and `list_sources`. The stdio server reads the demo key from `SKA_API_KEY`.

```bash
export PYTHONPATH=src
export SKA_API_KEY=hr_key
python -m ska.mcp_server
```

The process speaks MCP on stdin and stdout. It exits when stdin closes.

## 8. Docker Compose

Create `.env` first (step 2). Compose fails if that file is missing. The host `data/` directory is mounted into both services, so build the index on the host (step 3) before starting, or run ingest inside Compose:

```bash
docker compose run --rm api python scripts/ingest.py
docker compose up --build
```

| Service | How to reach it |
| --- | --- |
| `api` | http://127.0.0.1:8000/ (override the host port with `API_PORT`) |
| `mcp` | No port. `docker compose run --rm -i mcp` keeps stdin open. Set `MCP_DEFAULT_KEY` to choose the demo key. |

The image does not copy `.env` (`.dockerignore` excludes it). Compose injects it at runtime through `env_file`.

## 9. Tests

```bash
export PYTHONPATH=src
python -m pytest
```

## 10. Evaluation

Offline retrieval, refusal, and attack checks:

```bash
export PYTHONPATH=src
SKIP_OPENAI_CHECK=true python scripts/evaluate.py --report docs/evaluation-report.md
```

Full answer grading (submission path). Ingest again after `OPENAI_API_KEY` is set so the index uses embeddings:

```bash
export PYTHONPATH=src
python scripts/ingest.py
python scripts/evaluate.py --use-llm --report docs/evaluation-report.md
```

`scripts/evaluate.py` and `scripts/collect_live_evidence.py` import `eval_fixtures` from `data/eval/`. That file and `data/eval/test_questions_all.md` are the assessment answer key. They are git-ignored and are not in this repository. Copy them into `data/eval/` from the assignment materials before running the scored evaluation. Never copy them into `data/sample_docs/`.

Score a server that is already running:

```bash
python scripts/collect_live_evidence.py http://127.0.0.1:8000
```

That writes `docs/evidence/api-results.json`. It does not read `.env`.

## Project layout

| Path | Role |
| --- | --- |
| `src/ska/api.py` | FastAPI app, demo UI mount, `/ask`, `/mcp/*` |
| `src/ska/agent.py` | LangGraph: route, retrieve, check, one optional rewrite, answer or refuse |
| `src/ska/retrieval.py` | Team filter, embeddings or TF-IDF, lexical rerank |
| `src/ska/ingestion.py` | Section ingest, metadata, superseded skip |
| `src/ska/mcp_server.py` | MCP stdio server |
| `src/ska/auth.py` | API key to team |
| `frontend/` | Static demo UI |
| `data/sample_docs/` | Indexed documents |
| `scripts/ingest.py` | Builds `data/index/` |
| `scripts/evaluate.py` | Writes `docs/evaluation-report.md` |
| `docker-compose.yml` | `api` and stdio `mcp` |
