"""Consistency checks on the committed metrics and methodology snapshots."""
import json

from tests.helpers import DATA, FIGURES

EXPECTED_INDICATORS = {
    "self_match_rate": (0.7922, 0.8611),
    "round_lot_share": (0.9624, 0.8440),
    "size_entropy": (0.6602, 0.6794),
    "benford_mad": (0.6031, 0.6326),
    "duplicate_size_share": (0.6122, 0.6217),
    "flow_price_decoupling": (0.5643, 0.5951),
    "benford_chi2": (0.5635, 0.5581),
    "ofi_abs": (0.5192, 0.5017),
    "volume_price_ratio": (0.5158, 0.4653),
}


def _metrics():
    return json.loads((DATA / "wash_trading_metrics.json").read_text())


def _method():
    return json.loads((DATA / "methodology_stages.json").read_text())


def test_provenance_and_dataset_counts():
    d = _metrics()
    p = d["provenance"]
    assert p["source_repo"] == "https://github.com/taxicabno1729/wash-trading-detector"
    assert p["source_commit"] == "a414a23"
    assert p["source_file"] == "results.json"
    assert p["extracted_on"] == "2026-12-30"
    ds = d["dataset"]
    assert ds["windows"] == 360
    assert ds["real_trades"] == 929554
    assert ds["injected_trades"] == 33026
    assert ds["windows_injected"] == 129
    assert ds["episodes"] == 465
    assert ds["train"]["windows"] == 216 and ds["train"]["injected"] == 79
    assert ds["test"]["windows"] == 144 and ds["test"]["injected"] == 50
    assert ds["train"]["windows"] + ds["test"]["windows"] == ds["windows"]
    assert ds["train"]["injected"] + ds["test"]["injected"] == ds["windows_injected"]
    assert abs(ds["injected_rate"] - 129 / 360) < 5e-4
    assert ds["pairs"] == ["ADAUSDT", "LINKUSDT", "SOLUSDT"]


def test_indicators_match_committed_values_and_ranking():
    d = _metrics()
    rows = d["indicators"]
    assert len(rows) == 9
    assert {r["key"] for r in rows} == set(EXPECTED_INDICATORS)
    for r in rows:
        tr, te = EXPECTED_INDICATORS[r["key"]]
        assert abs(r["train_auc"] - tr) < 1e-9, r
        assert abs(r["test_auc"] - te) < 1e-9, r
        assert 0.4 < r["train_auc"] <= 1.0 and 0.4 < r["test_auc"] <= 1.0
    assert [r["test_auc"] for r in rows] == sorted((r["test_auc"] for r in rows), reverse=True)
    best_train = max(rows, key=lambda r: r["train_auc"])
    assert best_train["key"] == "round_lot_share"
    assert d["best_single_on_train"] == {"name": "round_lot_share", "train_auc": 0.9624, "test_auc": 0.844}
    assert rows[0]["key"] == "self_match_rate"  # test-best
    by_key = {r["key"]: r for r in rows}
    assert by_key["volume_price_ratio"]["test_auc"] < 0.5
    assert by_key["benford_chi2"]["test_auc"] < 0.6
    # rank instability: train-best is not test-best
    assert best_train["key"] != rows[0]["key"]


def _check_block(block, windows):
    tp, fp, fn, tn = block["tp"], block["fp"], block["fn"], block["tn"]
    assert tp + fp + fn + tn == windows
    p = round(tp / (tp + fp), 4)
    r = round(tp / (tp + fn), 4)
    f1 = round(2 * tp / (2 * tp + fp + fn), 4)
    fpr = round(fp / (fp + tn), 4)
    assert p == block["precision"], (p, block["precision"])
    assert r == block["recall"], (r, block["recall"])
    assert f1 == block["f1"], (f1, block["f1"])
    assert fpr == block["fpr"], (fpr, block["fpr"])
    assert block["alerts"] == tp + fp
    assert round((tp + fp) / windows, 4) == block["alert_rate"]


