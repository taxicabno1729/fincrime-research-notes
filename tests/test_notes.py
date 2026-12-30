"""Research-note structure, frontmatter, length, tone and citation checks."""
import re
from datetime import date

from tests.helpers import alpha_words, cited_refs, note_files, parse_frontmatter

REQUIRED_FRONTMATTER = {"title", "date", "reading_time", "topics", "author", "status", "disclaimer"}

EXPECTED = {
    "01-wash-trading-indicators.md": {
        "words": (1500, 2000),
        "sections": [
            "## Summary",
            "## What this note is — and is not",
            "## The measurement problem",
            "## What I tested",
            "## Results",
            "## Why validation fails",
            "## What would make this evidence stronger",
            "## Reproducibility and references",
        ],
        "refs": {"R1", "R2", "R3", "R12", "R13"},
    },
    "02-stablecoins-sanctions-mica.md": {
        "words": (1000, 1550),
        "sections": [
            "## Summary",
            "## Scope and disclaimer",
            "## Three legal layers (plain-language map)",
            "## What MiCA does and does not do for stablecoins",
            "## What on-chain analytics can evidence",
            "## A claim-by-claim taxonomy",
            "## Where MiCA, AML and sanctions interact",
            "## Limitations and what would change this view",
        ],
        "refs": {"R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11", "R12", "R14"},
    },
}

BANNED_PROMOTIONAL = [
    "revolutionary", "game-changing", "guaranteed", "best-in-class", "world-class",
    "unprecedented", "cutting-edge", "groundbreaking", "10x", "seamless",
]


def _load(name):
    path = next(p for p in note_files() if p.name == name)
    meta, body = parse_frontmatter(path.read_text())
    return meta, body


def test_exactly_two_notes_with_frontmatter():
    names = [p.name for p in note_files()]
    assert names == list(EXPECTED)
    for name in names:
        meta, body = _load(name)
        assert REQUIRED_FRONTMATTER <= set(meta), (name, meta)
        assert isinstance(meta["topics"], list) and len(meta["topics"]) >= 3
        assert re.fullmatch(r"\d+ min", meta["reading_time"]), meta["reading_time"]
        date.fromisoformat(meta["date"])
        assert meta["status"] == "published"
        assert meta["author"].strip()
        assert len(meta["title"]) >= 25
        assert "not legal" in meta["disclaimer"].lower()
        assert "no allegation" in meta["disclaimer"].lower()
        assert body.strip().startswith("## Summary")


def test_word_counts_are_in_scope():
    for name, spec in EXPECTED.items():
        _, body = _load(name)
        n = alpha_words(body)
        lo, hi = spec["words"]
        assert lo <= n <= hi, (name, n, lo, hi)


def test_required_sections_exist():
    for name, spec in EXPECTED.items():
        _, body = _load(name)
        for section in spec["sections"]:
            assert section in body, (name, section)


def test_limitations_and_disclaimer_are_up_front():
    _, b1 = _load("01-wash-trading-indicators.md")
    assert b1.lower().find("limitation") < b1.find("## Results")
    assert "synthetic" in b1[:2500].lower()
    _, b2 = _load("02-stablecoins-sanctions-mica.md")
    assert b2.find("## Scope and disclaimer") < b2.find("## Three legal layers")
    assert "not legal" in b2[:2500].lower() or "not a sanctions list" in b2[:2000].lower()


def test_tone_has_no_promotional_language_or_placeholder():
    for name in EXPECTED:
        _, body = _load(name)
        low = body.lower()
        for word in BANNED_PROMOTIONAL:
            assert word not in low, (name, word)
        for marker in ("[TODO", "TODO:", "TBD", "lorem ipsum", "XXX"):
            assert marker.lower() not in low, (name, marker)


def test_citations_all_exist_and_cover_every_reference():
    refs_text = (note_files()[0].parent.parent / "references.md").read_text()
    defined = set(re.findall(r"\*\*\[(R\d+)\]\*\*", refs_text))
    assert defined == {f"R{i}" for i in range(1, 15)}
    used_all = set()
    for name, spec in EXPECTED.items():
        _, body = _load(name)
        used = set(cited_refs(body))
        assert used == spec["refs"], (name, sorted(used))
        assert used <= defined
        used_all |= used
    assert used_all == defined


def test_key_numbers_and_legal_dates_are_present():
    _, b1 = _load("01-wash-trading-indicators.md")
    for token in [
        "0.9624", "0.8440", "0.8611", "0.8966", "0.7694", "0.9808", "0.9599",
        "22.34%", "10.64%", "5.84%", "0.2234", "0.1064", "42.4%",
        "929,554", "33,026", "360", "465", "144", "94", "SOL/USDT",
    ]:
        assert token in b1, token
    _, b2 = _load("02-stablecoins-sanctions-mica.md")
    for token in [
        "9 June 2023", "30 June 2024", "30 December 2024", "2023/1114", "2023/1113",
        "2018/843", "Titles III", "Title VI", "not a sanctions list",
    ]:
        assert token in b2, token
    assert "not legal" in b2.lower()
