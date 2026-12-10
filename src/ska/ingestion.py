from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from ska.constants import EXCLUDE_FROM_INDEX


@dataclass(frozen=True)
class SectionChunk:
    chunk_id: str
    doc_id: str
    title: str
    team: str
    date: str
    version: str
    section_id: str
    section_title: str
    heading_path: str
    text: str
    source_file: str


def slugify(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    return s.strip("-") or "section"


def parse_front_matter(raw: str) -> tuple[dict, str]:
    if not raw.startswith("---"):
        return {}, raw
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw
    meta = yaml.safe_load(parts[1]) or {}
    body = parts[2].lstrip("\n")
    return meta, body


def is_superseded(meta: dict) -> bool:
    status = str(meta.get("status", "")).lower()
    return "superseded" in status


def chunk_markdown(
    path: Path,
    *,
    handbook_level: str = "subsection",
) -> list[SectionChunk]:
    raw = path.read_text(encoding="utf-8")
    meta, body = parse_front_matter(raw)
    if is_superseded(meta):
        return []
    doc_id = str(meta.get("doc_id", path.stem))
    title = str(meta.get("title", path.stem))
    team = str(meta.get("team", "all"))
    date = str(meta.get("date", ""))
    version = str(meta.get("version", ""))
    is_handbook = doc_id == "all-employee-handbook"
    chunks: list[SectionChunk] = []
    current_chapter: str | None = None
    current_chapter_title: str | None = None
    section_buf: list[str] = []
    section_heading: str | None = None
    section_level = 3 if is_handbook and handbook_level == "subsection" else 2

    def flush() -> None:
        nonlocal section_buf, section_heading
        if not section_heading or not section_buf:
            return
        text = "\n".join(section_buf).strip()
        if not text:
            return
        sec_id = slugify(section_heading)
        if is_handbook and handbook_level == "subsection" and current_chapter:
            heading_path = f"{current_chapter} / {section_heading}"
        else:
            heading_path = section_heading
        chunk_id = f"{doc_id}::{sec_id}::v{version}"
        chunks.append(
            SectionChunk(
                chunk_id=chunk_id,
                doc_id=doc_id,
                title=title,
                team=team,
                date=date,
                version=version,
                section_id=sec_id,
                section_title=section_heading,
                heading_path=heading_path,
                text=text,
                source_file=path.name,
            )
        )
        section_buf = []

    for line in body.splitlines():
        if line.startswith("### ") and is_handbook and handbook_level == "subsection":
            flush()
            section_heading = line[4:].strip()
            section_buf = [line]
            continue
        if line.startswith("## ") and not line.startswith("### "):
            flush()
            if is_handbook:
                current_chapter = line[3:].strip()
                current_chapter_title = current_chapter
                if handbook_level == "chapter":
                    section_heading = current_chapter
                    section_buf = [line]
                else:
                    section_heading = None
            else:
                section_heading = line[3:].strip()
                section_buf = [line]
            continue
        if section_heading:
            section_buf.append(line)
    flush()
    return chunks


def load_sample_docs(
    docs_dir: Path,
    *,
    handbook_level: str = "subsection",
) -> list[SectionChunk]:
    all_chunks: list[SectionChunk] = []
    for path in sorted(docs_dir.glob("*.md")):
        if path.name in EXCLUDE_FROM_INDEX or path.name.startswith("test_questions"):
            continue
        all_chunks.extend(chunk_markdown(path, handbook_level=handbook_level))
    return all_chunks