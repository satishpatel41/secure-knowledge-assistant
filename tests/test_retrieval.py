import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ska.ingestion import SectionChunk  # noqa: E402
from ska.lexical import term_in  # noqa: E402
from ska.retrieval import SearchHit, rerank  # noqa: E402


def _chunk(section_id: str, title: str, heading_path: str) -> SectionChunk:
    return SectionChunk(
        chunk_id=f"doc::{section_id}::v1",
        doc_id="doc",
        title=title,
        team="all",
        date="2026-01-01",
        version="1.0",
        section_id=section_id,
        section_title=heading_path,
        heading_path=heading_path,
        text="body",
        source_file="doc.md",
    )


def test_rerank_boosts_heading_match_over_slightly_higher_vector_score():
    generic = SearchHit(_chunk("misc", "Handbook", "Misc"), 0.50)
    targeted = SearchHit(_chunk("leave", "Leave Policy", "Annual Leave"), 0.45)
    out = rerank("annual leave", [generic, targeted], top_k=2)
    assert out[0].chunk.section_id == "leave"


def test_rerank_does_not_boost_on_shared_document_title():
    same_title_other_section = SearchHit(_chunk("other", "Office Hours and Holiday List", "Holidays"), 0.50)
    matching_section = SearchHit(_chunk("hours", "Office Hours and Holiday List", "Office Hours"), 0.45)
    out = rerank("office hours", [same_title_other_section, matching_section], top_k=2)
    assert out[0].chunk.section_id == "hours"


def test_term_in_matches_word_forms():
    assert term_in("approve", "Purchases need department head approval.")
    assert term_in("laptops", "Laptop refresh is every 36 months.")
    assert term_in("escalate", "It escalates to the engineering manager.")
    assert not term_in("pets", "The office is open from 9:30 to 18:00.")


def test_rerank_respects_top_k():
    hits = [SearchHit(_chunk(f"s{i}", "T", "H"), 0.1 * i) for i in range(5)]
    assert len(rerank("anything", hits, top_k=3)) == 3
