#!/usr/bin/env python3
"""Regenerate all three research-note figures as deterministic SVG.

No third-party dependencies; reads only committed JSON in data/ and writes
figures/*.svg. No timestamps or random values are embedded.
"""
from __future__ import annotations

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIGURES = ROOT / "figures"

INK = "#111827"
MUTED = "#4b5563"
GRID = "#e5e7eb"
BLUE = "#1f5f8b"
GRAY = "#9ca3af"
AMBER = "#b45309"
GREEN = "#2f6b3a"
RED = "#b91c1c"
FONT = "Helvetica, Arial, sans-serif"


def esc(text) -> str:
    return escape(str(text), quote=True)


def svg_open(width: int, height: int, title: str, desc: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="fig-title fig-desc">',
        f'<title id="fig-title">{esc(title)}</title>',
        f'<desc id="fig-desc">{esc(desc)}</desc>',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<g font-family="{FONT}" fill="{INK}">',
    ]


def text(x, y, value, size=12, fill=INK, weight="normal", anchor="start") -> str:
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{esc(value)}</text>'
    )


def wrap_words(value: str, width: int) -> list[str]:
    words = str(value).split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if len(trial) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def indicator_auc(data: dict) -> str:
    rows = data["indicators"]
    width, height = 880, 500
    left, right = 225, 760
    top = 112
    row_h = 34
    max_auc = 1.0
    title = "Wash-trading indicators: held-out test AUC"
    desc = (
        "Horizontal bars show test AUC for nine indicators after orienting each by its train direction; "
        "grey labels show train AUC. Chance is 0.5. Source: data/wash_trading_metrics.json."
    )
    out = svg_open(width, height, title, desc)
    out.append(text(28, 34, title, size=20, weight="bold"))
    out.append(
        text(
            28, 56,
            "Synthetic wash labels injected into 360 hourly windows; 144 held-out windows (50 injected). "
            "Bar = test AUC; grey text = train AUC.",
            size=12, fill=MUTED,
        )
    )
    out.append(text(28, 76, "Chance (AUC 0.50) shown dashed. Values are not confidence intervals.", size=11, fill=MUTED))
    # chance line and grid
    chance_x = left + 0.5 * (right - left)
    out.append(
        f'<line x1="{chance_x}" y1="{top - 14}" x2="{chance_x}" y2="{top + len(rows) * row_h - 4}" '
        f'stroke="{RED}" stroke-width="1.5" stroke-dasharray="5 4"/>'
    )
    out.append(text(chance_x + 4, top - 18, "chance 0.50", size=11, fill=RED))
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        x = left + tick * (right - left)
        out.append(f'<line x1="{x}" y1="{top - 8}" x2="{x}" y2="{top + len(rows) * row_h - 4}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(x, top + len(rows) * row_h + 16, f"{tick:.2f}", size=11, fill=MUTED, anchor="middle"))
    out.append(text((left + right) / 2, top + len(rows) * row_h + 36, "Test ROC-AUC (oriented by train direction)", size=12, fill=MUTED, anchor="middle"))

    for i, row in enumerate(rows):
        y = top + i * row_h
        auc = float(row["test_auc"])
        bar_end = left + (auc / max_auc) * (right - left)
        out.append(text(left - 12, y + 15, row["label"], size=12, anchor="end"))
        out.append(
            f'<rect x="{left}" y="{y}" width="{max(bar_end - left, 2):.1f}" height="22" rx="2" fill="{BLUE}"/>'
        )
        out.append(text(bar_end + 6, y + 15, f"{auc:.4f}", size=11, fill=INK))
        out.append(text(right + 82, y + 15, f"train {float(row['train_auc']):.4f}", size=10, fill=MUTED, anchor="end"))
    out.append(text(28, height - 16, "Source: wash-trading-detector results.json (commit a414a23), snapshot data/wash_trading_metrics.json. Synthetic labels; no confidence intervals.", size=10, fill=MUTED))
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


def fpr_transfer(data: dict) -> str:
    tr = data["composite"]["train"]
    te = data["composite"]["test"]
    groups = [
        {
            "label": "F1 threshold (0.4033)",
            "train_fpr": float(tr["at_f1_threshold"]["fpr"]),
            "test_fpr": float(te["at_f1_threshold"]["fpr"]),
            "train_recall": float(tr["at_f1_threshold"]["recall"]),
            "test_recall": float(te["at_f1_threshold"]["recall"]),
        },
        {
            "label": "1%-target threshold (0.9219)",
            "train_fpr": float(tr["at_train_fpr1_threshold"]["fpr"]),
            "test_fpr": float(te["at_train_fpr1_threshold"]["fpr"]),
            "train_recall": float(tr["at_train_fpr1_threshold"]["recall"]),
            "test_recall": float(te["at_train_fpr1_threshold"]["recall"]),
        },
    ]
    width, height = 760, 480
    left, right, top, bottom = 100, 700, 120, 120
    y_max = 0.25
    title = "False-positive rate transfer: train vs held-out test"
    desc = "Grouped bars compare clean-window false-positive rates on train and test at two train-calibrated thresholds; recall is annotated."
    out = svg_open(width, height, title, desc)
    out.append(text(28, 34, title, size=20, weight="bold"))
    out.append(text(28, 56, "Same thresholds applied unchanged to the next two days; clean windows only (train 137, test 94).", size=12, fill=MUTED))
    # legend
    out.append(f'<rect x="28" y="74" width="14" height="14" fill="{GRAY}"/>')
    out.append(text(48, 86, "Train", size=12))
    out.append(f'<rect x="108" y="74" width="14" height="14" fill="{BLUE}"/>')
    out.append(text(128, 86, "Held-out test", size=12))

    def y_of(v: float) -> float:
        return top + (1 - v / y_max) * (bottom - top)

    for tick in (0.0, 0.05, 0.10, 0.15, 0.20, 0.25):
        y = y_of(tick)
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(left - 10, y + 4, f"{tick * 100:.0f}%", size=11, fill=MUTED, anchor="end"))
    out.append(
        f'<text x="34" y="{(top + bottom) / 2}" font-size="12" fill="{MUTED}" text-anchor="middle" '
        f'transform="rotate(-90 34 {(top + bottom) / 2})">Clean-window false-positive rate</text>'
    )
    centers = [270, 540]
    bar_w = 62
    for group, cx in zip(groups, centers):
        for offset, key, color in ((-bar_w / 2 - 2, "train_fpr", GRAY), (bar_w / 2 + 2, "test_fpr", BLUE)):
            value = group[key]
            x = cx + offset - bar_w / 2
            y = y_of(value)
            h = bottom - y
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{max(h, 1):.1f}" rx="2" fill="{color}"/>')
            out.append(text(x + bar_w / 2, y - 6, f"{value * 100:.1f}%", size=12, fill=INK, anchor="middle"))
        out.append(text(cx, bottom + 22, group["label"], size=12, anchor="middle"))
        rec = f"recall: train {group['train_recall'] * 100:.1f}% → test {group['test_recall'] * 100:.1f}%"
        out.append(text(cx, bottom + 42, rec, size=11, fill=MUTED, anchor="middle"))
    out.append(text(28, height - 16, "Source: data/wash_trading_metrics.json (from wash-trading-detector results.json). One seed, 144 test windows, no confidence intervals.", size=10, fill=MUTED))
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


