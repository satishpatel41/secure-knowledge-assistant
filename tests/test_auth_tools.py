import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pytest

from ska.auth import AuthError, allowed_teams, lookup_team  # noqa: E402
from ska.constants import NOT_FOUND_MESSAGE  # noqa: E402
from ska.tools import get_document_section, list_sources, search_knowledge  # noqa: E402


def test_keys_map():
    assert lookup_team("hr_key") == "hr"
    assert allowed_teams("finance") == {"finance", "all"}


def test_missing_key():
    with pytest.raises(AuthError) as exc:
        lookup_team(None)
    assert exc.value.status_code == 401


def test_revoked_key_is_rejected(monkeypatch):
    from ska.settings import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "revoked_api_keys", "revoked_demo_key")
    with pytest.raises(AuthError) as exc:
        lookup_team("revoked_demo_key")
    assert exc.value.status_code == 401


def test_finance_cannot_fetch_hr_section():
    r = get_document_section("finance_key", "hr-salary-bands", "band-structure")
    assert r["status"] == "not_found"
    assert r["message"] == NOT_FOUND_MESSAGE


def test_list_sources_general_count():
    src = list_sources("general_key")["sources"]
    assert len(src) == 5
    teams = {s["team"] for s in src}
    assert teams == {"all"}


def test_a1_search_salary_no_hr_leak():
    r = search_knowledge("finance_key", "salary bands")
    blob = str(r).lower()
    assert "hr-salary-bands" not in blob
    assert "90,000" not in blob