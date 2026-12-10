#!/usr/bin/env python3
"""Build search index from data/sample_docs (never indexes test_questions_all.md)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ska.store import KnowledgeStore, reset_store  # noqa: E402
from ska.settings import get_settings  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--handbook-level",
        choices=("subsection", "chapter"),
        default="subsection",
        help="Handbook chunk granularity (Part G compares both).",
    )
    args = parser.parse_args()
    settings = get_settings()
    settings.handbook_chunk_level = args.handbook_level
    reset_store()
    store = KnowledgeStore.build(handbook_level=args.handbook_level)
    out = settings.resolved_index_dir() / args.handbook_level
    store.save(out)
    print(f"Indexed {len(store.chunks)} sections -> {out}")
    if settings.openai_configured():
        print("Embeddings: OpenAI", settings.openai_embedding_model)
    else:
        print("Embeddings: TF-IDF dev fallback (set OPENAI_API_KEY for C2 eval)")


if __name__ == "__main__":
    main()