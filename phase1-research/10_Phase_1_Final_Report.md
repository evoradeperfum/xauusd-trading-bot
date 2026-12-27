# 10 — Phase 1 Final Report: XAUUSD Market Research & Knowledge Development

**Date:** 2026-12-27 · **Phase:** 1 (research only) · **Status:** Complete, awaiting user review. **Phase 2 must not begin until this documentation is reviewed and approved by the user.**

> **Disclaimer:** Educational research only, not financial advice. No live trades were placed, no strategy was developed, and no backtesting was performed in Phase 1. Trading leveraged gold CFDs carries a high risk of loss; ESMA reported 74–89% of retail CFD accounts lose money. Sources for every section are in documents 01–09; all accessed 2026-12-27.

## Executive summary

1. **Retail XAUUSD is not an exchange market.** It is a broker CFD / rolling-spot contract referencing OTC spot gold. There is no central exchange, no consolidated tape, and **no true volume** on a retail MT5 feed. This single fact invalidates, as usually marketed, volume-profile and order-flow methods applied to CFD tick data, and makes every broker's feed, spread, and history slightly different.
2. **Gold's macro drivers are real but regime-dependent.** Real yields, the dollar, Fed policy, central-bank buying, and ETF flows matter through identifiable mechanisms, but correlations (gold–DXY, gold–real yields) are not fixed laws; the real-yield relationship has been counterbalanced since 2022 by central-bank/fiscal demand (World Gold Council).
3. **Methodology evidence is sharply uneven.** Trend/momentum and volatility have peer-reviewed support (mostly diversified, monthly-horizon — transfer to intraday retail gold is unproven). SMC/ICT concepts (order blocks, fair value gaps, liquidity grabs) have **no credible peer-reviewed validation** found, heavy subjectivity, and high hindsight-bias risk.
4. **The 85% accuracy + 1:2 R:R combined target is, as stated, almost certainly unrealistic** (Section 5). It implies +1.55R expectancy per trade before costs — an extraordinary edge for a liquid market. It should be treated as an aspirational research question to be measured honestly, never as a design assumption, and never met by manipulating definitions, cherry-picking, or overfitting.
5. **Data is obtainable but must be chosen deliberately.** MT5 broker history is convenient but broker-specific with limited tick depth; Dukascopy is a plausible independent tick source (XAUUSD depth in its official bucket still to confirm); COMEX GC data via CME DataMine is the only route to true volume/order book, at real cost.

## 1. What was learned about XAUUSD (01–03)

- **Instruments:** LBMA loco-London spot (OTC, cleared, >20m oz/day net clearing per LBMA Oct 2026), LBMA Gold Price auctions 10:30/15:00 London (ICE Benchmark Administration), COMEX GC futures (100 oz, $0.10 tick — CME fact card, dated 2019, re-verify), gold ETFs, and retail XAUUSD CFDs. World Gold Council segment volumes (Nov 2026) show OTC dominating exchange/ETF flow.
- **Contract variability:** "1 lot = 100 oz" and pip conventions ($0.01/$0.10/$1) are practitioner conventions that **differ by broker** — every spec (lot size, tick value, swap, triple-swap day, rollover, stop-out, leverage cap) must be verified with the actual broker before any sizing calculation is trusted.
- **Costs are the silent strategy-killer:** spread, commission, swap (overnight financing), and slippage — especially spread widening and gaps around CPI/NFP/FOMC and daily rollover. No verified "typical spread/ADR/session share" numbers are claimed in Phase 1; those must be measured on the chosen feed in Phase 2.
- **Sessions:** Asian / London / New York with London and the London–New York overlap generally the most liquid (qualitative, sourced); exact volatility/volume shares are **unverified** and flagged for measurement. LBMA auctions and COMEX Globex hours/break are anchor times. Timezone/DST handling (broker server time vs UTC vs London/New York local) is a first-order backtesting pitfall.
- **Macro factors (direction, mechanism, evidence strength in 03):** real (TIPS) yields — opportunity-cost channel, strong but regime-dependent; DXY — denomination/relative-rate channel, regime-dependent; Fed policy and CPI/PCE/NFP surprises — via real-rate and dollar repricing, event risk dominates intraday; geopolitics/safe-haven — conditional, not automatic; central-bank buying — large (863.3t in 2025, 1,092.4t in 2024, WGC), price-insensitive, partly unreported; ETF flows — investment-demand gauge; jewellery/industrial — slower, price-elastic.

