---
title: "Measuring wash trading on centralised exchanges: indicators, thresholds and why validation fails"
date: 2026-12-30
reading_time: "9 min"
topics: [market integrity, wash trading, validation, crypto]
author: Aniket Mazumdar
status: published
disclaimer: "Independent research note. Views are my own; not legal, compliance or investment advice. It uses synthetic wash-episode labels injected into real public trades and makes no allegation about any exchange, person or token."
---

## Summary

- Wash trading is trading against oneself, or coordinated trading that creates apparent activity without real economic exposure. IOSCO names wash-trading among the manipulative practices its crypto market-integrity recommendations target [R1]; the U.S. SEC's October 2024 action described alleged self-trading, "commonly referred to as wash trading", on crypto asset trading platforms [R2].
- I test nine simple indicators on **360 hourly windows** of real public spot trades for ADA/USDT, LINK/USDT and SOL/USDT over 20–24 December 2026, injecting **129 synthetic wash windows** (465 episodes, 33,026 trades) into 929,554 real trades. Orientation, fitting and thresholds use the first three days; the last two are held out.
- **The label is synthetic.** The injection uses round-lot quantities, alternating sides, short spacing and a constant price, so the test measures whether a pipeline recovers *that* recipe, not whether it proves manipulation. It supports no allegation about any venue or participant.
- Best single indicator on train was **round-lot share** (AUC 0.9624), falling to **0.8440** on test; the test-best indicator was **self-match rate** (0.8611), second on train. The logistic composite reached test **ROC-AUC 0.8966 / PR-AUC 0.7694**.
- A threshold tuned to maximise F1 on train flagged **22.34%** of clean test windows (21/94), up from 5.84% on train. A stricter 1%-target threshold still flagged **10.64%** of clean test windows at 60% recall. One pair (SOL/USDT) produced most false positives.
- The conclusion is procedural: these indicators are triage signals, not evidence; synthetic labels and threshold transfer are the failure modes most likely to make a detector look better than it is.

## What this note is — and is not

This is an empirical methods note with a reproducible artifact: not a surveillance product, legal analysis, or a claim that any named or unnamed exchange, market maker, token or person has engaged in wash trading. Limitations come first:

1. **Synthetic labels.** Wash windows come from a documented injection script that matches several indicators by design. AUCs are optimistic and rankings are specific to this generator.
2. **Small test set.** One seed, three pairs, five days, 144 test windows and 50 injected test windows; no confidence intervals; hourly windows can split episodes.
3. **Proxy observability.** Public `aggTrades` have no account or order identifiers. "Self-match" detects only adjacent opposite-side same-size trades within two seconds, not two trades by one account. There is no order-book or identity data.
4. **Temporal split, not causal identification.** Two later days stress-test the pipeline but do not sample future regimes or real enforcement cases.

## The measurement problem

Reported volume feeds rankings, listings, attention and fees; if much of it is self-generated, that signal is distorted. Cong, Li, Tang and Yang study 29 exchanges and find abnormal first-digit distributions, size rounding and transaction-tail distributions on unregulated venues, estimating wash trading averaged over 70% of reported volume there, while regulated exchanges look closer to ordinary markets [R13]. Their evidence is statistical and model-based, not a list of proved cases.

Regulators also differ in legal reach. The CFTC describes limited oversight of spot virtual-currency cash markets alongside general anti-fraud and manipulation enforcement authority, and warns retail users about virtual-currency trading risks [R3]. A statistical detector is therefore not a substitute for the legal question of which conduct, on which venue, falls within which regime.

Two questions are often conflated. **Detection** asks whether a score ranks suspicious windows above ordinary ones. **Validation** asks whether that ranking survives a change of period, venue, asset and label definition, and whether its error rate fits an operational budget. This note is mostly about validation.

## What I tested

**Data and split.** Real public spot `aggTrades` came from Binance Vision for ADA/USDT, LINK/USDT and SOL/USDT on 20–24 December 2026, aggregated into 360 hourly, pair-level windows (120 per pair). Train covers 20–22 December: 216 windows, 79 injected (36.57%). Test covers 23–24 December: 144 windows, 50 injected (34.72%). All orientation, normalisation, fitting and thresholds use train only.