def test_composite_confusion_arithmetic_and_transfer():
    d = _metrics()
    c = d["composite"]
    assert c["train"]["roc_auc"] == 0.9808 and c["train"]["pr_auc"] == 0.9599
    assert c["test"]["roc_auc"] == 0.8966 and c["test"]["pr_auc"] == 0.7694
    assert c["train"]["roc_auc"] > c["test"]["roc_auc"]
    _check_block(c["train"]["at_f1_threshold"], 216)
    _check_block(c["test"]["at_f1_threshold"], 144)
    _check_block(c["train"]["at_train_fpr1_threshold"], 216)
    _check_block(c["test"]["at_train_fpr1_threshold"], 144)
    f1_train, f1_test = c["train"]["at_f1_threshold"], c["test"]["at_f1_threshold"]
    s_train, s_test = c["train"]["at_train_fpr1_threshold"], c["test"]["at_train_fpr1_threshold"]
    assert f1_train["threshold"] == 0.403344 and s_train["threshold"] == 0.921931
    assert f1_train["fpr"] == 0.0584 and f1_test["fpr"] == 0.2234
    assert s_train["fpr"] == 0.0146 and s_test["fpr"] == 0.1064
    assert f1_test["fpr"] > f1_train["fpr"] * 3.5
    assert f1_test["recall"] == 0.98 and f1_test["fn"] == 1
    assert s_test["recall"] == 0.60 and s_test["alerts"] == 40
    assert c["test"]["at_f1_threshold"]["fp"] == 21
    assert c["test"]["at_f1_threshold"]["tn"] == 73


def test_intensity_pair_and_error_breakdowns():
    d = _metrics()
    inten = d["test_by_intensity_at_f1"]
    assert inten["light"] == {"n": 22, "flagged": 21, "rate": 0.9545, "label": "recall"}
    assert inten["heavy"] == {"n": 28, "flagged": 28, "rate": 1.0, "label": "recall"}
    assert inten["clean"] == {"n": 94, "flagged": 21, "rate": 0.2234, "label": "false_positive_rate"}
    assert inten["light"]["n"] + inten["heavy"]["n"] == 50
    assert inten["clean"]["flagged"] == d["composite"]["test"]["at_f1_threshold"]["fp"]
    pairs = d["test_by_pair_at_f1"]
    assert list(pairs) == ["ADAUSDT", "LINKUSDT", "SOLUSDT"]
    assert sum(v["windows"] for v in pairs.values()) == 144
    assert sum(v["injected"] for v in pairs.values()) == 50
    assert pairs["SOLUSDT"]["fpr"] == 0.4242
    assert pairs["SOLUSDT"]["fpr"] > pairs["ADAUSDT"]["fpr"] > pairs["LINKUSDT"]["fpr"] == 0.0
    assert pairs["LINKUSDT"]["recall"] == 1.0 and pairs["ADAUSDT"]["recall"] == 0.95
    err = d["error_analysis"]
    assert err["test_false_positives"] == 21 and err["train_false_positives"] == 8
    assert err["test_false_negatives"] == 1
    fn = err["false_negative_detail"][0]
    assert fn["pair"] == "ADAUSDT" and fn["injection_intensity"] == "light"
    assert fn["window_start"] == "2026-12-24T03:00:00Z"
    assert fn["score"] == 0.1415


def test_caveats_and_methodology_snapshot():
    d = _metrics()
    assert len(d["caveats"]) >= 5
    joined = " ".join(d["caveats"]).lower()
    assert "synthetic" in joined and "not proven" in joined and "held-out test is small" in joined
    m = _method()
    assert set(m["layers"]) == {"Fact", "Inference", "Judgement"}
    assert len(m["stages"]) == 6
    assert [s["id"] for s in m["stages"]] == ["ledger", "graph", "cluster", "screen", "exposure", "review"]
    assert {s["layer"] for s in m["stages"]} == {"Fact", "Inference", "Judgement"}
    for s in m["stages"]:
        assert s["title"] and s["can_evidence"].startswith("Can evidence")
        assert "Cannot evidence" in s["cannot_evidence"]
    assert "not an assessment" in m["note"] and "no entity data" in m["note"]
    assert (FIGURES / "sanctions_exposure_method.svg").exists()
