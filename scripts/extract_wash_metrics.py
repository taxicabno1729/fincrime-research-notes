#!/usr/bin/env python3
"""Extract the committed research-note metrics from wash-trading-detector results.

Usage:
    python3 scripts/extract_wash_metrics.py ../wash-trading-detector/results.json \
        --out data/wash_trading_metrics.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

INDICATOR_LABELS = {
    "benford_chi2": "Benford chi-square",
    "benford_mad": "Benford MAD",
    "round_lot_share": "Round-lot share",
    "size_entropy": "Size entropy",
    "duplicate_size_share": "Duplicate-size share",
    "self_match_rate": "Self-match rate",
    "volume_price_ratio": "Volume / price ratio",
    "ofi_abs": "Order-flow imbalance",
    "flow_price_decoupling": "Flow-price decoupling",
}


def extract(src: dict) -> dict:
    indicators = []
    for key in src["indicator_order"]:
        v = src["indicators"][key]
        direction = v["direction_from_train"]
        train_oriented = v["train_auc"] if direction == "higher_in_wash" else 1.0 - v["train_auc"]
        indicators.append(
            {
                "key": key,
                "label": INDICATOR_LABELS.get(key, key),
                "description": v["description"],
                "direction_from_train": direction,
                "train_auc": round(train_oriented, 4),
                "test_auc": round(v["test_auc_oriented"], 4),
            }
        )
    indicators.sort(key=lambda r: (-r["test_auc"], r["key"]))

    comp = src["composite"]
    out = {
        "provenance": {
            "source_repo": "https://github.com/taxicabno1729/wash-trading-detector",
            "source_commit": "a414a23",
            "source_file": "results.json",
            "extracted_on": "2026-12-30",
            "method": "scripts/extract_wash_metrics.py (stdlib only); no new market data fetched",
            "note": "Snapshot of the committed wash-trading-detector artifact; all figures in this notes repo derive from this file.",
        },
        "dataset": {
            "pairs": src["dataset"]["pairs"],
            "date_range": src["dataset"]["date_range"],
            "windows": src["dataset"]["windows"],
            "real_trades": src["dataset"]["real_trades"],
            "injected_trades": src["dataset"]["injected_trades"],
            "windows_injected": src["dataset"]["windows_injected"],
            "injected_rate": src["dataset"]["injected_rate"],
            "episodes": src["dataset"]["episodes"],
            "train": src["split"]["train"],
            "test": src["split"]["test"],
        },
        "indicators": indicators,
        "best_single_on_train": {
            "name": src["best_single_indicator"]["name"],
            "train_auc": round(src["best_single_indicator"]["train_auc_oriented"], 4),
            "test_auc": round(src["best_single_indicator"]["test_auc_oriented"], 4),
        },
        "composite": {
            "type": comp["type"],
            "train": {
                "roc_auc": comp["train"]["roc_auc"],
                "pr_auc": comp["train"]["pr_auc"],
                "at_f1_threshold": comp["train"]["f1_train"],
                "at_train_fpr1_threshold": comp["train"]["train_fpr1"],
            },
            "test": {
                "roc_auc": comp["test"]["roc_auc"],
                "pr_auc": comp["test"]["pr_auc"],
                "at_f1_threshold": comp["test"]["f1_train"],
                "at_train_fpr1_threshold": comp["test"]["train_fpr1"],
            },
            "thresholds": comp["train"]["thresholds"],
        },
        "test_by_intensity_at_f1": src["test_by_intensity_at_f1"],
        "test_by_pair_at_f1": src["test_by_pair_at_f1"],
        "error_analysis": {
            "primary_threshold": src["error_analysis"]["primary_threshold"],
            "train_false_positives": src["error_analysis"]["train_false_positives"],
            "test_false_positives": src["error_analysis"]["test_false_positives"],
            "test_false_negatives": src["error_analysis"]["test_false_negatives"],
            "false_negative_detail": src["error_analysis"]["false_negatives"],
        },
        "caveats": src["caveats"],
    }
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("--out", type=Path, default=Path("data/wash_trading_metrics.json"))
    args = ap.parse_args()
    payload = extract(json.loads(args.source.read_text()))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    print("wrote", args.out, "indicators", len(payload["indicators"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