**Injection.** With seed 25, each window has a 35% probability of receiving wash episodes. There are 59 light and 70 heavy windows and 465 episodes in total. Light episodes use 3–8% of trades and 5–12% of quote volume; heavy episodes use 10–25% of trades and 10–30% of volume. Episodes are paired, balanced, alternating taker-side trades in round-lot quantities, spaced one to four seconds apart at a constant price. These choices create a signal but are also exactly what several indicators look for.

**Indicators.** Nine window-level features:

- **Benford chi-square** and **Benford MAD** on the first significant digit of trade quantity (higher means worse fit).
- **Round-lot share:** trades with quantity `m × 10^k`, `m` in {1, 2, 2.5, 5}.
- **Size entropy:** Shannon entropy of trade sizes divided by `log(n)`; low means repeated sizes.
- **Duplicate-size share:** trades in size values occurring at least five times.
- **Self-match rate:** adjacent opposite-side same-size trades within two seconds (a proxy, not account matching).
- **Volume/price ratio:** hourly quote volume divided by `|log return| + 0.002` (20 bps floor).
- **Order-flow imbalance (abs):** absolute taker-buy minus taker-sell quote, divided by total quote.
- **Flow-price decoupling:** `(1 − |OFI|) × (1 − min(1, |return| / 0.01))`.

Orientation (higher or lower in wash) is fixed from train AUC, and test AUCs are oriented by that train direction. The composite is a standardised logistic regression on log-transformed versions of the first seven features plus OFI and decoupling. Two thresholds come from train: F1-optimal (0.4033) and the 99th percentile of train clean scores, intended as a 1%-FPR target (0.9219).

## Results

Test AUCs fall below train AUCs for most indicators, and the ranking shifts. The chart is regenerated from the committed snapshot: [`figures/indicator_auc.svg`](../figures/indicator_auc.svg).

| Indicator | Train AUC (oriented) | Test AUC | Read |
|---|---:|---:|---|
| Self-match rate | 0.7922 | **0.8611** | Test-best; adjacent-trade proxy |
| Round-lot share | **0.9624** | 0.8440 | Train-best; drops on test |
| Size entropy | 0.6602 | 0.6794 | Modest |
| Benford MAD | 0.6031 | 0.6326 | Weak |
| Duplicate-size share | 0.6122 | 0.6217 | Modest; overlaps lot sizes |
| Flow-price decoupling | 0.5643 | 0.5951 | Weak |
| Benford chi-square | 0.5635 | 0.5581 | Near chance |
| Order-flow imbalance | 0.5192 | 0.5017 | Chance |
| Volume/price ratio | 0.5158 | 0.4653 | Below chance on test |

Train-selected best single indicator was round-lot share; it was not best on test. Benford is weak because clean windows already fit it poorly: exchange lot, tick and price rules constrain quantities. Median test MAD is 0.0298 for clean windows and 0.0381 for injected ones; Benford chi-square medians are 263.8 versus 326.7.

The composite discriminates better than any single feature and shows the transfer problem:

| Operating point | Split | Precision | Recall | F1 | FPR | Alerts |
|---|---|---:|---:|---:|---:|---:|
| Threshold 0.4033 (F1 on train) | Train (216) | 0.9048 | 0.9620 | 0.9325 | 0.0584 | 84 |
| Threshold 0.4033 (same) | Test (144) | 0.7000 | 0.9800 | 0.8167 | 0.2234 | 70 |
| Threshold 0.9219 (1%-FPR target) | Train | 0.9500 | 0.4810 | 0.6387 | 0.0146 | 40 |
| Threshold 0.9219 (same) | Test | 0.7500 | 0.6000 | 0.6667 | 0.1064 | 40 |

