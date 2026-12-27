# 06 — Volume and Order Flow (XAUUSD)

**Date:** 2026-12-27  
**Phase:** Phase 1 research only — no live trades, no strategy, no backtesting, no Phase 2  
**Status:** Research only, not financial advice

> Every important claim below carries a citation URL with access date 2026-12-27, or is labelled [Hypothesis] / [Opinion — unverified]. No statistics are invented.

## 1. The core problem: XAUUSD has no single “true volume”

Spot gold (XAUUSD at a retail broker) trades over-the-counter (OTC) between counterparties, not on one central exchange with a consolidated tape; a retail broker therefore sees only its own quote flow, not global traded ounces (https://dev.to/wahyudi_basri/what-is-order-flow-trading-in-gold-xauusd-4302 , accessed 2026-12-27; https://bullionlens.com/guides/spot-vs-futures/ , accessed 2026-12-27). By contrast, COMEX Gold futures (GC) trade on CME Globex, are 100 troy ounces per contract, quoted in USD per troy ounce with a $0.10 minimum fluctuation, and CME publishes exchange volume/open interest for them (https://www.cmegroup.com/trading/metals/files/fact-card-gold-futures-options.pdf , accessed 2026-12-27).

So three different things are all casually called “volume”:

| Measure | What it actually counts | Available for retail XAUUSD? |
|---|---|---|
| True traded volume (spot) | Ounces/contracts actually transacted across the OTC market | No consolidated public figure per bar |
| Futures volume (GC) | Contracts traded on COMEX in a period | Yes, from CME / data vendors, for GC — not for your CFD |
| Tick volume (MT5) | Number of quote/price updates in a bar on that broker feed | Yes — this is what most MT5 XAUUSD charts show |

## 2. Facts / Evidence

### 2.1 What MT5 actually provides

MT5 bar data (MqlRates) contains separate `tick_volume` and `real_volume` fields: tick volume is the count of price/quote updates received during the bar, while real volume is traded quantity only where the feed supplies it (https://www.mql5.com/en/blogs/post/774938 , accessed 2026-12-27). On forex/CFD symbols, real volume is typically zero/absent and the Volumes indicator shows tick volume; a practical check is comparing Tick vs Real on completed bars — varying tick counts with real volume at zero means tick-only data (https://www.mql5.com/en/blogs/post/774938 , accessed 2026-12-27).

Tick volume is therefore a proxy for *quote activity on that feed*: active periods tend to produce more updates than quiet ones (https://www.mql5.com/en/blogs/post/774938 , accessed 2026-12-27). It does not show lots traded, direction of aggression, or who traded. Ten small updates count as 10; one large jump counts as 1. [Illustrative arithmetic, not a market statistic.]

Comparisons are only like-for-like within one broker/feed and symbol; tick counts differ across brokers because quote streams and filtering differ. [Opinion — unverified in magnitude; follows from OTC feed structure cited above.]

### 2.2 COMEX GC and the CFTC COT report

GC is the exchange-traded reference most order-flow/volume-profile work on “gold” actually uses, because it has a central order book, time-and-sales, and depth. CME’s fact card describes GC (100 oz), E-mini (50 oz) and E-micro (10 oz) contracts and states they trade a combined average daily volume of more than 300,000 contracts — a figure from that fact card, not a live reading for 2026-12-27 (https://www.cmegroup.com/trading/metals/files/fact-card-gold-futures-options.pdf , accessed 2026-12-27).

The CFTC Commitments of Traders (COT) report is a breakdown of open interest by trader category for markets where 20 or more traders hold positions at/above CFTC reporting levels; historically it showed Tuesday positions released Friday 15:30 ET (https://www.cftc.gov/MarketReports/CommitmentsofTraders/AbouttheCOTReports/index.htm , accessed 2026-12-27). From 16 December 2026, CFTC moved to semiweekly publication: Monday data on Wednesday and Wednesday data on Friday, both 15:30 ET, reducing latency from three days to two, applying to all COT reports including metals (https://www.cftc.gov/PressRoom/PressReleases/9336-26 , accessed 2026-12-27).

For gold, the relevant cut is the Disaggregated report (physical commodities: producer/merchant/processor/user, swap dealers, managed money, other reportables) alongside the Legacy commercial/non-commercial view. [Category names as summarised in secondary guides; verify against the CFTC page above before any use.] COT is positioning at a snapshot date, published days later — by construction it cannot time an intraday entry, and positions may have changed before release. Using the *publication* date, not the snapshot date, is essential in any later research to avoid look-ahead bias. [Opinion — unverified as to predictive value; lag itself is factual per CFTC citation.]

### 2.3 Volume profile: POC, VAH, VAL

A volume profile sums volume traded at each price over a chosen range; the Point of Control (POC) is the price row with the most volume, and the Value Area is the band around the POC containing conventionally ~70% of volume, with Value Area High (VAH) and Value Area Low (VAL) as its edges; 70% is a convention near one standard deviation (~68%), not a market law (https://www.edolab.io/academy/level-4/volume-profile , accessed 2026-12-27; https://www.mql5.com/en/blogs/post/774932 , accessed 2026-12-27).

**Applicability to XAUUSD:** The definition requires volume *by price*. With GC trade data, that is real executed volume. With MT5 CFD bars, indicators typically spread each bar’s tick volume evenly across the price rows its high–low range touches — an allocation assumption described in MT5 profile guides (https://www.mql5.com/en/blogs/post/774932 , accessed 2026-12-27). The resulting POC/VAH/VAL are then a profile of quote activity smeared across bar ranges, not of ounces traded at each price. Calling it “where institutions traded” is [Hypothesis], not measurement. Row size (bin width), range/session choice, and allocation rule also move the POC; all must be frozen before any claim is testable.

### 2.4 Order flow, DOM, footprint, delta, absorption

- **DOM / Depth of Market:** On exchange instruments, MT5 DOM can show real order volumes from participants; on OTC/forex/CFD symbols it may show the provider’s own quotes by size, or, if no volumes are supplied, price levels built from bid/ask as an order ladder (https://www.claritytraders.com/blog/mt5-depth-of-market-prop-firm , accessed 2026-12-27, summarising MetaTrader 5 help; secondary source). A retail XAUUSD DOM is therefore not the COMEX order book and not a global book.
- **Footprint / delta:** A footprint chart splits volume at each price into buy-aggressor vs sell-aggressor trades; delta is buy minus sell aggressive volume. This requires trade-by-trade data with aggressor classification (or a stated inference rule from bid/ask at trade time). MT5 CFD tick data — quote updates, often without a genuine “last trade” or size — does not supply this. Inferring delta from candle direction × tick volume is a modelling assumption, not order flow. [Opinion — unverified for any specific indicator.]
- **Absorption:** The claim that large passive orders absorbed aggressive flow at a level requires, at minimum, executed volume, aggressor side, and ideally depth changes at that price. On tick-volume data, “absorption” is usually inferred from price not moving despite many ticks — equally consistent with quote flicker or spread widening. [Hypothesis]

## 3. Hypotheses

- [Hypothesis] Tick-volume spikes confirm breakouts / reversals in XAUUSD. Tick volume measures activity, not direction or size; any confirmation claim needs frozen, out-of-sample testing (outside Phase 1).
- [Hypothesis] GC volume profile levels (POC/VAH/VAL) act as support/resistance for spot XAUUSD because futures and spot are arbitraged closely. Price linkage is plausible; level-by-level predictive value is unproven here, and GC–spot basis/roll differences must be handled.
- [Hypothesis] COT managed-money extremes predict gold reversals. COT is lagged positioning; predictive claims in retail literature are not verified in this document.
- [Hypothesis] Delta divergence / absorption signals exhaustion. Unverifiable on retail CFD data for the reasons above; testable only with genuine GC trade/depth data.

## 4. Conflicting evidence / limitations

Tick volume is not useless: within one feed it distinguishes quiet from active periods and sessions (https://www.mql5.com/en/blogs/post/774938 , accessed 2026-12-27). The conflict is between that modest use and stronger claims (institutional buying, absorption, true POC) that the data cannot support. Similarly, COT is official and free, but lagged and aggregated; GC volume is real, but it is futures volume in specific contract months, with rolls and expiry effects, not spot CFD flow.

## 5. What data would actually be needed, and cost/access reality

For genuine gold order flow / volume profile research, the minimum dataset is CME GC (front/active month, with roll rule stated): time-and-sales (price, size, time), best bid/offer, and ideally market depth / market-by-order, plus a documented aggressor-classification rule. CME sells historical data via DataMine under licence; catalogue examples accessed 2026-12-27 show this is a paid product with per-dataset pricing — e.g. 1-Ounce Gold Market-by-Order complete history listed at $34,155 with annual subscription $8,502 (https://datamine.new.cmegroup.com/catalog/dataset/b686f690374b62a48e72e44a6d0bd776 , accessed 2026-12-27), and Market Depth for the same product listed at $18,558 complete history / $4,257 annual (https://datamine.new.cmegroup.com/catalog/dataset/043322724031b42b15eab2730ebf59d9 , accessed 2026-12-27). These are examples for 1OZ datasets, **not** GC quotes; GC pricing must be checked in the DataMine catalogue directly and will vary by data type (EOD, time-and-sales, BBO, depth, MBO), history length, and licence. Third-party vendors and broker futures feeds are alternatives, each with exchange fees and redistribution limits. [Opinion — unverified as to which route is cheapest.]

Practical Phase 1 conclusion: free retail MT5 data supports price-structure research and tick-activity description. It does not support true volume profile, footprint, delta, absorption, or DOM claims for XAUUSD. Those require paid CME-grade data and a separate data budget/licence decision before any Phase 2 design.

## Sources

- CME Gold futures fact card (GC specs) — https://www.cmegroup.com/trading/metals/files/fact-card-gold-futures-options.pdf (accessed 2026-12-27)
- CFTC, About the COT Reports — https://www.cftc.gov/MarketReports/CommitmentsofTraders/AbouttheCOTReports/index.htm (accessed 2026-12-27)
- CFTC semiweekly COT launch, 16 Dec 2026 — https://www.cftc.gov/PressRoom/PressReleases/9336-26 (accessed 2026-12-27)
- MT5 tick volume vs real volume — https://www.mql5.com/en/blogs/post/774938 (accessed 2026-12-27)
- MT5 volume profile POC/VAH/VAL — https://www.mql5.com/en/blogs/post/774932 (accessed 2026-12-27)
- Volume profile definitions — https://www.edolab.io/academy/level-4/volume-profile (accessed 2026-12-27)
- MT5 DOM, exchange vs OTC (secondary, summarising MT5 help) — https://www.claritytraders.com/blog/mt5-depth-of-market-prop-firm (accessed 2026-12-27)
- Spot OTC structure — https://bullionlens.com/guides/spot-vs-futures/ (accessed 2026-12-27); https://dev.to/wahyudi_basri/what-is-order-flow-trading-in-gold-xauusd-4302 (accessed 2026-12-27)
- CME DataMine catalogue examples (1OZ MBO / depth pricing) — https://datamine.new.cmegroup.com/catalog/dataset/b686f690374b62a48e72e44a6d0bd776 and https://datamine.new.cmegroup.com/catalog/dataset/043322724031b42b15eab2730ebf59d9 (accessed 2026-12-27)

## Disclaimer

Phase 1 research only, 2026-12-27. Not financial advice, not a trading strategy, and not a recommendation to trade XAUUSD, GC, or any instrument. Pricing examples are catalogue listings accessed on the date shown and may change.
