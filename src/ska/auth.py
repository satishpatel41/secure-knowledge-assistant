from __future__ import annotations

from fastapi import Header, HTTPException

from ska.constants import API_KEY_HEADER, VALID_API_KEYS
from ska.settings import get_settings


class AuthError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def lookup_team(api_key: str | None) -> str:
    if not api_key:
        raise AuthError(401, "Missing API key")
    if api_key in get_settings().revoked_keys_set():
        raise AuthError(401, "Invalid API key")
    team = VALID_API_KEYS.get(api_key)
    if not team:
        raise AuthError(401, "Invalid API key")
    return team


def team_for_key(api_key: str | None) -> str:
    try:
        return lookup_team(api_key)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e


def allowed_teams(team: str) -> set[str]:
    if team == "hr":
        return {"hr", "all"}
    if team == "finance":
        return {"finance", "all"}
    return {"all"}


def resolve_team(api_key: str | None = Header(default=None, alias=API_KEY_HEADER)) -> str:
    return team_for_key(api_key)


def key_fingerprint(api_key: str) -> str:
    return f"key_{VALID_API_KEYS.get(api_key, 'unknown')}"