"""Shared helpers for the research-note tests."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "notes"
REFERENCES = ROOT / "references.md"
DATA = ROOT / "data"
FIGURES = ROOT / "figures"


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        return {}, text
    parts = text.split("---", 2)
    raw, body = parts[1], parts[2]
    meta: dict = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            meta[key.strip()] = [v.strip() for v in value[1:-1].split(",") if v.strip()]
        else:
            meta[key.strip()] = value.strip('"').strip("'")
    return meta, body


def note_files() -> list[Path]:
    return sorted(NOTES.glob("*.md"))


def alpha_words(text: str) -> int:
    return len(re.findall(r"[A-Za-z][A-Za-z'’\-]*", text))


def cited_refs(text: str) -> list[str]:
    return sorted(set(re.findall(r"\[(R\d+)\]", text)), key=lambda s: int(s[1:]))
