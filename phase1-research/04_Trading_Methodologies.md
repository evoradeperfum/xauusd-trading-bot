# 04 — Trading Methodologies for XAUUSD: Evidence, Testability, and Objective Definitions

**Date:** 2026-12-27  
**Phase:** Phase 1 — Research only. No live trades, no strategy, no backtesting, no Phase 2.  
**Access date for all web sources:** 2026-12-27, unless a publication date is given.

> **Disclaimer:** This document is research and education only, not financial advice, not a recommendation to trade gold (XAUUSD), CFDs, futures, or any instrument. Trading leveraged gold can lose more than a planned stop if spreads widen or price gaps. Past performance in cited studies does not guarantee future results. No methodology below is endorsed as profitable for a retail XAUUSD trader.

## How to read this document

**Facts / Evidence** = statements supported by a cited source. **Hypotheses** = plausible mechanisms not yet proven for retail XAUUSD, labelled `[Hypothesis]`. **Opinion / practitioner claim — unverified** = claims commonly taught in courses/social media without credible testing, labelled as such. **Conflicting evidence** is flagged explicitly.

A central distinction runs through all 12 sections: a *phenomenon* can be real (e.g., stop orders cluster; volatility clusters; past 12-month futures returns predicted next-month returns in a sample) without a *retail trading rule* built on it being profitable after spread, commission, slippage, swap/financing, and data-snooping correction. Park and Irwin's survey of 95 modern technical-analysis studies found 56 positive, 20 negative, 19 mixed, but warned most were subject to data snooping, ex-post rule selection, and difficulties estimating risk and transaction costs (Park & Irwin, *Journal of Economic Surveys*, 2007; https://econpapers.repec.org/article/blajecsur/v_3a21_3ay_3a2007_3ai_3a4_3ap_3a786-826.htm , accessed 2026-12-27).

**XAUUSD data reality that affects several methods:** Retail XAUUSD is usually an over-the-counter CFD/spot quote from a broker, not a central exchange tape. Spot forex/CFD charts in MetaTrader typically show *tick volume* — a count of quote updates on that broker's feed — not lots traded; two brokers can show materially different tick counts for the same bar (https://thepipreport.com/forex/learn/volume-in-forex-tick-volume ; https://www.mql5.com/en/blogs/post/774938 , both accessed 2026-12-27). By contrast, COMEX gold futures (GC) on CME Group publish exchange volume and open interest (CME Group, Gold Futures Volume & Open Interest, https://www.cmegroup.com/markets/metals/precious/gold/volume?videoId=6388493134112 , accessed 2026-12-27). Any volume/order-flow claim for retail XAUUSD must state which of these it uses. Using COMEX as a proxy for a CFD is a `[Hypothesis]` requiring basis/roll/timezone alignment testing, not an identity.

---

## 1. Smart Money Concepts (SMC)

