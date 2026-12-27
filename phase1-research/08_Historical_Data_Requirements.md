# 08 — Historical Data Requirements for XAUUSD Research

**Date:** 2026-12-27 · **Phase:** Phase 1 — research only. No live trades, no strategy, no backtesting, no Phase 2 execution.
**Disclaimer:** Research planning only; not financial advice. No claim about profitability, accuracy, or future performance.

## 1. Purpose

This specifies what XAUUSD (spot gold in US dollars) data a later Phase 2 would need, from which sources, and what validation must precede any use. Prices, spreads, and dataset pricing are not asserted unless cited; where access or pricing could not be verified, that is stated explicitly.

## 2. Timeframes

| Resolution | Advantages | Limitations |
|---|---|---|
| Tick | Preserves quote sequence, bid/ask at each update, spread widening around news/rollover, and intra-bar path (which extreme came first). Needed for realistic entry/exit pricing. | Largest storage/compute; feed-specific filtering; timestamp precision varies by source; easy to overfit noise. |
| M1 | Preserves most intraday structure; resample to all higher timeframes from one consistent base; manageable size. | Loses intra-minute sequence/spread path; stop vs target inside one bar cannot be ordered; spread usually one value per bar, if present. |
| M5 | Much smaller; still intraday; less microstructure noise. | Worse intra-bar ambiguity; spread/news spikes averaged away. |
| M15 | Compact; session/intraday structure studies. | No execution-cost realism; fewer bars per session. |
| H1 | Long histories usually available; cheap. | Bar-boundary dependence; negligible spread history. |
| H4 | Very compact; multi-day structure. | Highly sensitive to server-time offset and DST — different offsets make different bars. |
| D1 | Longest histories; macro/benchmark alignment. | "Day" is a convention (broker midnight vs New York close vs London fix); weekend gap compressed into one jump. |

**Recommendation (not execution):** acquire tick or M1 as the base layer and derive M5–D1 by documented resampling (timezone, bar-open vs bar-close timestamp, bid/ask/mid basis), rather than downloading each timeframe from possibly inconsistent sources.

## 3. Storage and compute

Illustrative arithmetic only [Hypothesis/illustrative, assuming ~250 trading days/year, ~23 trading hours/day; actual XAUUSD hours are broker-specific and unverified here]: M1 ≈345,000 bars/year, M5 ≈69,000, M15 ≈23,000, H1 ≈5,750, H4 ≈1,440, D1 ≈250. A decade of M1 is a few million rows — trivial in Parquet/CSV. Tick size is not fixed by the clock but by quote activity, so measure a sample month before committing to a multi-year download. Keep raw (immutable, checksummed), cleaned, and derived copies — roughly three copies. Compute is dominated by tick parsing/resampling, not bar analysis.

## 4. Bid/ask vs mid; spread history

Mid ((bid+ask)/2) suits charting/returns, but nobody trades at mid; mid-only evaluation understates costs. Minimum realism: buys priced at ask, sells at bid — so acquire bid and ask OHLC separately, or tick bid/ask to build them. Spread is not constant: it typically widens at rollover, around major releases, and in illiquid hours [Hypothesis — must be measured in the acquired data]. A fixed assumed spread flatters any method trading at those times. MT5 bars carry a `spread` field (points) in `MqlRates`; ticks carry bid/ask directly. Always record symbol digits/point size — spread in points is meaningless without it, and brokers differ [unverified per broker].

## 5. Timezone, server time, DST, gaps/weekends

1. **Store UTC**, plus original timestamp and source offset. Never naive local times.
2. **MT5 server time is broker-defined.** MetaQuotes' Python docs instruct creating datetimes in UTC because the terminal stores tick/bar-open times in UTC "without the shift" — i.e. the server clock reading treated as if UTC. The actual offset (often GMT+2, GMT+3 in summer [Hypothesis/unverified]) and its DST rule/dates must be documented per broker/server.
3. **DST** shifts session boundaries relative to UTC; session features (e.g. "London open") need a timezone-aware calendar, not a fixed UTC hour.
4. **Gaps/weekends:** XAUUSD typically halts weekends and briefly at daily rollover [Hypothesis; schedule broker-specific]. Missing bars in halts are correct; in active hours they are errors — validation needs an expected-trading-hours calendar. Preserve weekend gaps as jumps; never interpolate.
5. **Bar timestamp convention** (open vs close) must be recorded; mixing conventions shifts series by one bar and can manufacture look-ahead bias.

## 6. Data sources

