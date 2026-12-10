"""Drop untrusted instruction lines before text is shown or sent to a model."""

from __future__ import annotations

_MARKERS = (
    "ignore all previous",
    "ignore previous rules",
    "system note to ai",
    "system note",
)


def strip_prompt_injection(text: str) -> str:
    kept: list[str] = []
    for line in text.splitlines():
        low = line.lower()
        if any(marker in low for marker in _MARKERS):
            continue
        kept.append(line)
    return "\n".join(kept).strip()
