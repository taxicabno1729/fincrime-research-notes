"""Reference list integrity, citation coverage and URL syntax."""
import re
from urllib.parse import urlsplit

from tests.helpers import REFERENCES, cited_refs, note_files

REQUIRED_URL_PARTS = [
    "iosco.org/library/pubdocs/pdf/IOSCOPD747.pdf",
    "sec.gov/newsroom/press-releases/2024-166",
    "cftc.gov/LearnAndProtect/AdvisoriesAndArticles/understand_risks_of_virtual_currency.html",
    "eur-lex.europa.eu/eli/reg/2023/1114/oj",
    "eur-lex.europa.eu/eli/reg/2023/1113/oj/eng",
    "eur-lex.europa.eu/eli/dir/2018/843/oj",
    "esma.europa.eu/publications-and-data/interactive-single-rulebook/mica/article-149",
    "esma.europa.eu/publications-and-data/interactive-single-rulebook/mica/article-86",
    "fatf-gafi.org/en/publications/Fatfrecommendations/Guidance-rba-virtual-assets-2021.html",
    "fatf-gafi.org/en/publications/Fatfrecommendations/targeted-update-virtual-assets-vasps-2025.html",
    "ofac.treasury.gov/media/913571/download",
    "doi.org/10.1287/mnsc.2021.02709",
    "dl.acm.org/doi/10.1145/2504730.2504747",
]


def _reference_text():
    return REFERENCES.read_text()


def test_reference_ids_are_complete_and_unique():
    text = _reference_text()
    ids = re.findall(r"^\s*-\s*\*\*\[(R\d+)\]\*\*", text, flags=re.M)
    assert ids == [f"R{i}" for i in range(1, 15)]


def test_all_urls_are_syntactically_valid_https():
    urls = re.findall(r"https?://[^\s>)\]]+", _reference_text())
    assert len(urls) >= 14
    cleaned = []
    for raw in urls:
        url = raw.rstrip(".,;:")
        parts = urlsplit(url)
        assert parts.scheme == "https", url
        assert parts.netloc and "." in parts.netloc and " " not in parts.netloc, url
        assert "." in parts.netloc.split(":")[0], url
        cleaned.append(url)
    assert len(set(cleaned)) >= 14
    joined = "\n".join(cleaned)
    for part in REQUIRED_URL_PARTS:
        assert part in joined, part


def test_every_reference_is_used_and_every_citation_defined():
    defined = set(re.findall(r"\*\*\[(R\d+)\]\*\*", _reference_text()))
    used = set()
    for path in note_files():
        used |= set(cited_refs(path.read_text()))
    assert used <= defined
    assert used == defined
    assert len(used) == 14


def test_no_placeholders_in_references_or_notes():
    for path in [REFERENCES, *note_files()]:
        low = path.read_text().lower()
        for marker in ("todo", "tbd", "placeholder", "insert citation"):
            assert marker not in low, (path.name, marker)