## 2. Methodologies ranked by testability (04)

Ranking is by **testability**, not promised profit. No methodology currently justifies a claim of ≥85% accuracy at 1:2 R:R with positive expectancy after costs on retail XAUUSD.

| Rank | Methodology | Testability | Evidence status |
|---:|---|---|---|
| 1 | Quantitative/Statistical (framework) | Very high | Methodological standard; overfitting literature peer-reviewed |
| 2 | Trend Following | Very high | Peer-reviewed (Moskowitz-Ooi-Pedersen 2012; Hurst-Ooi-Pedersen 2017), diversified/monthly |
| 3 | Volatility & Momentum | Very high | Peer-reviewed (momentum; ARCH/GARCH volatility clustering) |
| 4 | Mean Reversion | High | Peer-reviewed long-horizon equities; intraday gold unproven, tail risk |
| 5 | Market Structure & Price Action | Medium-high | Mixed TA literature (Park & Irwin 2007); codable if rules frozen |
| 6 | Support/Resistance | Medium-high | Order-clustering mechanism peer-reviewed in FX (Osler 2003); gold levels unproven |
| 7 | Liquidity Analysis | Medium | Sweep event codable; stop pools unobservable [Hypothesis] |
| 8 | Volume Profile (COMEX only) | Medium | Algorithmic with real GC volume; CFD tick-volume version invalid as claimed |
| 9 | Order Flow (COMEX only) | Medium-low retail | Peer-reviewed in equities (Cont et al. 2014); CFD version not testable as claimed |
| 10 | Supply & Demand | Low-medium | Practitioner-only; arbitrary base/departure choices |
| 11 | SMC | Low | No credible peer-reviewed validation found |
| 12 | ICT | Lowest | SMC subjectivity + narrative/time-model multiplicity |

**Deserve further investigation, in order:** (1) trend/time-series momentum + volatility-based sizing, with explicit horizon-transfer test to gold; (2) mean reversion with regime controls, tail risk as primary question; (3) support/resistance and liquidity sweeps as **event studies** with placebo levels (round numbers, prior day/week extremes); (4) market structure only as a codified state filter; (5) volume profile/order flow **only if** COMEX GC data is obtained and CFD basis mapping tested; (6) SMC/ICT/supply-demand only decomposed into single pre-registered components (FVG fill vs placebo, order-block return vs matched S/R, sweep direction), with low prior expectation and narrative excluded from scoring.

## 3. What can be objectively measured and tested (04–06)

| Concept | Objectively definable? | Operational definition sketch | Data needed |
|---|---|---|---|
| Trend / momentum | Yes | Sign/magnitude of return over fixed lookback | OHLC, any timeframe |
| Volatility (ATR, realised vol) | Yes | Fixed-window ATR / return stdev | OHLC / ticks |
| Mean-reversion z-score | Yes | (price − MA)/stdev, half-life | OHLC |
| Swing high/low, BOS/CHoCH | Yes, if frozen | k-bar fractal, confirmation lag, close-vs-wick break rule stated in advance | OHLC |
| Prior day/week high-low, session high/low | Yes | Calendar/session boundaries in fixed timezone | OHLC + timezone spec |
| Round numbers | Yes | Fixed $ increments; which increment matters is [Hypothesis] | OHLC |
| Equal highs/lows, sweep event | Yes as event | Tolerance band + breach + close-back rule | OHLC/ticks |
| Stop pools / institutional intent | **No** | Unobservable in public data [Hypothesis] | Would need order-level data |
| Order block / FVG / premium-discount entry quality | Only with arbitrary frozen choices | Must pre-register exact rules; subjectivity remains | OHLC |
| Volume profile POC/VAH/VAL | Yes on COMEX GC; **no** on CFD | Volume-at-price histogram, 70% value area convention | GC futures volume |
| Delta / footprint / absorption | Yes on exchange book; **no** on MT5 CFD | Aggressor-classified trades, DOM | CME MBO/depth data |
| COT positioning extremes | Yes, lagged | CFTC weekly (semiweekly from 16 Dec 2026), 2-day lag | CFTC reports |
| Macro event impact | Yes | Release surprise vs consensus, event windows | Calendar history + ticks |