Test ROC-AUC is 0.8966 and PR-AUC 0.7694, against 0.9808 and 0.9599 on train. At the F1 threshold recall is almost perfect — one light ADA/USDT window missed — but the false-positive rate nearly quadruples out of time. The stricter threshold cuts alerts to 40 of 144 test windows (27.8%) but still leaves a 10.64% clean-window false-positive rate ([`figures/fpr_transfer.svg`](../figures/fpr_transfer.svg)).

Aggregates hide where errors come from. At the F1 threshold, recall is 21/22 (95.5%) for light injections and 28/28 (100%) for heavy ones. Clean windows are flagged 21/94 (22.3%) overall, but by pair the false-positive rates are 0.0% for LINK/USDT, 25.0% for ADA/USDT and **42.4% for SOL/USDT**, which accounts for most false positives. The one false negative is ADA/USDT at 03:00 UTC on 24 December, a light episode with 5.1% of trades and 6.3% of volume (score 0.1415).

## Why validation fails

**1. Labels encode the indicators.** Round lots, alternating sides, short spacing and a constant price are the injection recipe. A model can learn that recipe rather than a general property of manipulative trading, so high AUC is an in-distribution result. Real wash trading may use irregular sizes, timing and prices, cross-venue positions or slow loops; a detector trained on one generator cannot claim performance against those. Cong et al. use real exchange patterns, but their estimates remain model-based inferences [R13].

**2. Thresholds do not transfer under temporal shift.** The F1 threshold was calibrated on 216 train windows with a 36.6% injection rate and one volatility-liquidity mix. On the next two days the clean-window score distribution moves enough to lift FPR from 5.84% to 22.34%. The 1%-target threshold, built from train clean scores, lands at 10.64% on test. The clean test sample is only 94 windows, and almost half of test windows alarm at the F1 threshold; analyst capacity and investigation cost are not modelled.

**3. Selection overfits a small sample.** Nine indicators over 360 windows is a small search space, but windows within a pair-day share liquidity and volatility, one seed was used, and the test period is two days. Round-lot share falling from 0.9624 to 0.8440 illustrates this, as does the test-best being self-match rather than the train-best. Volume/price ratio goes below chance (0.4653), and Benford measures sit at 0.56–0.63. Without confidence intervals or rolling out-of-time checks, "best indicator" claims are unsupported.

**4. Definitions matter more than model class.** "Self-match" without account IDs is a heuristic about adjacent tape prints. "Round lot" partly reflects tick and lot rules. "Duplicate sizes" overlaps with round lots. "Volume/price ratio" has a 20 bps floor and is noisy when returns are near zero. These are different proxies with different failure modes; a more complex model on the same nine features will not fix a labelling or definition problem.

## What would make this evidence stronger

- **Pre-registration and genuine out-of-time tests** over multiple months, more pairs, per-pair results and bootstrap intervals.
- **Labels not generated by the same recipe:** order-level or account-level enforcement data where legally available, or a red-team generator with several wash strategies, including adversarial ones.
- **Cost-sensitive evaluation:** alerts per day against analyst capacity and the cost of false positives, not only FPR and F1.
- **Surveillance-grade methods:** documented systems and controls, pair-level normalisation and calibration checks. IOSCO's recommendations and ESMA's MiCA market-abuse technical work point this way [R1][R12].
- **A separation between detection and accusation:** a score prioritises review; it cannot establish intent, identity or a legal violation, which require account-level evidence and an accountable decision.

## Reproducibility and references

The numeric snapshot is [`data/wash_trading_metrics.json`](../data/wash_trading_metrics.json), extracted from the committed `results.json` of the wash-trading experiment at commit `a414a23`. The chart script regenerates both figures from that snapshot without fetching new data. Definitions, injection parameters, confusion counts and caveats are in the source artifact and snapshot; references are in [`references.md`](../references.md).

The result I would defend is narrow: simple tape indicators can detect a round-lot-heavy synthetic injection in-sample, but rankings and thresholds do not transfer cleanly to two held-out days, and the composite's false-positive rate is driven by one pair. Wash-trading scores are investigative leads requiring independent evidence, not findings.