def methodology(data: dict) -> str:
    stages = data["stages"]
    width = 960
    top = 118
    row_step = 122
    box_h = 104
    height = top + len(stages) * row_step + 78
    title = "From ledger facts to legal judgement"
    desc = "Six-stage schematic showing what on-chain analytics stages can and cannot evidence; methodology only, no entity data."
    out = svg_open(width, height, title, desc)
    out.append(text(28, 34, title, size=20, weight="bold"))
    out.append(text(28, 56, "What each stage can and cannot evidence. Methodology schematic only; no entity data and no allegation about any person, issuer or address.", size=12, fill=MUTED))
    layer_colors = {"Fact": BLUE, "Inference": AMBER, "Judgement": GREEN}
    for i, (name, color) in enumerate(layer_colors.items()):
        lx = 28 + i * 150
        out.append(f'<rect x="{lx}" y="76" width="12" height="12" fill="{color}"/>')
        out.append(text(lx + 18, 87, name, size=12))
    for i, stage in enumerate(stages):
        y = top + i * row_step
        color = layer_colors.get(stage["layer"], MUTED)
        out.append(f'<rect x="28" y="{y}" width="{width - 56}" height="{box_h}" rx="6" fill="#f8fafc" stroke="{GRID}"/>')
        out.append(f'<rect x="28" y="{y}" width="7" height="{box_h}" rx="3" fill="{color}"/>')
        out.append(f'<rect x="50" y="{y + 12}" width="92" height="20" rx="4" fill="{color}"/>')
        out.append(text(96, y + 26, stage["layer"], size=11, fill="#ffffff", weight="bold", anchor="middle"))
        out.append(text(156, y + 26, stage["title"], size=13, weight="bold"))
        can_lines = wrap_words(stage["can_evidence"], 104)[:2]
        cannot_lines = wrap_words(stage["cannot_evidence"], 104)[:2]
        for j, line in enumerate(can_lines):
            out.append(text(156, y + 46 + j * 14, line, size=11, fill=INK))
        for j, line in enumerate(cannot_lines):
            out.append(text(156, y + 76 + j * 14, line, size=11, fill=MUTED))
        if i < len(stages) - 1:
            out.append(f'<line x1="480" y1="{y + box_h}" x2="480" y2="{y + row_step - 4}" stroke="{GRAY}" stroke-width="1.5"/>')
            out.append(f'<path d="M475 {y + row_step - 8} L480 {y + row_step - 1} L485 {y + row_step - 8}" fill="none" stroke="{GRAY}" stroke-width="1.5"/>')
    out.append(text(28, height - 46, data.get("note", ""), size=10, fill=MUTED))
    out.append(text(28, height - 28, "Fact = observable with provenance; Inference = probabilistic method output; Judgement = accountable human or legal decision.", size=10, fill=MUTED))
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


def main() -> int:
    FIGURES.mkdir(exist_ok=True)
    metrics = json.loads((DATA / "wash_trading_metrics.json").read_text())
    method = json.loads((DATA / "methodology_stages.json").read_text())
    (FIGURES / "indicator_auc.svg").write_text(indicator_auc(metrics))
    (FIGURES / "fpr_transfer.svg").write_text(fpr_transfer(metrics))
    (FIGURES / "sanctions_exposure_method.svg").write_text(methodology(method))
    print("wrote 3 SVG figures to", FIGURES)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