Key risks in all structure/liquidity concepts: hindsight labelling, repainting (unconfirmed swings), tolerance-band data-mining, and reversal-vs-continuation ambiguity — the one unreviewed ICT/SMC preprint found (G10 FX) reported sweeps predicting **continuation**, contrary to textbook reversal claims. Conflicting evidence is recorded in 04/05, not smoothed over.

## 4. Risk management and performance standards (07)

- Risk per trade, position sizing (risk $ ÷ (stop distance $/oz × oz per lot)), structure vs ATR stops, daily/weekly drawdown circuit breakers, consecutive-loss mathematics, correlation/exposure limits, news-event restrictions, capital preservation, and Kelly caveats are documented in 07 with clearly-labelled illustrative examples. The 0.25–1% risk range and specific drawdown limits are **[Opinion — unverified]** practitioner conventions, not proven optima.
- Minimum 1:2 R:R trades hit rate for payoff: all else equal, a target twice as far is hit less often. R:R alone says nothing about expectancy without the win rate and costs.

### Accuracy definitions (must never be conflated)

- **Prediction accuracy:** direction correct over a stated horizon, often with no stop/target — can look high while being untradeable.
- **Setup accuracy:** fraction of identified setups that meet a stated success criterion — inflatable by cherry-picking which setups "counted."
- **Trade win rate:** fraction of executed trades closed in profit under stated stop/target/cost rules — the only one that enters expectancy directly.

## 5. Verdict on 85% accuracy + 1:2 R:R

- Breakeven win rate at 1:2 before costs: **33.3%** (1/(1+2)).
- At 85% win rate and 1:2: expectancy = 0.85×2 − 0.15×1 = **+1.55R per trade before costs**. Sustained over any meaningful sample in a liquid market, this would be historically extraordinary — implying, via Kelly, an optimal bet fraction of 77.5% of capital per trade, which itself signals the input assumptions are not credible as a planning basis.
- Numbers like 85% typically arise from definition inflation: direction-over-horizon without stop/target, in-sample fitting, cherry-picked setups, excluding costs/slippage, or counting partial/breakeven outcomes as wins.
- **Recommendation:** keep 85%/1:2 only as a stated research target to be measured against, with honest Phase 2 success criteria instead: positive expectancy **after** spread/commission/swap/slippage, out-of-sample and walk-forward consistency, sufficient sample size with confidence intervals, controlled maximum drawdown, and Sharpe/profit factor reported with uncertainty. Never manipulate data, overfit, or hide losing results to meet the target (Bailey & López de Prado on backtest overfitting).

## 6. Suitable data sources (08)

| Source | Suitable for | Limitations |
|---|---|---|
| MT5 broker history | Convenience; matching eventual execution feed | Broker-specific, limited tick depth, quality varies; server timezone/DST |
| Dukascopy | Independent tick/M1 bid-ask history candidate | XAUUSD presence/depth in official bucket **not yet confirmed** |
| TrueFX | FX tick history | XAUUSD in free archive **not confirmed** (metals confirmed for streaming) |
| CME DataMine (GC) | True volume, order book, volume profile/order flow | Licensed, real cost; GC-specific pricing not verified (1OZ examples only) |
| LBMA | Benchmark auction prices | Licensing; benchmark only, not intraday path |
| FRED | Macro series (yields, dollar) | Release timing/vintage care needed |
| Economic calendar history | Event windows, surprises | Vendor depth/consensus provenance/pricing unverified |

Recommended Phase 2 dataset (specification only, not executed): tick or M1 bid/ask base with spread, derived M5/M15/H1/H4/D1, explicit UTC storage with session mapping, documented cleaning checks (missing/duplicate bars, spread outliers, timezone alignment, rollover, cross-source reconciliation), and chronological in-sample / validation / untouched holdout splits. Tick data gives execution realism at high storage/compute cost; D1 gives long history but no intraday path — timeframe choice must follow the hypothesis, not convenience (full table in 08).

