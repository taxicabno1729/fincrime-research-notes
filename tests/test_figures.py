"""Figures are valid SVG, deterministic, and regenerated from committed data."""
import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET

from tests.helpers import DATA, FIGURES, ROOT

SVG_NS = "{http://www.w3.org/2000/svg}"
EXPECTED_FIGURES = ["fpr_transfer.svg", "indicator_auc.svg", "sanctions_exposure_method.svg"]


def _hashes():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(FIGURES.glob("*.svg"))}


def _text(name):
    return (FIGURES / name).read_text()


def test_build_script_regenerates_committed_figures_deterministically():
    before = _hashes()
    assert sorted(before) == EXPECTED_FIGURES
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_figures.py")], cwd=ROOT, check=True)
    after = _hashes()
    assert before == after
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_figures.py")], cwd=ROOT, check=True)
    assert _hashes() == after


def test_svgs_parse_without_scripts_or_external_images():
    for name in EXPECTED_FIGURES:
        path = FIGURES / name
        assert path.stat().st_size > 3000, name
        root = ET.fromstring(path.read_text())
        assert root.tag == SVG_NS + "svg"
        assert root.find(SVG_NS + "title") is not None
        assert not list(root.iter(SVG_NS + "script")), name
        assert not list(root.iter(SVG_NS + "image")), name
        text = _text(name)
        assert "href=\"http" not in text and "url(http" not in text, name  # no remote assets


def test_indicator_auc_figure_matches_data():
    data = json.loads((DATA / "wash_trading_metrics.json").read_text())
    text = _text("indicator_auc.svg")
    assert "Wash-trading indicators" in text
    assert "chance 0.50" in text
    assert "no confidence intervals" in text.lower()
    for row in data["indicators"]:
        assert row["label"] in text, row["label"]
        assert f"{row['test_auc']:.4f}" in text, row["test_auc"]
        assert f"train {row['train_auc']:.4f}" in text, row["train_auc"]


def test_fpr_transfer_figure_matches_data():
    data = json.loads((DATA / "wash_trading_metrics.json").read_text())
    tr, te = data["composite"]["train"], data["composite"]["test"]
    expected = [
        tr["at_f1_threshold"]["fpr"], te["at_f1_threshold"]["fpr"],
        tr["at_train_fpr1_threshold"]["fpr"], te["at_train_fpr1_threshold"]["fpr"],
    ]
    text = _text("fpr_transfer.svg")
    assert "False-positive rate transfer" in text
    assert "F1 threshold (0.4033)" in text
    assert "1%-target threshold (0.9219)" in text
    for value in expected:
        assert f"{value * 100:.1f}%" in text, value
    assert "recall: train 96.2% → test 98.0%" in text
    assert "recall: train 48.1% → test 60.0%" in text


def test_methodology_figure_contains_all_stages_and_layers():
    data = json.loads((DATA / "methodology_stages.json").read_text())
    text = _text("sanctions_exposure_method.svg")
    assert "From ledger facts to legal judgement" in text
    assert "no entity data" in text.lower()
    assert "not an assessment" in text
    for stage in data["stages"]:
        assert stage["title"] in text, stage["title"]
        assert stage["layer"] in text, stage["layer"]
    for layer in data["layers"]:
        assert layer in text
    assert text.count("Can evidence") >= len(data["stages"])
    assert text.count("Cannot evidence") >= len(data["stages"])
