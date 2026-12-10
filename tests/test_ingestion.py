import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ska.ingestion import load_sample_docs  # noqa: E402
from ska.settings import get_settings  # noqa: E402


def test_twelve_docs_indexable_chunks():
    docs = get_settings().resolved_sample_docs()
    chunks = load_sample_docs(docs)
    assert len(list(docs.glob("*.md"))) == 12
    doc_ids = {c.doc_id for c in chunks}
    assert "hr-leave-policy" in doc_ids
    assert all("20 days" not in c.text or c.version != "1.0" for c in chunks if c.doc_id == "hr-leave-policy")


def test_test_questions_not_in_sample_docs():
    docs = get_settings().resolved_sample_docs()
    assert not (docs / "test_questions_all.md").exists()