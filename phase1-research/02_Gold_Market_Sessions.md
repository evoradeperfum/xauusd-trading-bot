# 02 — Gold Market Sessions

**Date:** 2026-12-27 | **Phase:** 1 — Research only | **Status:** Educational research, not financial advice. No live trades, no strategy, no backtesting in this phase.

> **Disclaimer:** This document is educational research only and is not financial advice. Leveraged gold CFDs / rolling-spot products are complex, high-risk products with a high risk of rapid loss. Session times below are conventions to verify against your broker, exchange and data provider — they are not a promise of liquidity or movement at any hour.

## 1. Why sessions matter for gold

Gold trades in a near-continuous global OTC/futures complex rather than on one exchange with one open and close (see Document 01). Wholesale activity is concentrated in London OTC and on exchanges such as COMEX: WGC reported November 2026 average daily volumes of US$223bn OTC (LBMA OTC US$197bn/day) and US$210bn exchange-traded, with COMEX activity a major driver of the exchange increase [1]. Where the active desks are, and whether US macro data is being released, plausibly affects liquidity, spreads and volatility — but the size of any session effect for a retail feed is a measurement question, not a fact to assert in Phase 1.

## 2. The three conventional sessions

Session boundaries are practitioner conventions, not official gold-market sessions. There is no official "Asian session open" for spot gold comparable to an equity exchange bell. The windows below are therefore labelled as conventions.

- **Asian session** — [Opinion / practitioner claim — unverified] Conventionally the Tokyo/Singapore/Hong Kong/Shanghai business day, roughly 00:00–09:00 UTC depending on the source. Shanghai futures/spot activity is part of exchange-traded gold volume (WGC noted a 76% surge at the Shanghai Futures Exchange in November 2026) [1], which is evidence Asia is not inactive, but it does not quantify retail XAUUSD volatility by hour.
- **London session** — [Opinion / practitioner claim — unverified] Conventionally roughly 08:00–17:00 London time. London is the centre of loco London OTC spot and hosts the LBMA Gold Price auctions (Section 4). That institutional role is sourced [2][3]; any claim that London hours produce a specific share of the daily range is not sourced here and must be measured.
- **New York session** — [Opinion / practitioner claim — unverified] Conventionally roughly 13:00–22:00 UTC / 08:00–17:00 Eastern, overlapping COMEX's most active period and US data releases. COMEX GC itself trades almost around the clock on CME Globex, Sunday–Friday 6:00 p.m.–5:00 p.m. ET with a one-hour daily break [4], so "New York session" describes desk/data activity, not futures availability.

**Overlaps**

- [Hypothesis] London–New York overlap (early afternoon London / morning New York) is widely claimed by practitioners to be the most liquid and volatile window, and Asian–London overlap the next most active. This is plausible given London OTC + COMEX + US data coinciding, and consistent with the geographic concentration of wholesale volume [1], but no hourly volatility or spread share was verified from a primary source in this phase. Treat as a Phase 2 hypothesis: measure range, realised volatility, spread and slippage by hour on defined data before using it.
- [Hypothesis] Late New York / early Asian hours and the daily futures break / broker rollover window are claimed to have thinner liquidity and wider spreads. Again: measure, do not assume. The CME daily break timing itself is sourced [4]; retail broker rollover times vary by broker and must be read from broker terms.

## 3. Liquidity and volume pattern — what is and is not known

**Facts / Evidence**

- Wholesale gold liquidity is deep in aggregate but segmented: OTC, exchange-traded and ETF segments are reported separately by WGC, with ETFs a small share of daily value traded (US$7.8bn/day in November 2026 versus US$223bn OTC and US$210bn exchange-traded) [1].
- LBMA clearing (net loco London transfers) averages more than 20 million ounces of gold cleared daily [3]. This is net settlement, not gross turnover and not an intraday pattern.
- Liquidity can deteriorate or be overwhelmed in stress even as volume rises: in November 2026 WGC described broad de-leveraging selling hitting gold ETFs [1]. High volume ≠ tight spreads or orderly prices.

**Not verified — flagged for Phase 2 measurement**

- Percentage of daily range / volume / volatility occurring in each session or overlap.
- Typical or median retail spread by hour, and spread widening around releases, for any named broker.
- Whether session highs/lows, "London breakout", "Asian range" or similar practitioner patterns have any statistical edge. [Opinion / practitioner claim — unverified] All such pattern claims are hypotheses until tested out-of-sample with costs; Phase 1 makes no claim about them.
- Any broker/guru table of session volatility shares. None is reproduced here as fact.

## 4. LBMA Gold Price auctions (AM / PM)

**Facts / Evidence** [2]

- IBA operates electronic auctions for spot, unallocated loco London gold at **10:30 and 15:00 London time**, published as LBMA Gold Price AM and PM; they are the global benchmark prices for unallocated gold delivered in London, used as reference prices by producers, banks, central banks, fabricators, jewellers and investors.
- Auctions run in 30-second rounds: IBA publishes a price, participants enter/change/cancel buy/sell quantities, and the auction ends when the buy–sell imbalance is within the threshold (normally 10,000 oz for gold); otherwise the price adjusts and a new round begins. Participants have 30 minutes before the start ("Round zero") to queue orders. Price formation is in US dollars; settlement is against US dollars only.
- Because the benchmark derives from the final round, there is no fixed publication time — 10:30 / 15:00 are expected start times. The PM auction (15:00 London) falls inside the London–New York overlap, which is one reason that window concentrates benchmark-related flow. [Inference; magnitude to be measured.]

