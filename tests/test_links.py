"""Internal markdown links resolve; no local absolute paths or placeholders."""
import re

from tests.helpers import REFERENCES, ROOT, note_files

FILES = [ROOT / "README.md", REFERENCES, *note_files()]


def _local_links(text: str):
    for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0]
        if target:
            yield target


def test_local_markdown_links_resolve():
    count = 0
    for path in FILES:
        assert path.exists(), path
        for target in _local_links(path.read_text()):
            count += 1
            resolved = (path.parent / target).resolve()
            assert resolved.exists(), f"{path.name}: {target}"


def test_no_absolute_local_paths_or_placeholders_in_markdown():
    for path in FILES:
        text = path.read_text()
        assert "/Users/" not in text, path.name
        for marker in ("TODO", "TBD", "lorem ipsum"):
            assert marker.lower() not in text.lower(), (path.name, marker)
