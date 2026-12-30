---
title: "Stablecoins, sanctions exposure and MiCA: what on-chain analytics can and cannot evidence"
date: 2026-12-30
reading_time: "7 min"
topics: [stablecoins, sanctions, MiCA, on-chain analytics, AML]
author: Aniket Mazumdar
status: published
disclaimer: "Independent research note. Views are my own; not legal, compliance or investment advice. It makes no allegation about any person, issuer, token, exchange or address."
---

## Summary

- Three layers are routinely mixed: **market conduct** (MiCA), **AML and transfer data** (AMLD5, the Transfer of Funds Regulation, FATF), and **sanctions** (EU, UN and national programmes such as OFAC's). "Sanctioned", "exposed" and "MiCA-compliant" belong to different layers.
- MiCA (Regulation (EU) 2023/1114, published 9 June 2023) applied Titles III (asset-referenced tokens) and IV (e-money tokens) from **30 June 2024**, and the rest, including Title VI market abuse, from **30 December 2024** [R4][R5][R6]. It regulates issuers and crypto-asset service providers (CASPs); it is not a sanctions list.
- The Transfer of Funds Regulation (2023/1113) applies from **30 December 2024** and requires originator and beneficiary data for certain crypto transfers [R7]; AMLD5 brought virtual-currency exchange and custodian-wallet providers into the EU AML perimeter [R8]. FATF guidance and its June 2025 update set the global standard and flag implementation gaps [R9][R10].
- On-chain analytics can evidence **ledger facts** when provenance is pinned; clustering, attribution and exposure are **probabilistic inferences** limited by heuristics, list versions and definitions. They do not alone evidence control, knowledge, intent or a legal violation [R11][R14]. The schematic [`figures/sanctions_exposure_method.svg`](../figures/sanctions_exposure_method.svg) separates the stages; nothing here alleges misconduct.

## Scope and disclaimer

Independent research, not legal, compliance, tax or investment advice. The position is as of 30 December 2026, based on the public texts in [`references.md`](../references.md); standards and practice change. "Stablecoin" is used ordinarily; MiCA's categories are narrower (asset-referenced and e-money tokens). "Sanctions exposure" is not a single legal term: its meaning depends on the policy or instruction using it.

## Three legal layers (plain-language map)

| Layer | Main instruments | What it governs | What it does not establish |
|---|---|---|---|
| Market and conduct | MiCA: Title VI market abuse; Titles III–V issuers and CASPs [R4][R6] | Authorisation, disclosure, reserves, conduct; market-abuse prohibitions | A sanctions designation, asset freeze or finding that a transfer is unlawful |
| AML and transfer data | AMLD5 (Directive (EU) 2018/843) [R8]; Transfer of Funds Regulation [R7]; FATF R.15 [R9][R10] | Obliged entities: due diligence, monitoring, reporting; travel-rule data | Proof of intent, or a ban on every public-ledger transfer |
| Sanctions | EU restrictive measures, UN measures, national programmes such as OFAC's [R11] | Designation, asset freezes, prohibitions on making funds or services available | Uniform global lists or one shared legal standard |

MiCA Title VI applies to acts by any person concerning crypto-assets admitted to trading, or for which admission has been requested [R6]: market-integrity law, not sanctions law. OFAC's 2021 virtual-currency guidance instead sets sanctions compliance expectations such as screening, monitoring and blocking [R11]. An issuer or CASP can face all three layers at once.

## What MiCA does and does not do for stablecoins

MiCA creates EU rules for **asset-referenced tokens** (Title III), referencing a currency, commodity or other crypto-assets, and **e-money tokens** (Title IV), referencing an official currency [R4]. It sets authorisation and ongoing requirements for issuers (reserves, redemption, governance, disclosure), a significant-token regime, and a separate authorisation and conduct regime for CASPs under Title V. Titles III and IV applied from 30 June 2024; the rest, including Title VI, from 30 December 2024 [R5].

Four boundaries matter:

1. **MiCA is not the sanctions legal basis.** Sanctions obligations come from EU restrictive measures, UN measures and national programmes as implemented in each jurisdiction. MiCA does not list designated persons or addresses.
2. **MiCA does not supervise every on-chain transfer.** Title VI covers in-scope crypto-assets admitted or requested for admission to trading [R6]; issuer and CASP rules bind those actors. Permissionless activity outside an authorised intermediary is not automatically in scope.
3. **Reserve and redemption rules can interact with freezes.** E-money token holders have redemption rights and issuers face reserve protections under Title IV; a sanctions freeze or contractual block is a different instrument. Reconciling a freeze with redemption, reserve segregation and wallet design is a legal and operational question this note does not resolve.
4. **AML and travel-rule duties sit alongside MiCA.** AMLD5 covers virtual-currency exchange and custodian-wallet providers [R8]; the Transfer of Funds Regulation requires originator and beneficiary information on certain crypto transfers from 30 December 2024 [R7]. FATF's 2025 update keeps pressing for stronger implementation, including cross-border travel-rule application [R9][R10].

## What on-chain analytics can evidence

**1. Ledger facts.** A specified chain or node can show that an address sent a token amount to another at a block height and time, and can show contract events such as a freeze. With chain, block range, contract and decoding rules stated, this is reproducible and is the strongest category. It does not show who controlled either address, or why funds moved.

**2. Address graph.** Linking inputs, outputs, timing and counterparties produces a graph of observed flows. It can show a common intermediary or funding source. It does not show common beneficial ownership: exchanges, custodians, market makers and shared hot wallets link unrelated customers.

**3. Clustering and attribution.** Heuristics such as common-input ownership, change-address detection and deposit-address reuse date back to early Bitcoin measurement work [R14]. They are probabilistic and context-dependent; account-based chains, smart-contract wallets, multi-party custody and cross-chain bridges complicate classic heuristics. A cluster is an inference about probable control, not a legal identity.

**4. Sanctions screening.** Exact address screening compares an address with a list at a version and date. Fuzzy name or related-address matching adds judgement and false positives. A match can support escalation; it does not show knowledge, intent or that a near-match is the designated person. Entries change through designations, delistings, licences and court decisions, so version and date are evidence.

**5. Exposure and taint analysis.** "Exposure" usually means an address is within some graph distance of a flagged seed, or receives a weighted share of traced funds. The result depends entirely on definitions: seeds, direction, hops, decay, cross-chain hops, transaction- or address-level graph. A "60% tainted" figure is not a property of the funds; it is an output of a chosen algorithm.

**6. Reserve and attestation claims.** Issuers may publish reserve addresses or attestations. On-chain token supply is observable, but customer liabilities are usually off-chain accounting. An attestation is not a full audit; on-chain reserves do not show the quality, maturity or legal availability of all reserve assets, and a cut-off report does not prove a freeze or redemption was lawful.

## A claim-by-claim taxonomy

| Claim | What can support it | What it cannot show | Minimum disclosure |
|---|---|---|---|
| "A transferred X to B" | Chain data, decoded logs, block/time | Who controlled A or B, or why | Chain, block range, contract, decimals, node |
| "A and B are one entity" | Clustering heuristic plus corroboration | Legal ownership or control by itself | Heuristic version, thresholds, false-positive classes |
| "A is a sanctioned address" | Exact match to a named list entry | Knowledge, intent, or identity from a fuzzy name match | List, version/date, exact vs fuzzy rule, score |
| "A is exposed to sanctioned E" | Path or proximity under a stated rule | Control, culpability, or that funds are "dirty" | Seeds, date, depth, direction, weighting, chains |
| "Issuer froze A" | Contract event and/or issuer statement | Legal basis or full scope of the freeze | Contract, transaction hash, issuer notice, terms |
| "Reserves cover liabilities" | On-chain reserve balances plus liability reconciliation | Quality/completeness of off-chain reserves | Cut-off, address list, attestation vs audit |

Each row separates observation, inference and judgement. If a sentence cannot point to a row, it likely claims too much.

## Where MiCA, AML and sanctions interact

**Freeze and redemption.** Title IV gives e-money token holders redemption rights and imposes reserve protections [R4]; sanctions freezes prohibit making funds available to designated persons. Where an issuer can block addresses, it must reconcile a freeze with other holders' redemption rights and reserve rules. A bug in a freeze function is not a sanctions obligation, and a sanctions match is not a token-level dispute.

**Surveillance and market abuse.** MiCA Title VI covers market-abuse conduct for in-scope crypto-assets [R6], and ESMA's technical work addresses systems and data to detect and prevent market abuse under MiCA [R12]. On-chain analytics can support surveillance, but order-book and identity data sit with exchanges and CASPs; public graph data alone is weak evidence of manipulation.

**Perimeter and travel data.** Travel-rule information is collected by obliged intermediaries at initiation or receipt [R7][R8]. Self-custody, unhosted wallets, bridges and non-custodial protocols can leave gaps analytics may infer around but cannot always fill. FATF's 2025 update keeps attention on implementation gaps [R9][R10]; state coverage and source so that "on-chain" is not mistaken for "complete".

## Limitations and what would change this view

This is a public-source synthesis, not a legal opinion or empirical study of stablecoin flows. It analyses no issuer's reserve report, freeze events or list changes and uses no entity data. Technical standards and national implementation vary; FATF guidance is not directly binding; OFAC guidance is one national programme among several. How courts and supervisors reconcile redemption, reserve protections and sanctions freezes will evolve.

Three developments would change the analysis: a clear supervisory or judicial decision on sanctions freezes and EMT redemption rights; audited, liability-complete reserve disclosures with consistent cut-offs; and peer-reviewed error-rate studies for clustering and tracing across account-based chains and bridges. Until then, separate what the ledger proves, what an inference suggests and what a legal instrument requires.

Sources are in [`references.md`](../references.md). The companion empirical note is [`notes/01-wash-trading-indicators.md`](01-wash-trading-indicators.md).
