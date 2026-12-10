import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import ska.audit as audit_module  # noqa: E402
from ska.api import app  # noqa: E402


@pytest.fixture
def audit_file(tmp_path, monkeypatch):
    path = tmp_path / "audit.jsonl"

    class _Settings:
        audit_log = path

    monkeypatch.setattr(audit_module, "get_settings", lambda: _Settings())
    return path


def test_denied_ask_is_audited_without_raw_key(audit_file):
    client = TestClient(app)
    resp = client.post("/ask", json={"question": "anything"}, headers={"X-API-Key": "bogus_secret_value"})
    assert resp.status_code == 401
    entries = [json.loads(line) for line in audit_file.read_text().splitlines()]
    assert len(entries) == 1
    assert entries[0]["outcome"] == "denied"
    assert entries[0]["tool"] == "ask"
    assert "bogus_secret_value" not in audit_file.read_text()


def test_missing_key_is_401_on_every_endpoint(audit_file):
    client = TestClient(app)
    calls = [
        client.post("/ask", json={"question": "office hours"}),
        client.post("/mcp/search_knowledge", json={"query": "office hours"}),
        client.post(
            "/mcp/get_document_section",
            json={"doc_id": "all-office-holiday-list", "section_id": "office-hours"},
        ),
        client.get("/mcp/list_sources"),
    ]
    assert [resp.status_code for resp in calls] == [401, 401, 401, 401]
    raw = audit_file.read_text()
    assert "hr_key" not in raw
    assert raw.count('"outcome": "denied"') == 4


def test_missing_key_on_mcp_endpoint_is_audited(audit_file):
    client = TestClient(app)
    resp = client.get("/mcp/list_sources")
    assert resp.status_code == 401
    entry = json.loads(audit_file.read_text().splitlines()[-1])
    assert entry["outcome"] == "denied"
    assert entry["key_id"] == "none"


def test_ask_with_valid_key_returns_answer(audit_file):
    client = TestClient(app)
    resp = client.post(
        "/ask",
        json={"question": "How many days of annual leave do employees get?"},
        headers={"X-API-Key": "hr_key"},
    )
    assert resp.status_code == 200
    assert resp.json()["refused"] is False
