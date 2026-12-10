#!/usr/bin/env python3
"""Write sample markdown files from Drive export payloads (run once)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sample_docs"
EVAL = ROOT / "data" / "eval"
PAYLOAD = ROOT / "scripts" / "drive_payloads.json"


def main() -> None:
    if not PAYLOAD.exists():
        print(f"Missing {PAYLOAD}", file=sys.stderr)
        sys.exit(1)
    data = json.loads(PAYLOAD.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    EVAL.mkdir(parents=True, exist_ok=True)
    for name, content in data["sample_docs"].items():
        if name == "test_questions_all.md":
            continue
        (OUT / name).write_text(content)
        print("wrote", name)
    if "answer_key" in data:
        (EVAL / "test_questions_all.md").write_text(data["answer_key"])
        print("wrote eval answer key (not indexed)")


if __name__ == "__main__":
    main()