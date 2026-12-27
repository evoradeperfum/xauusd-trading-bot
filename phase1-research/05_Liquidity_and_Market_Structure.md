# 05 — Liquidity and Market Structure (XAUUSD)

**Date:** 2026-12-27  
**Phase:** Phase 1 research only — no live trades, no strategy, no backtesting, no Phase 2  
**Status:** Research only, not financial advice

> Every important claim below carries a citation URL with access date 2026-12-27, or is labelled [Hypothesis] / [Opinion — unverified]. No statistics are invented. Where a concept comes from retail “smart money / ICT” vocabulary and has no public dataset behind it, that limitation is stated explicitly.

## 1. What “liquidity” can and cannot mean here

In market microstructure, liquidity normally refers to the ability to trade size quickly with small price impact, reflected in spread, depth, and resilience. [Opinion — unverified: this is the standard textbook framing; no single source is cited for the definition here.]

In retail XAUUSD chart language, “liquidity” is often used differently: a price area where stop-loss, breakout, or take-profit orders are *assumed* to rest — above equal highs, below equal lows, beyond session extremes, or beyond round numbers. That assumption is not directly observable for spot XAUUSD. Spot gold trades over-the-counter (OTC) between counterparties rather than on a single central exchange, so there is no public consolidated order book or stop-order registry for XAUUSD [Hypothesis in application to any specific level; OTC structure described at https://bullionlens.com/guides/spot-vs-futures/ , accessed 2026-12-27, and https://dev.to/wahyudi_basri/what-is-order-flow-trading-in-gold-xauusd-4302 , accessed 2026-12-27].

**Consequence:** “Stop pool at X” is a hypothesis about unseen orders, not a measurement. It can be defined as a price level to watch, but its size, existence, and intent (“institutions hunted stops”) cannot be verified from a retail MT5 chart. [Hypothesis]

## 2. Facts / Evidence

### 2.1 Order clustering at round numbers — the strongest adjacent evidence

The best direct evidence for clustering comes not from gold, but from currencies and equities:

- Osler (2003), using individual stop-loss and take-profit orders at a large currency dealing bank, found take-profit orders cluster particularly strongly at round numbers and stop-loss orders cluster strongly just beyond round numbers; the author links this to trends stalling at support/resistance and moving rapidly after crossing such levels (https://econpapers.repec.org/article/blajfinan/v_3a58_3ay_3a2003_3ai_3a5_3ap_3a1791-1819.htm , accessed 2026-12-27).
- Zhang (SSRN, posted 2024, revised 2025) reports for U.S. stocks that closes just above a round number outperform closes just below by 24.6 basis points the next day in that study’s sample, attributed by the author to limit-order clustering at round prices (https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4718961 , accessed 2026-12-27). This is an equity result, not a gold result; transferring the magnitude to XAUUSD would be [Hypothesis].

Neither study proves that a specific XAUUSD level such as a $50 or $100 increment (e.g. …00 / …50) holds stops today. Which increment counts as “round” for gold at its current price scale is itself a choice that must be pre-defined. [Hypothesis]

### 2.2 What is objectively observable

Prior day/week highs and lows, session highs/lows, equal highs/lows within a tolerance, and swing highs/lows under a stated fractal rule are all functions of a specified price feed, timeframe, timezone, and tolerance. They are reproducible *given those choices*. They are not feed-independent facts: different brokers’ XAUUSD quotes can differ slightly because spot is OTC and aggregated from different contributors (https://bullionlens.com/guides/spot-vs-futures/ , accessed 2026-12-27).

## 3. Operational definitions (proposed for Phase 1, not a strategy)

To make later discussion testable, definitions must be frozen before looking at outcomes. The following are precise *candidate* definitions [Opinion — unverified as to usefulness]:

**Swing high / low (fractal, k=2):** A bar whose high is strictly greater than the highs of the 2 bars before and 2 bars after it (swing high); mirror for swing low. Confirmation lag is therefore 2 bars — the swing is only known after those bars close. Variants: k=1 (more, noisier swings), k=3 or 5 (fewer, later). Any variant is valid as a definition; mixing variants after the fact is not.

**Equal highs / lows:** Two or more swing highs (lows) whose prices differ by ≤ a pre-set tolerance, e.g. ≤ $0.50 or ≤ 0.05% of price, separated by at least N bars, with no intervening close beyond them. Tolerance and N must be stated; “roughly equal” by eye is discretionary.

**Break of structure (BOS):** In an up-sequence of higher swing highs and higher swing lows, a *close* (state timeframe, e.g. M15) above the most recent confirmed swing high. Continuation vs. reversal is a labelling choice.
**Change of character (CHoCH):** The first opposing break — e.g. in that up-sequence, a close below the most recent confirmed higher swing low.
**Close vs. wick break:** Must be chosen in advance. A wick-only penetration that closes back inside is, under a close-based rule, *not* a BOS/CHoCH; under a wick-based rule it is. Calling the same event a “liquidity sweep” if it reverses and a “breakout” if it continues, after seeing the outcome, is hindsight labelling. [Opinion — unverified]

**Dealing range:** The interval between a defined swing low (range low) and swing high (range high) that bound current price, with the rule for when the range is replaced (e.g. close beyond either bound) stated in advance.
**Premium / discount:** Arithmetic split of that range: above the 50% midpoint = premium, below = discount; quartiles (25/50/75%) are a common refinement. This is geometry, not evidence that price is “expensive” in any fundamental sense. [Hypothesis if used predictively]
**Session highs/lows:** High/low over a stated window in a stated timezone (e.g. Asia, London, New York sessions). Session boundaries differ across sources and shift with daylight saving; the timezone rule must be recorded.
**Prior day/week high-low (PDH/PDL, PWH/PWL):** High/low of the previous completed day/week under a stated day boundary (broker server time vs. UTC vs. New York close give different values). Objectively definable once the boundary is fixed.
**Round numbers:** Pre-declared increments only, e.g. every $10, $25, $50, or $100. Declaring the increment after seeing where price turned is discretionary.

## 4. Hypotheses

- [Hypothesis] Stops rest beyond equal highs/lows, session extremes, and PDH/PDL, so penetration of those levels triggers clustered market orders and faster movement. Plausible by analogy to Osler’s currency findings (citation above), unproven for retail XAUUSD, and unmeasurable without order data.
- [Hypothesis] Price is “drawn” to liquidity pools. No public dataset shows such attraction for XAUUSD; apparent examples are selected after the fact.
- [Hypothesis] Premium/discount location improves entry quality. This is a testable claim only with a frozen range rule; Phase 1 makes no such test.
- [Hypothesis] A wick beyond a level followed by a close back inside (“sweep / stop hunt”) predicts reversal more often than continuation. Requires a frozen definition and out-of-sample counting; not established here.

## 5. Conflicting evidence

Round-number effects are not settled even where data exist. A 2026 analysis of six CME futures (including GC in its market list) reported round levels turned back *less* often than ordinary prices in five of six markets on first touches, while also finding approaches sometimes turned before reaching the level (https://ohlcv.io/posts/round-numbers/ , accessed 2026-12-27). That is a non-peer-reviewed source and should be weighted accordingly, but it conflicts with a simple “round numbers always hold” story and is consistent with Osler’s two-sided mechanism: take-profits at the level slow price, stops beyond it accelerate price once crossed (https://econpapers.repec.org/article/blajfinan/v_3a58_3ay_3a2003_3ai_3a5_3ap_3a1791-1819.htm , accessed 2026-12-27).

Likewise, BOS/CHoCH are descriptions of past swing sequence, not evidence of future direction. Any predictive claim needs separate testing, which is outside Phase 1.

## 6. Objectively definable vs. discretionary

| Concept | Objectively definable if frozen in advance | Discretionary / hindsight-prone if not |
|---|---|---|
| Swing high/low | Fractal k, timeframe, feed | Picking “major” vs “minor” swings by eye |
| Equal highs/lows | Tolerance, min. separation | “Roughly equal”, widening tolerance to fit |
| BOS / CHoCH | Close vs wick, which swing, timeframe | Relabelling sweep vs breakout after outcome |
| Dealing range | Bounding swings + replacement rule | Redrawing range to keep price in premium/discount |
| Premium/discount | Midpoint arithmetic on frozen range | Choosing range so current price fits bias |
| Session H/L | Session hours + timezone/DST rule | Shifting session windows |
| PDH/PDL, PWH/PWL | Day/week boundary + feed | Mixing broker/UTC/NY boundaries |
| Round numbers | Pre-declared increment | Choosing $10/$50/$100 after the turn |
| Stop pool / liquidity | Level location only | Size, existence, institutional intent — unobservable |

## 7. Hindsight and repainting risks

1. **Confirmation lag:** A k=2 fractal swing is only confirmed 2 bars later; charts drawn after the fact hide this lag.
2. **Repainting indicators:** Some structure/liquidity indicators redraw swings, ranges, or equal-high lines as new bars arrive, so a screenshot is not the signal available in real time. [Opinion — unverified for any specific indicator; check each tool’s logic.]
3. **Survivorship in examples:** Teaching charts show sweeps that reversed, not penetrations that continued.
4. **Parameter freedom:** Timeframe, k, tolerance, close-vs-wick, session hours, and range choice create many degrees of freedom; with enough combinations, some rule will appear to “work” on past data by chance. This is a general overfitting risk, not a measured result for XAUUSD. [Hypothesis]
5. **Feed dependence:** Equal highs on one broker may not be equal on another; a level “swept” on one feed may not print on another.

## 8. Phase 1 takeaways

Liquidity/structure language is useful as a *vocabulary for levels* only when each term is frozen operationally. The existence and size of stop pools in XAUUSD remain hypotheses; round-number clustering has real but adjacent-market evidence and conflicting futures evidence. No claim here supports an accuracy, expectancy, or drawdown target.

## Sources

- Osler (2003), Journal of Finance — https://econpapers.repec.org/article/blajfinan/v_3a58_3ay_3a2003_3ai_3a5_3ap_3a1791-1819.htm (accessed 2026-12-27)
- Zhang, limit-order clustering (SSRN) — https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4718961 (accessed 2026-12-27)
- Round numbers in CME futures (non-peer-reviewed, conflicting) — https://ohlcv.io/posts/round-numbers/ (accessed 2026-12-27)
- Spot vs futures / OTC gold structure — https://bullionlens.com/guides/spot-vs-futures/ (accessed 2026-12-27)
- Order flow in XAUUSD / OTC, no central exchange — https://dev.to/wahyudi_basri/what-is-order-flow-trading-in-gold-xauusd-4302 (accessed 2026-12-27)

## Disclaimer

Phase 1 research only, 2026-12-27. Not financial advice, not a trading strategy, and not a recommendation to trade XAUUSD or any instrument. Hypotheses above are unverified for XAUUSD unless a citation says otherwise.