**Core concepts:** Order blocks (last opposite candle before a strong impulse breaking structure), fair value gaps / imbalances (FVG), break of structure (BOS), change of character (CHoCH), liquidity pools above equal highs / below equal lows, premium/discount zones, mitigation, inducement. As commonly taught, an order block is “the last opposite-colored candle before a strong move that breaks structure, treated as a zone where price reacts on return,” and a bullish FVG is a three-candle pattern where candle 1's high is below candle 3's low (https://thortradecopier.com/blog/does-ict-smart-money-concepts-work , 2026-09-25, accessed 2026-12-27).

**How it claims to work:** `[Opinion / practitioner claim — unverified]` Large institutions supposedly leave footprints, sweep retail stops for liquidity, then move price to an order block/FVG where they defend/add, so retail traders should enter there.

**Strengths:** Vocabulary for swings/displacement/retracements; some components (FVG) are mechanically definable.

**Weaknesses:** No official rulebook; definitions vary by teacher (which candle, wick vs body, how strong is “displacement,” valid until mitigated how many times, which timeframe is authoritative). This creates severe hindsight bias: after the move, almost any prior candle can be labelled the order block, and failed zones are reclassified as “mitigated/invalid/inducement.” Heavy subjectivity in swing selection.

**When it performs well / fails:** `[Hypothesis]` If it has any value, it would be as a structured retracement-entry language in trending, liquid sessions — but that is unproven. It predictably fails as an *explanation* when every outcome (reversal, continuation, deeper sweep) is post-hoc consistent with the story, i.e. it is unfalsifiable as usually taught.

**Objective conversion (precise):** Example only, to show testability, not a recommendation: Swing high = high > highs of 2 bars each side, confirmed only 2 bars later (no lookahead). BOS = close above last confirmed swing high by ≥0.1×ATR(14). Bullish order block = last down-close candle before that BOS candle sequence, zone = [low, high] of that candle; valid for first return within 50 bars; entry/stop/target, spread, and invalidation (close through zone) pre-registered. Bullish FVG = low[t] > high[t-2]; zone = [high[t-2], low[t]]; “fill” = trade into zone; compare fill rate and post-fill returns vs random levels at same distance. One secondary source reports a random-walk simulation where 83.4% of bullish FVGs were revisited within 20 bars vs 83.5% of random levels at same distance — i.e. fill alone is base-rate, not edge (https://thortradecopier.com/blog/does-ict-smart-money-concepts-work , accessed 2026-12-27). That simulation is not peer-reviewed; replicate it.

**Reliable historical data?** Price OHLC from a named broker / COMEX GC is testable; “institutional orders” are not in retail data. Tick data must be broker-specific and timestamped.

**Evidence status:** **No credible peer-reviewed evidence for SMC as a trading system.** Searches reported in 2026 found no peer-reviewed test of order blocks/FVG/liquidity sweeps as defined; only unreviewed preprints (https://orderblock.net/blog/do-order-blocks-smart-money-concepts-work , 2026-12-17; https://thortradecopier.com/blog/does-ict-smart-money-concepts-work , both accessed 2026-12-27). A 2026 SSRN preprint (not peer-reviewed) coding six ICT/SMC rules on EURUSD/GBPUSD/AUDUSD/USDJPY intraday reported “no evidence that ICT/SMC concepts work as literally taught,” with sweeps predicting continuation rather than textbook reversal in its tests (Mahadzva, SSRN, posted 2026-09-14; https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7430998 , accessed 2026-12-27). Treat as preliminary/conflicting.

## 2. ICT (Inner Circle Trader)

**Core concepts:** Largely overlapping SMC vocabulary plus kill zones (session time windows), power of three / accumulation–manipulation–distribution (AMD), silver bullet, optimal trade entry (Fibonacci retracement zone), market maker models, IPDA, judas swing. ICT/SMC are described in secondary reviews as one vocabulary largely renaming older supply/demand, gap, and session ideas (https://thortradecopier.com/blog/does-ict-smart-money-concepts-work , accessed 2026-12-27).

**How it claims to work:** `[Opinion / practitioner claim — unverified]` Price is algorithmically delivered to seek liquidity at specific times; manipulation opposite the intended move traps retail before distribution.

**Strengths:** Session timing: intraday volatility seasonality is replicated in FX generally `[Hypothesis: XAUUSD magnitude must be measured]`; AMD/order-block/Fibonacci claims lack rigorous support (https://indicatoredge.io/smart-money-research , accessed 2026-12-27).

**Weaknesses:** Even more degrees of freedom than SMC: multiple kill zones, models, and timeframes allow cherry-picking; unfalsifiable narrative (manipulation can be any first move). Fibonacci levels are arbitrary unless pre-registered and tested against neighbouring ratios.

**When performs well / fails:** `[Hypothesis]` Time-of-day filters might reduce trading in illiquid, wide-spread hours. Fails when narrative replaces measurement, especially around news where spread/slippage dominate.

**Objective conversion:** Kill zone = fixed UTC window (state DST rule); AMD = pre-registered rule, e.g. Asian range = high/low 00:00–07:00 UTC, manipulation = sweep of one side by ≥X ATR then close back inside within N bars, distribution target = opposite side; OTE = entry only if retracement reaches 62–79% of a defined impulse leg (swing rules as §1). Test each component separately and combined; count trials.

**Data:** OHLC/tick with accurate timezone/DST; economic calendar for news exclusion if claimed.

**Evidence status:** **Practitioner-only / no peer-reviewed validation** as a system (same sources as §1). Do not confuse evidence for session volatility or stop clustering with evidence for ICT entries.

## 3. Market Structure & Price Action

**Core concepts:** Higher highs/higher lows (uptrend), lower highs/lower lows, range, breakout, retest, candlestick patterns (engulfing, pin bar), chart patterns (head-and-shoulders, double top/bottom).

**How it works:** Describes trend/range state from swing sequence; entries on breakout/retest or reversal candle at a level.

**Strengths:** Intuitive; swing structure can be coded.

**Weaknesses:** Swing definition is parameter-dependent; candlestick names invite pattern pareidolia; patterns are common in random data. Lo, Mamaysky & Wang (2000, *Journal of Finance*) used kernel-regression pattern detection on U.S. stocks 1962–1996 and found several patterns provided incremental information, but warned informativeness does not guarantee profitable trading after costs (summarised https://orderblock.net/blog/trendline-break-coinbase-premium-evidence , 2026-10-08, accessed 2026-12-27).

**When performs well / fails:** `[Hypothesis]` Structure filters may help avoid counter-trend trades in persistent trends; fails in ranges (whipsaw breakouts) and when lagging swing confirmation misses the move.

**Objective conversion:** Fractal swing k=2 or 5 (state k); trend state = last two confirmed HH/HL vs LH/LL; breakout = close beyond swing by buffer b×ATR; pin bar = lower wick ≥2× body and close in top third, etc. Every pattern needs exact OHLC inequalities, holding period, and cost model.

**Data:** Yes — OHLC is sufficient; broker vs COMEX differences must be documented.

**Evidence status:** **Mixed peer-reviewed for information content; weak for net profitability.** Park & Irwin (2007) caution applies. No credible evidence that discretionary price-action reading, as taught, yields a specific win rate.

## 4. Support / Resistance (S/R)

**Core concepts:** Horizontal levels/zones where price previously stalled/reversed; round numbers; prior day/week high/low; trendlines; role reversal (support becomes resistance).

**How it works:** `[Hypothesis with partial mechanism]` Orders cluster at obvious prices: Osler (2003, *Journal of Finance* 58(5), 1791–1819) documented clustering in ~9,655 stop-loss/take-profit orders at a large FX dealer (1999–2000): take-profit orders clustered at round numbers (could stall trends), stop-loss orders clustered just beyond round numbers (could accelerate breaks) (https://econpapers.repec.org/article/blajfinan/v_3a58_3ay_3a2003_3ai_3a5_3ap_3a1791-1819.htm , accessed 2026-12-27). Osler (2000, FRBNY *Economic Policy Review*) found published S/R levels from six firms (1996–1998, mark/yen/pound vs USD) had predictive power for intraday trend interruptions vs arbitrary levels — a prediction test, not a profit-after-costs test (summarised https://orderblock.net/blog/trendline-break-coinbase-premium-evidence , accessed 2026-12-27).

**Strengths:** Simple; plausible clustering, especially gold round numbers (`[Hypothesis]` — measure strength).

**Weaknesses:** Level selection subjectivity (how many touches, tolerance width, timeframe); levels that fail are redrawn; self-fulfilling vs fundamental cause is hard to separate; bounce base rate is high near any level.

**When performs well / fails:** `[Hypothesis]` Range markets and round numbers with clustered take-profits; fails in strong trends/news breakouts where stops beyond the level accelerate continuation — exactly Osler's second prediction. Conflicting evidence: both reversal at and acceleration through levels are predicted, so a rule must specify in advance which outcome it trades.

**Objective conversion:** Level set pre-defined: e.g. prior day high/low, weekly high/low, round numbers every $25/$50, swing highs/lows (k=5) with ≥2 touches within 0.15×ATR. Event = first approach within tolerance; outcome = reversal ≥1×ATR before penetration ≥0.5×ATR (or vice versa); compare vs placebo levels shifted by random offsets.

**Data:** Yes, OHLC/tick; true resting orders are not available retail.

**Evidence status:** **Peer-reviewed for order clustering and intraday interruption prediction in FX samples; not proven as a profitable XAUUSD rule after costs.**

## 5. Supply & Demand (Zones)

**Core concepts:** Demand zone = base before a strong rally (drop–base–rally / rally–base–rally); supply zone = base before a strong drop; fresh vs tested zones; zone strength by departure speed/distance.

**How it works:** `[Opinion / practitioner claim — unverified]` Unfilled institutional orders supposedly remain in the base and react on return. This is substantially the same claim as order blocks (§1) with different drawing rules.

**Strengths:** Consolidation + displacement can be coded; zone width gives invalidation.

**Weaknesses:** No evidence retail charts reveal unfilled institutional orders; “freshness,” base boundaries, and departure thresholds are subjective; zones proliferate until price is always near one.

**When performs well / fails:** `[Hypothesis]` Retracement entries in trends; fails in ranges/news and when zone is simply prior S/R relabelled.

**Objective conversion:** Base = N candles with range <0.5×ATR and overlapping bodies; departure = move ≥2×ATR within M bars breaking base; zone = [base low, base high]; trade only first return; invalidation = close through zone; compare vs matched S/R zones and random bases with same departure.

**Data:** OHLC yes; order-book proof no.

**Evidence status:** **Practitioner-only; no credible peer-reviewed validation distinct from S/R.** Treat any “institutions must defend this zone” statement as unverified.

## 6. Liquidity Analysis

**Core concepts:** Liquidity pools (stops above highs/below lows), liquidity sweep/grab, stop hunt, equal highs/lows, trendline liquidity, internal vs external range liquidity.

**How it works:** Mechanism partly documented: stop-loss orders cluster just beyond round numbers and, when triggered in sequence, can accelerate moves (Osler 2003, above). The trading claim — a sweep therefore reverses — does **not** follow; triggered stops are market orders in the breakout direction, consistent with continuation. The 2026 SSRN preprint reported sweeps predicting continuation, not reversal, across its mechanisms (https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7430998 , accessed 2026-12-27) — preliminary, unreviewed, G10 FX not gold.

**Strengths:** Directly tied to a real microstructure mechanism (stop clustering/cascades); sweep events are definable.

**Weaknesses:** Retail traders cannot see the stop pool; equal highs are visible to everyone and may be breakout fuel, not reversal signal; “grab” labelled only after reversal (hindsight).

**When performs well / fails:** `[Hypothesis]` Breakout-continuation after sweep in trending/news conditions; reversal only if absorption/rejection is independently defined. Fails when both outcomes are claimed as confirmation.

**Objective conversion:** Equal highs = two swing highs within 0.1×ATR, ≥20 bars apart; sweep = high exceeds pool by ≥0.05×ATR then (variant A reversal) close back below within 3 bars, or (variant B continuation) close above; pre-register variant, target/stop, and compare both — do not switch after seeing results.

**Data:** Tick/OHLC for price path; actual stops unavailable. COMEX order book would be a different market.

**Evidence status:** **Peer-reviewed mechanism (clustering/cascade); practitioner-only reversal rule; conflicting preliminary evidence on direction.**

## 7. Volume Profile

**Core concepts:** Volume-at-price histogram over a session/range; point of control (POC, highest-volume price), value area (conventionally ~70% of volume), value area high/low (VAH/VAL), high-/low-volume nodes (HVN/LVN), auction/balance vs imbalance. Origin: J. Peter Steidlmayer's Market Profile at CBOT in the 1980s (time-at-price), later adapted to volume-at-price; 70% is a convention near one standard deviation, not a law (https://iwpfinance.com/concepts/technical-analysis/volume-profile-deep , accessed 2026-12-27).

**How it works:** `[Opinion / practitioner claim — unverified for XAUUSD CFD]` HVN/POC act as magnets/support-resistance because many participants transacted there; LVN are crossed quickly; value-area rejection returns to POC, acceptance outside value trends.

**Strengths:** Fully algorithmic *given* true volume and fixed binning/session; summarises distribution, not just extremes; levels are unambiguous once parameters are frozen.

**Weaknesses — decisive for retail XAUUSD:** There is no true central volume on a retail XAUUSD CFD chart. Tick-volume profile is a profile of quote-update counts on one broker's feed, broker-specific and feed-change-sensitive (https://thepipreport.com/forex/learn/volume-in-forex-tick-volume ; https://www.mql5.com/en/blogs/post/774938 , accessed 2026-12-27). A POC from Broker A need not match Broker B. Bin/session/roll/allocation choices move levels. Secondary review notes volume-profile rules of thumb have “little independent academic testing” (https://iwpfinance.com/concepts/technical-analysis/volume-profile-deep , accessed 2026-12-27).

**When performs well / fails:** `[Hypothesis]` On COMEX GC with real volume, in balanced sessions, value-area rotation is a coherent hypothesis. On tick-volume CFD, or in trending/news sessions, POC-as-magnet can fail badly as price accepts new value.

**Objective conversion:** State instrument (GC front contract, roll rule) or broker tick feed; session (e.g. COMEX day, timezone); bin = $0.50 or 0.1×ATR; POC/VAH/VAL by standard expansion from POC to ≥70%; event = open outside prior value area then re-enter (rejection) vs two closes outside (acceptance); target POC / opposite value edge; placebo = profile from shuffled volume or shifted levels.

**Data:** Reliable for COMEX GC (CME publishes volume/open interest, https://www.cmegroup.com/markets/metals/precious/gold/volume?videoId=6388493134112 , accessed 2026-12-27), subject to paid intraday history and roll handling. **Not reliable as “true volume” for retail XAUUSD CFD.**

**Evidence status:** **Practitioner-only for trading rules; no credible peer-reviewed validation of POC/VAH/VAL profitability found.** Descriptive auction concepts are not evidence of edge.

## 8. Order Flow

**Core concepts:** Bid/ask depth, order-flow imbalance (OFI), cumulative volume delta (CVD), footprint (bid×ask volume per price), absorption, iceberg, large-lot / sweep detection, DOM trading.

**How it works:** In a central limit order book, price changes over short intervals are mainly driven by order-flow imbalance at best bid/ask, with a linear relation whose slope is inversely proportional to depth — shown on NYSE TAQ data for 50 U.S. stocks by Cont, Kukanov & Stoikov (*Journal of Financial Econometrics*, 2014; preprint 2011) (https://econpapers.repec.org/paper/arxpapers/1011.6402.htm ; https://arxiv.org/pdf/1011.6402 , accessed 2026-12-27). Important: that is largely a contemporaneous decomposition of price moves, not proof that lagged retail CVD forecasts profitable XAUUSD trades after costs `[interpretation]`.

**Strengths:** Closest to actual mechanism of price formation *where a real book exists*; OFI/delta are precisely definable; absorption/imbalance can be measured tick-by-tick on an exchange.

**Weaknesses — decisive for retail XAUUSD:** A CFD broker's DOM/CVD/footprint is not the global gold order book. Delta built from tick rule (uptick = buy) on CFD quotes is an estimate, not a record of aggressive buyers/sellers; spot/CFD has no shared order book (https://tickerista.com/en/tools-we-dont-trust/volume-and-order-flow-in-forex , accessed 2026-12-27). Latency/spoofing/hidden liquidity degrade retail signals; COMEX book history is costly and differs from CFD execution.

**When performs well / fails:** `[Hypothesis]` Very short-horizon (seconds–minutes) on COMEX GC with professional feed/co-location, for execution timing. Fails as a retail CFD indicator marketed as “seeing institutions,” and at horizons where news/macro flow dominates microstructure noise.

**Objective conversion:** On GC: OFI per Cont et al. event definition over 1-min intervals; CVD = Σ signed trade volume (exchange aggressor flag, not tick rule); absorption = volume ≥ percentile P at a price with net displacement < X ticks over N seconds. Pre-register lag: signal at t predicts return t+1 to t+k net of spread/fees. On CFD: label explicitly “tick-rule pseudo-delta, broker X” and test separately — never pool with exchange data.

**Data:** Reliable only with exchange (COMEX) tick/book history; **no reliable true order-flow history exists for retail XAUUSD CFD.**

**Evidence status:** **Peer-reviewed microstructure phenomenon (equities/exchange books); practitioner-only / no credible evidence for retail XAUUSD CFD order-flow products.**

## 9. Trend Following

**Core concepts:** Long markets that have risen, short markets that have fallen; time-series momentum (own past return), moving-average crossovers, Donchian/channel breakouts, volatility-scaled position sizing.

**Evidence:** Moskowitz, Ooi & Pedersen (2012, *Journal of Financial Economics* 104, 228–250) documented significant time-series momentum in equity index, currency, commodity, and bond futures for each of 58 liquid instruments, with persistence for 1–12 months partially reversing over longer horizons; a diversified portfolio delivered substantial abnormal returns and performed best in extreme markets in their sample (https://econpapers.repec.org/article/eeejfinec/v_3a104_3ay_3a2012_3ai_3a2_3ap_3a228-250.htm , accessed 2026-12-27). Hurst, Ooi & Pedersen (2017, *Journal of Portfolio Management*) extended a 1/3/12-month time-series momentum combination across 67 markets back to 1880 and reported consistent profitability across decades in simulation, after estimated costs/fees assumptions that carry uncertainty (https://www.pm-research.com/content/iijpormgmt/44/1/15.full.pdf , accessed 2026-12-27). Authors include AQR practitioners Results are diversified, monthly evidence, **not** proof intraday XAUUSD scalping works; AQR interest should be disclosed.

**Strengths:** Strongest academic literature of the 12; simple, few parameters, naturally volatility-scalable, diversifiable.

**Weaknesses:** Long drawdowns/whipsaws in range/reversal regimes; low win rate with occasional large wins `[typical profile — Hypothesis for any specific rule]`; single-market gold is far noisier than a 58-market portfolio; monthly evidence does not transfer automatically to M5/M15.

**When performs well / fails:** Performs in persistent, large directional moves (macro repricing, crisis trends); fails in choppy, mean-reverting, intervention/news-whipsaw conditions.

**Objective conversion:** Signal = sign of trailing return over lookback L (state L, e.g. 1/3/12 months for literature replication, or separately pre-registered intraday L); position ∝ 1/realised volatility; rebalance schedule; or Donchian: long on close above highest high of prior N bars, exit below lowest low of prior M. No discretionary “trend is obvious.”

**Data:** Excellent — daily/monthly gold futures/spot history is long and reliable; intraday CFD history is broker-dependent but usable if frozen.

**Evidence status:** **Peer-reviewed, replicated in diversified futures at monthly horizons; unproven for single-instrument intraday retail XAUUSD after retail costs.**

## 10. Mean Reversion

**Core concepts:** Price deviates from a mean/value (moving average, VWAP, Bollinger Bands, RSI extremes, z-score) and reverts; pairs/relative value; long-horizon reversal vs short-horizon continuation.

**Evidence:** Poterba & Summers (1988, *Journal of Financial Economics* 22, 27–59) found point estimates implying positive autocorrelation over short horizons and negative autocorrelation over longer horizons in stock prices, while noting random walk could not be rejected at conventional levels and tests have low power (https://economics.mit.edu/sites/default/files/publications/1-s2.0-0304405X88900219-main.pdf , accessed 2026-12-27). That is equity, long-horizon evidence — not intraday gold. Short-term reversal and long-term reversal sandwich intermediate momentum in equity literature (see §11), so horizon specification is everything.

**Strengths:** Precisely definable (z-score, half-life, variance ratio); natural risk definition if invalidation is a regime break; complements trend following.

**Weaknesses:** “Mean” is unstable in gold during macro repricing (real yields, USD, central-bank buying, crises); catching falling knives; RSI oversold can stay oversold in trends; spread costs hurt frequent reversion trades.

**When performs well / fails:** `[Hypothesis]` Range-bound, liquid, no-news sessions with stable volatility. Fails catastrophically if sized as if reversion is guaranteed during breakouts/news — tail loss, not just lower win rate.

**Objective conversion:** Mean = EMA/rolling VWAP over N bars (state session anchor); z = (price − mean)/rolling σ; entry |z| > threshold T, exit z crossing 0 or time stop K bars, hard stop at |z| > T+Δ or ATR multiple; regime filter pre-registered (e.g. ADX or variance-ratio) — and count that filter as a trial/parameter. Estimate half-life via AR(1) on deviation; report if half-life is stable out-of-sample.

**Data:** OHLC/tick yes; VWAP on CFD inherits tick-volume flaw (§7) — use time-weighted or COMEX volume-weighted and say which.

**Evidence status:** **Peer-reviewed for long-horizon equity mean reversion / variance-ratio phenomena; practitioner-only for intraday XAUUSD RSI/Bollinger rules until tested.**

## 11. Volatility & Momentum

**Core concepts:** Momentum (cross-sectional winners vs losers; time-series own-return continuation), rate-of-change, breakout expansion, ATR, realised/implied volatility, volatility clustering, GARCH, volatility targeting / regime filters, momentum crashes.

**Evidence:** Jegadeesh & Titman (1993, *Journal of Finance* 48(1), 65–91) found U.S. stocks with strong past 3–12-month returns continued to outperform over next 3–12 months, roughly 1% per month for winner-minus-loser portfolios in 1965–1989, not explained by CAPM beta/size in their tests (secondary summary: https://www.convexpi.ai/papers/76e13803-501e-436e-8086-c41c28f81d17 , accessed 2026-12-27 — verify against primary paper before quoting figures in Phase 2). For a single asset (gold), cross-sectional momentum does not directly apply; time-series momentum (§9) is the relevant form. Volatility clustering — large changes followed by large changes, small by small — was described by Mandelbrot (1963), formalised by Engle's ARCH (1982) and Bollerslev's GARCH (1986); returns' sign is hard to predict while magnitude is more predictable (secondary review: https://jorge.quiterio.eu/articles/01m4ccyj00 , accessed 2026-12-27).

**Strengths:** Volatility is measurably forecastable to a degree (clustering); ATR/GARCH give objective stop/size scaling; momentum has deep literature.

**Weaknesses:** Volatility forecasts direction poorly; implied vol (options) may not match CFD trader's horizon/costs; momentum crashes at turning points; breakout expansion entries pay spread/slippage precisely when liquidity thins.

**When performs well / fails:** Volatility targeting/sizing helps across regimes `[Hypothesis for retail gold implementation]`; momentum entries perform in persistent moves, fail at sharp reversals. Low-volatility compression → expansion is a timing hypothesis, not a direction signal.

**Objective conversion:** Realised vol = σ of log returns over N bars, annualisation stated; ATR(14) Wilder definition; breakout = range > k×ATR and close beyond prior N-bar extreme; momentum = trailing return / trailing σ (risk-adjusted), threshold pre-set; GARCH(1,1) equation and estimation window stated if used. Separate *sizing* claims from *direction* claims in testing.

**Data:** Excellent for realised vol from OHLC/tick; implied vol requires options data (COMEX/OTC) with tenor/strike definitions.

**Evidence status:** **Peer-reviewed (momentum in equities/futures; ARCH/GARCH volatility clustering).** Retail intraday gold breakout profitability remains unproven.

## 12. Quantitative / Statistical Approaches

**Core concepts:** Systematic signal research, regression/machine learning, statistical arbitrage, market microstructure models, Bayesian/regime models, portfolio optimisation, walk-forward validation, multiple-testing correction.

**How it works:** Not a signal itself but a method: define hypothesis, data, features, labels, costs, validation, and risk in code; estimate out-of-sample expectancy and uncertainty.

**Strengths:** Reproducibility, explicit trial counting, ability to test any of §§1–11 honestly, uncertainty quantification.

**Weaknesses:** Overfitting/data snooping is the central failure mode. Bailey & López de Prado argue backtest overfitting — selecting the best of many trials — creates false discoveries, and propose deflated Sharpe ratio controlling for sample length, skew/kurtosis, and number of trials (Bailey & López de Prado, 2021 summary; https://escholarship.org/content/qt7r56s6sq/qt7r56s6sq.pdf , accessed 2026-12-27). ML adds leakage (future bars in features, swing confirmation, revised data), non-stationarity, and cost underestimation. Quant does not rescue a signal with no edge; it can only measure it — or disguise its absence.

**When performs well / fails:** Performs as *research discipline* always; as trading, only if a real, cost-surviving, capacity-appropriate effect exists. Fails when trial count is hidden, holdout is reused, or retail costs/slippage are assumed away.

**Objective conversion:** Pre-register: universe/instrument/feed, timeframe, feature definitions with no-lookahead proof, label/horizon, cost model (spread distribution by hour, commission, slippage, swap), train/validation/holdout splits or walk-forward, primary metric (net expectancy per trade / Sharpe with deflation), trial log. Report distribution, drawdown, tail, and sensitivity — not only win rate or R:R. Note: a high win rate with negative expectancy, or 1:2 R:R with low win rate, can both lose; expectancy = p×avg win − (1−p)×avg loss − costs `[arithmetic identity]`.

**Data:** Depends on signal; price data good, true volume/order-flow poor for CFD (§§7–8), macro data subject to revision/release timing.

**Evidence status:** **Peer-reviewed methodology (overfitting, validation); no inherent evidence of profit.** This is the required testing framework for Phase 2, if Phase 1 review approves it — not a Phase 1 strategy.

---

## Facts / Evidence vs Hypotheses vs Conflicting Evidence

**Facts / Evidence (cited):** Time-series momentum was significant across 58 futures instruments (1–12-month persistence) in Moskowitz-Ooi-Pedersen (2012). Diversified trend simulation back to 1880 was positive across decades under stated cost/fee assumptions (Hurst-Ooi-Pedersen, 2017). Stop/take-profit orders clustered around round numbers in one large FX dealer's 1999–2000 data (Osler, 2003). Published S/R predicted intraday trend interruptions in 1996–1998 FX (Osler, 2000). Volatility clusters and ARCH/GARCH model it (Engle 1982; Bollerslev 1986). Order-flow imbalance drives contemporaneous short-interval price changes in exchange equity data (Cont et al., 2014). Retail CFD/forex volume is tick volume, broker-specific, not central traded volume. COMEX GC publishes real exchange volume/open interest. Technical-analysis literature is mixed and snooping-prone (Park & Irwin, 2007).

**Hypotheses (unproven for retail XAUUSD):** Round-number S/R strength in gold; session/kill-zone timing edge net of spread; COMEX volume profile / order flow transferring to CFD execution; intraday trend/momentum/mean-reversion horizons; sweep-reversal vs sweep-continuation in gold.

**Opinion / practitioner claims — unverified:** Order blocks/FVG/supply-demand zones reveal institutional unfilled orders that must be defended; AMD/manipulation narrative; POC magnet; CFD footprint/CVD shows real institutional buying/selling; any quoted win rate (including 85%) or guaranteed R:R without audited, cost-inclusive, out-of-sample records.

**Conflicting evidence:** S/R predicts both reversal at levels (take-profit clustering) and acceleration through them (stop clustering). Momentum (intermediate horizon) vs reversal (short and long horizons). SMC textbook sweep-reversal vs preliminary preprint sweep-continuation. Technical rules profitable in many pre-1990s studies vs weaker results under snooping/cost corrections.

## Ranking by Testability (not by promised profit)

| Rank | Methodology | Testability | Reason |
|---:|---|---|---|
| 1 | Quantitative/Statistical (as framework) | Very high | Explicit trials, validation, cost model |
| 2 | Trend Following | Very high | One-line signal, long daily history, literature |
| 3 | Volatility & Momentum | Very high | ATR/realised vol/momentum precisely defined |
| 4 | Mean Reversion | High | Z-score/half-life precise; regime risk remains |
| 5 | Market Structure & Price Action | Medium-high | Codable if swing/pattern rules frozen |
| 6 | Support/Resistance | Medium-high | Placebo-level tests possible; selection bias risk |
| 7 | Liquidity Analysis | Medium | Sweep event codable; stop pool unobservable |
| 8 | Volume Profile (COMEX only) | Medium | Algorithmic with real volume; CFD version low |
| 9 | Order Flow (COMEX only) | Medium-low retail | Real book data costly; CFD version not testable as claimed |
| 10 | Supply & Demand | Low-medium | Codable only after arbitrary base/departure choices |
| 11 | SMC | Low | Many subjective variants; components testable separately |
| 12 | ICT | Lowest | SMC subjectivity plus narrative/time/model multiplicity |

Volume Profile and Order Flow on retail XAUUSD CFD tick data would rank near the bottom, because the input is not what the method claims to measure.

## Which deserve further investigation, and why

1. **Trend following / time-series momentum and volatility-based sizing** — strongest peer-reviewed base, simplest rules, honest failure modes. Investigate horizon transfer to gold explicitly; do not assume monthly diversified evidence implies intraday single-market edge.
2. **Mean reversion with regime controls** — precise, complementary to trend, but tail risk must be the primary research question.
3. **Support/resistance and liquidity sweeps as event studies** — real order-clustering mechanism; test reversal vs continuation with placebo levels, especially round numbers and prior day/week extremes in gold.
4. **Market structure** only as a codified state filter, not discretionary pattern reading.
5. **Volume profile / order flow only if COMEX GC data is obtained** and CFD basis/execution mapping is tested; otherwise deprioritise.
6. **SMC/ICT/supply-demand:** do not investigate as branded systems. If investigated at all, decompose into single pre-registered components (FVG fill vs placebo, order-block return vs matched S/R, sweep direction) with trial counting. Expectation from current evidence should be low, and narrative explanations should be excluded from scoring.

No methodology currently justifies a claim of ≥85% accuracy, minimum 1:2 R:R, controlled drawdown, and positive expectancy after costs on retail XAUUSD. Those remain research targets to be measured, not assumptions. Any Phase 2 must pre-register rules, costs, holdout, and stopping criteria before seeing holdout results.

## Sources

All accessed 2026-12-27.

1. Moskowitz, Ooi & Pedersen (2012), *Journal of Financial Economics* — time-series momentum, 58 instruments. https://econpapers.repec.org/article/eeejfinec/v_3a104_3ay_3a2012_3ai_3a2_3ap_3a228-250.htm
2. Hurst, Ooi & Pedersen (2017), *Journal of Portfolio Management* — century of trend following. https://www.pm-research.com/content/iijpormgmt/44/1/15.full.pdf
3. Jegadeesh & Titman (1993) — secondary summary, verify primary before Phase 2 quotation. https://www.convexpi.ai/papers/76e13803-501e-436e-8086-c41c28f81d17
4. Park & Irwin (2007), *Journal of Economic Surveys* — technical analysis survey, snooping. https://econpapers.repec.org/article/blajecsur/v_3a21_3ay_3a2007_3ai_3a4_3ap_3a786-826.htm
5. Osler (2003), *Journal of Finance* — stop/take-profit clustering. https://econpapers.repec.org/article/blajfinan/v_3a58_3ay_3a2003_3ai_3a5_3ap_3a1791-1819.htm
6. Lo, Mamaysky & Wang (2000) and Osler (2000) — secondary summary. https://orderblock.net/blog/trendline-break-coinbase-premium-evidence
7. Mahadzva (2026), SSRN preprint, not peer-reviewed — ICT/SMC rules in G10 FX. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7430998
8. ICT/SMC evidence review (2026-09-25). https://thortradecopier.com/blog/does-ict-smart-money-concepts-work
9. Order blocks evidence review (2026-12-17). https://orderblock.net/blog/do-order-blocks-smart-money-concepts-work
10. SMC concept evidence review. https://indicatoredge.io/smart-money-research
11. Tick volume in forex. https://thepipreport.com/forex/learn/volume-in-forex-tick-volume
12. MT5 tick vs real volume. https://www.mql5.com/en/blogs/post/774938
13. CFD volume/delta/order-flow limits. https://tickerista.com/en/tools-we-dont-trust/volume-and-order-flow-in-forex
14. CME Group Gold Futures Volume & Open Interest. https://www.cmegroup.com/markets/metals/precious/gold/volume?videoId=6388493134112
15. Poterba & Summers (1988) — mean reversion in stock prices. https://economics.mit.edu/sites/default/files/publications/1-s2.0-0304405X88900219-main.pdf
16. Volatility clustering / ARCH / GARCH secondary review. https://jorge.quiterio.eu/articles/01m4ccyj00
17. Cont, Kukanov & Stoikov (2014) — order-flow imbalance. https://econpapers.repec.org/paper/arxpapers/1011.6402.htm and https://arxiv.org/pdf/1011.6402
18. Volume/Market Profile, POC/value area, Steidlmayer origin. https://iwpfinance.com/concepts/technical-analysis/volume-profile-deep
19. Bailey & López de Prado — backtest overfitting / deflated Sharpe. https://escholarship.org/content/qt7r56s6sq/qt7r56s6sq.pdf
