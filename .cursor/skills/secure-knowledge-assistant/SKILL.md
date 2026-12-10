---
name: secure-knowledge-assistant
description: >-
  Run, change, and evaluate the Secure Knowledge Assistant (team-aware RAG,
  MCP tools, LangGraph, FastAPI POST /ask). Use when ingesting sample docs,
  changing retrieval or access control, running pytest or scripts/evaluate.py,
  adding MCP tools, or preparing a commit of this repository.
---

# Secure Knowledge Assistant

## Runtime

Use Python 3.12. Create `.venv` with that interpreter, then call `./.venv/bin/python` so a shell `python` alias cannot select the system interpreter.

```bash
export PYTHONPATH=src
./.venv/bin/python scripts/ingest.py
./.venv/bin/python -m uvicorn ska.api:app --host 127.0.0.1 --port 8000
```

`OPENAI_API_KEY` in `.env` selects embeddings and chat. `SKIP_OPENAI_CHECK=true` is the TF-IDF smoke path and is not submission-grade. `mcp` stays pinned to `>=1.0.0,<2.0.0`.

## Change rules

- Team comes from the API key only. Restricted and missing sections both return `NOT_FOUND_MESSAGE`.
- MCP tool names: `search_knowledge`, `get_document_section`, `list_sources`.
- Do not index or commit `data/eval/test_questions_all.md` or `data/eval/eval_fixtures.py`.
- Do not commit `.env`, `data/index/`, or `data/logs/`.
- Demo keys `hr_key`, `finance_key`, and `general_key` are the only keys that belong in source.

## Verify

```bash
export PYTHONPATH=src
./.venv/bin/python -m pytest
SKIP_OPENAI_CHECK=true ./.venv/bin/python scripts/evaluate.py --report docs/evaluation-report.md
```

Full grading needs a real `OPENAI_API_KEY` and `python scripts/evaluate.py --use-llm --report docs/evaluation-report.md` after a fresh ingest. Do not print the key.

## Further detail

See [reference.md](reference.md).