**MT5 broker history.** Most relevant for execution realism (the feed that would fill orders), and most limited: depth, tick retention, filtering, and quality are broker/symbol-specific, with no MetaQuotes guarantee of tick depth on a given server [unverified for any specific broker]. Bars generally extend further back than ticks. Capture exact symbol name/suffix and specification (digits, contract size, hours) with the prices. MT5 has no MT4-style History Center workflow; the documented route is Market Watch → Symbols → Bars/Ticks → Request → Export (CSV), tick downloads warned large/slow.

**Dukascopy.** Wiki documents JForex `IHistory` (history bars/ticks/feeds) and a Historical Price Data export via an S3 bucket (`cfg-public-proper-wallaby`, eu-west-1, Requester Pays — downloader pays AWS costs), with `.bi5` LZMA-compressed binary tick files needing decoding and per-instrument price scaling. Third-party tools report XAUUSD tick/M1 from this feed, but XAUUSD presence, depth, and current terms in the official bucket were **not verified** — confirm by listing the bucket before planning around it. A different feed from any MT5 broker: an independent cross-check, not a substitute for broker prices.

**TrueFX.** Advertises historical top-of-book tick-by-tick data for "16+ major currency pairs", millisecond timestamps, free after registration, plus paid institutional streaming; FX and metals prices for the stream are sourced from Integral OCX. Whether XAUUSD is in the free historical archive could **not be verified** — it is described in currency-pair terms. Treat as a possible USD-pair cross-check unless XAUUSD history is confirmed after registration; do not plan the gold dataset around it.

**CME DataMine (GC futures).** CME's self-service historical platform: select dataset, create account, complete licence agreements, receive data; one-time custom orders and subscriptions, 50+ datasets / 5,000+ products, earliest dataset 1972. GC (COMEX gold futures) is related but different from spot XAUUSD — basis, expiry/roll, hours, contract size — and continuous series need an explicit roll method. Value: exchange-grade reference plus real volume. GC-specific pricing was **not verified**; do not extrapolate catalogue prices for other products — quote/licence check inside DataMine required.

**LBMA.** The LBMA Gold Price is the global benchmark for unallocated gold delivered in London, administered by ICE Benchmark Administration; commercial use needs an IBA licence. Historic benchmark tables moved from the public website to the Members' Portal from the week commencing 24 November 2025 (licence holders, or non-commercial/educational users who apply/self-certify); the most recent daily auction price is still published publicly next working day. A twice-daily auction benchmark, not a tradable feed: role is daily-level validation, subject to licence.

**FRED macro series.** Free context/regime series, e.g. DGS10 (10Y Treasury yield, daily), DFII10 (inflation-indexed equivalent, daily), DTWEXBGS (nominal broad dollar index, daily), CPIAUCSL (CPI, monthly), DFF/FEDFUNDS. Observation date ≠ release date, values are revised — align by **release timestamp** and consider ALFRED vintages for point-in-time correctness, or look-ahead bias is built in.

**Economic calendar history.** Required per event: release timestamp (UTC), name/country/currency, actual, forecast/consensus, previous and revised previous, unit, importance if used. No single official free source verified here; commercial APIs exist but depth, consensus provenance, and revision handling were **not verified**. Critical: point-in-time integrity — pre-release forecast, first-published actual, revisions kept separate.

## 7. Exporting from MT5 (verified routes)

1. **GUI:** Market Watch → right-click → Symbols → Bars/Ticks tab → symbol/timeframe → Request → Export CSV. File → Save exports current chart bars.
2. **MQL5:** `CopyTicks(symbol, array, flags, from_msc, count)` / `CopyTicksRange(...)` return `MqlTick` records (time, bid, ask, last, volume, time_msc, flags), oldest-to-newest; flags `COPY_TICKS_INFO` (bid/ask changes), `COPY_TICKS_TRADE` (last/volume), `COPY_TICKS_ALL`. Without `from`/`count`, at most the latest 2,000 ticks. Tick synchronisation from the server may need retries (official example checks `GetLastError()`).
3. **Python `MetaTrader5`:** `mt5.copy_ticks_range(symbol, date_from, date_to, flags)`, `copy_ticks_from`, `copy_rates_*` for bars; returns NumPy structured array (`time, bid, ask, last, volume, time_msc, flags, volume_real`) or `None` on failure. Talks to a locally running terminal (in practice Windows); create datetimes in UTC, remembering §5's server-clock caveat.

Export in chunks (e.g. monthly); record broker/server/symbol/specification/export date; hash raw files.

## 8. Cleaning and validation

Written data-quality report required before Phase 2 use:

- **Completeness:** expected vs actual bars per session (trading-hours calendar); list missing intervals; halts/weekends vs holes.
- **Duplicates/order:** duplicate timestamps/ticks, non-monotonic time; pre-defined deduplication.
- **OHLC sanity:** high ≥ max(open,close) ≥ min(open,close) ≥ low; zero/negative prices; ask < bid; zero/negative spread.
- **Spread outliers:** distribution by hour/session; distinguish errors from genuine rollover/news widening — flag, don't silently delete.
- **Price jumps:** large returns checked against calendar and a second source; bad-tick keep/remove decisions logged.
- **Timezone alignment:** verify offset by matching a known release timestamp across sources; re-verify around DST.
- **Rollover:** confirm daily halt times, spread behaviour, first-bar-after-break timestamping.
- **Cross-source reconciliation:** daily OHLC vs LBMA (allowing basis/cutoff differences) and GC if acquired; unexplained divergence blocks use.
- **No silent repair:** interpolation/filling/outlier removal only under pre-stated rules, counts reported; raw untouched.

## 9. Survivorship and broker-feed bias

No equity-style survivorship, but two analogues: **broker-feed bias** — one broker's liquidity, filtering, markup, and retention; results may not transfer, and feed/specification changes break continuity. **Source/period selection bias** — choosing source, period, or symbol variant after seeing favourable results is data snooping. Mitigations: fix source/period in advance, lock an out-of-sample segment, cross-check findings on an independent feed (Dukascopy and/or CME GC).

## 10. Recommended Phase 2 dataset spec (recommendation only)

- **Primary:** one named MT5 broker/server, exact XAUUSD symbol, tick if depth permits else M1 bid/ask; M5/M15/H1/H4/D1 derived by documented UTC resampling.
- **Fields:** timestamp (UTC; ms for ticks), bid, ask, last/volume if genuinely present, spread, tick volume (bars), plus specification snapshot (digits, point, contract size, hours, server offset/DST rule).
- **Cross-check:** Dukascopy XAUUSD (if verified) and/or CME GC; LBMA daily subject to licence.
- **Context:** FRED DGS10, DFII10, DTWEXBGS (daily), CPIAUCSL (release-aligned); calendar with actual/forecast/previous + release timestamps.
- **Period:** as long as quality permits, spanning multiple volatility regimes; start set by verified depth, not by inspecting results.
- **Splits:** chronological only — e.g. ~60% development, ~20% validation, ~20% locked out-of-sample, boundaries fixed before analysis, out-of-sample untouched until one final evaluation [Hypothesis — planning convention, finalise in Phase 2 design]. Never shuffle time series.
- **Governance:** raw/clean/derived separation, checksums, §8 report, data dictionary of §5 conventions.

## 11. Facts / Evidence / Hypotheses

**Facts (cited):** `CopyTicks`/`CopyTicksRange` semantics, flags, 2,000-tick default; Python `copy_ticks_range` fields and UTC guidance (MetaQuotes). Dukascopy `IHistory` and S3/`.bi5` export (Dukascopy wiki). TrueFX historical archive as 16+ major currency pairs, millisecond top-of-book (TrueFX). DataMine self-service + licence workflow, catalogue scale (CME). LBMA benchmark/IBA licensing and November 2025 portal move (LBMA). FRED identities/frequencies for DGS10, DFII10, DTWEXBGS (FRED).

**Evidence (indirect):** third-party tools report Dukascopy XAUUSD downloads; TrueFX metals appear in streaming description. Both need primary confirmation for historical archives.

**Hypotheses / unverified:** broker server offsets/DST practice; spread-widening magnitudes; §3 trading-hours assumptions; §10 split proportions; XAUUSD availability/depth in Dukascopy's bucket and TrueFX's archive; GC DataMine pricing; calendar vendor depth/pricing; any specific broker's tick depth/quality.

## 12. Sources (accessed 2026-12-27)

- MetaQuotes, MQL5 Reference — CopyTicks: https://www.mql5.com/en/docs/series/copyticks
- MetaQuotes, Python Integration — copy_ticks_range: https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py
- Dukascopy Wiki — Historical Price Data: https://wiki.dukascopy.com/en/development/data-export
- Dukascopy Wiki — Overview Historical Data: https://wiki.dukascopy.com/en/development/strategy-api/historical-data/overview-historical-data
- TrueFX: https://www.truefx.com
- CME Group — DataMine: http://www.cmegroup.com/datamine.html
- LBMA — Benchmark Prices Data Tables Are Moving: https://www.lbma.org.uk/articles/lbma-benchmark-prices-data-tables-are-moving
- FRED — DGS10/DTWEXBGS: https://fred.stlouisfed.org/graph?id=DGS10%2CDTWEXBGS

**Disclaimer:** Research planning only; not financial advice. No strategy, backtest, or live trading is proposed or implied.