## 7. Risks and limitations identified

- **Market risk:** leverage, gaps (weekend/news), spread widening, slippage, swap drag, broker/counterparty and offshore-protection risk (FCA warning).
- **Evidence risk:** most retail gold "methods" are practitioner narrative; academic results are mostly other markets/horizons.
- **Data risk:** broker-feed bias, survivorship, timezone/DST errors, lookahead via unconfirmed swings or revised macro data.
- **Statistical risk:** overfitting, data-snooping, multiple testing, small samples, regime change.
- **Behavioural/process risk:** definition inflation to hit accuracy targets; narrative explanations substituted for scoring.

## 8. Research gaps / unverified claims

Explicitly **not verified** in Phase 1 (flagged in documents, not asserted): average daily range/ATR; session volatility/volume shares; typical spreads, slippage, swap rates; gold–DXY and gold–real-yield correlation coefficients; DXY basket weights (ICE methodology not opened); FOMC/BEA release times (primary pages not opened); any specific broker's specs; stop-pool existence/size/intent in XAUUSD; sweep-reversal predictiveness in gold; round-number increment that matters in gold; POC/VAH/VAL magnet effects; COT-extreme reversal prediction; Dukascopy/TrueFX XAUUSD historical depth; CME GC DataMine pricing; calendar-vendor history quality. Secondary summaries for Jegadeesh–Titman, ARCH/GARCH, and Lo et al. must be replaced with primary papers before Phase 2 quotation. CME GC fact card is dated 2019 — re-verify live specs.

## 9. Recommended Phase 2 priorities (ordered, pending user approval)

1. **Freeze definitions and success criteria first:** accuracy definition, cost model, holdout protocol, trial-counting, stopping rules — pre-registered before seeing holdout data.
2. **Secure and validate data:** confirm Dukascopy XAUUSD tick depth or chosen broker MT5 export; build cleaning/validation pipeline; measure ADR, session ranges, spreads/slippage on that feed (closing Phase 1 gaps with measurement, not blogs).
3. **Baseline event studies:** prior day/week extremes, round numbers, session highs/lows, sweep reversal vs continuation — with placebo levels.
4. **Trend/momentum + volatility sizing** at explicitly chosen horizons; test transfer to gold honestly, including failure modes.
5. **Mean reversion with regime controls**, tail-risk-first.
6. **Macro/event overlay:** CPI/NFP/FOMC windows, real-yield/dollar regime filters — as risk filters before signal sources.
7. **Only then** decomposed SMC/ICT component tests, and volume-profile/order-flow **only if** COMEX GC data is procured.
8. Paper-trading / forward-test protocol design before any live capital discussion.

## 10. Deliverables and next step

Documents 01–10 in `~/workspace/xauusd-phase1-research/` constitute the complete Phase 1 documentation. **Do not begin Phase 2 until the user has reviewed Phase 1 and approved proceeding.** Capital preservation and scientific validation take priority over achieving an attractive accuracy percentage.

> **Disclaimer:** Educational research only, not financial advice. Trading leveraged gold CFDs carries a high risk of loss.

## Sources

Full grouped source list with URLs, publishers, access date (2026-12-27), and reliability notes: see `09_Research_Sources.md`. Key primary sources relied on in this report: World Gold Council https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-full-year-2025 · LBMA https://www.lbma.org.uk/prices-and-data/clearing-data · ICE Benchmark Administration https://api1.ice.com/iba/lbma-gold-silver-price · CME Group https://www.cmegroup.com/trading/metals/files/fact-card-gold-futures-options.pdf · ESMA https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors · Moskowitz, Ooi & Pedersen (2012) https://econpapers.repec.org/article/eeejfinec/v_3a104_3ay_3a2012_3ai_3a2_3ap_3a228-250.htm · Osler (2003) https://econpapers.repec.org/article/blajfinan/v_3a58_3ay_3a2003_3ai_3a5_3ap_3a1791-1819.htm · Bailey & López de Prado https://academic.oup.com/jrssig/article/18/6/22/7038278