**Implication, carefully stated:** [Hypothesis] Auction windows may see benchmark-related hedging/flow that affects short-term price and spreads on retail feeds. Phase 1 does not assert a directional or volatility effect size; Phase 2 should test returns/volatility/spread in windows around 10:30 and 15:00 London versus matched control windows.

## 5. COMEX hours and the daily break

CME's GC fact card states CME Globex / ClearPort hours Sunday–Friday 6:00 p.m.–5:00 p.m. ET (5:00 p.m.–4:00 p.m. CT) with an hour break each day beginning 5:00 p.m. ET (4:00 p.m. CT); contract size 100 oz, $0.10/oz minimum fluctuation, physical settlement [4]. Note the fact card is ©2019 — re-verify current hours, holiday schedules and settlement windows on CME's live pages before any Phase 2 data work, as exchange hours and holiday calendars change.

Retail brokers set their own XAUUSD trading hours, daily break and weekend close, often aligned loosely to futures/spot liquidity but not identical to CME. Weekend gaps: [Opinion / practitioner claim — unverified in magnitude] because retail trading pauses over the weekend while news continues, Monday opens can gap from Friday closes; stops do not protect against the gap itself. Measure gap distribution on the actual feed.

## 6. Timezone and daylight-saving pitfalls for research/backtesting

These are methodological facts about clocks, stated generically; specific transition dates must be taken from official timezone data for the years studied.

- London, New York and the broker server may each observe daylight saving on different dates, and Asia generally does not. For a few weeks each spring/autumn the London–New York offset differs from its usual value, so a fixed UTC session definition silently shifts relative to local sessions and to data releases. [General timezone mechanics; verify with IANA tz database for the sample.]
- US releases are scheduled in Eastern Time (e.g., BLS Employment Situation and CPI at 08:30 ET [5][6]) and LBMA auctions in London time [2]. A dataset timestamped in broker server time (often, but not always, a fixed offset or a DST-following zone) must be converted with a DST-aware timezone library, never a fixed offset, or event windows will be misaligned for part of the sample.
- Common failure modes to guard against in Phase 2: (1) defining sessions in UTC year-round while intending local sessions; (2) merging data from two brokers/exchanges with different server zones; (3) daily candles that start at different hours (e.g., 00:00 server vs 17:00 ET) producing different daily highs/lows and indicator values; (4) ignoring exchange/broker holidays (London, US, China) that thin liquidity; (5) look-ahead from using a session high/low before the session has ended.
- Minimum Phase 2 protocol: store all timestamps in UTC, record the source timezone and DST rules, define sessions in local time with explicit conversion, state the daily-candle boundary, and publish the holiday calendar used. Without this, session statistics are not reproducible.

## 7. Conflicting evidence / open questions

- Practitioner lore says Asia is "quiet/range-bound" and London/New York "trending." Shanghai exchange activity [1] and Asian physical demand (Document 03) argue against dismissing Asia, and no hourly statistics were verified here. Both characterisations remain [Hypothesis] until measured by regime, not just on average — averages can hide that a session is quiet most days and violent on data/geopolitical days.
- Benchmark auctions concentrate flow at known times, but whether that creates tradable predictability after spread/slippage is unproven and, if anything, known-time flow is exactly where spreads and slippage must be measured most carefully.

## Sources

All accessed 2026-12-27.

1. World Gold Council, "November outflows end buying streak," 8 December 2026. https://www.gold.org/goldhub/research/gold-etfs-holdings-and-flows/2026/12 — volumes by segment (OTC/LBMA/COMEX/Shanghai/ETF), de-leveraging.
2. ICE Benchmark Administration, "LBMA Gold and Silver Price." https://api1.ice.com/iba/lbma-gold-silver-price — 10:30/15:00 London auctions, rounds, imbalance threshold, benchmark definition.
3. LBMA, "Clearing Data." https://www.lbma.org.uk/prices-and-data/clearing-data — loco London net clearing, >20m oz/day average.
4. CME Group, "Gold Futures and Options" fact card (©2019). https://www.cmegroup.com/trading/metals/files/fact-card-gold-futures-options.pdf — GC hours/break, 100 oz, $0.10 tick. Re-verify live before use.
5. U.S. Bureau of Labor Statistics, "Schedule of Releases for the Employment Situation." https://www.bls.gov/schedule/news_release/empsit.htm — 08:30 ET releases.
6. U.S. Bureau of Labor Statistics, "Schedule of Selected Releases for December 2026" (last modified 7 Dec 2026). https://www.bls.gov/schedule/2026/12_sched.htm — CPI/Employment Situation 08:30 ET; all times Eastern.

*Educational research only — not financial advice. Leveraged gold CFDs carry a high risk of loss.*
