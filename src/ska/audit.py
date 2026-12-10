from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from ska.auth import key_fingerprint
from ska.settings import get_settings


def audit_log(
    *,
    team: str,
    tool: str,
    query: str,
    outcome: str,
    api_key: str | None = None,
    extra: dict[str, Any] | None = None,
) -> None:
    settings = get_settings()
    settings.audit_log.parent.mkdir(parents=True, exist_ok=True)
    entry: dict[str, Any] = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "team": team,
        "tool": tool,
        "query": query[:500],
        "outcome": outcome,
        "key_id": key_fingerprint(api_key) if api_key else "none",
    }
    if extra:
        entry["meta"] = {k: v for k, v in extra.items() if "restricted" not in str(k).lower()}
    with settings.audit_log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")