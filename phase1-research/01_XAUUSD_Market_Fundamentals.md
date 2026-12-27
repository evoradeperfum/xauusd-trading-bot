# 01 — XAUUSD Market Fundamentals

**Date:** 2026-12-27 | **Phase:** 1 — Research only | **Status:** Educational research, not financial advice. No live trades, no strategy, no backtesting in this phase.

> **Disclaimer:** This document is educational research only and is not financial advice, a recommendation, or an offer to buy or sell any instrument. Leveraged gold CFDs / rolling-spot products are complex, high-risk products and carry a high risk of rapid loss, including loss of the full amount deposited where protections do not apply. Verify specs with your broker.

## 1. What "XAUUSD" actually is

**Facts / Evidence**

- "XAU" is the market code for one troy ounce of gold and "USD" is the US dollar, so XAUUSD is conventionally quoted as US dollars per troy ounce. This naming convention is used by retail brokers; it is not itself an exchange-listed contract. [Hypothesis / practitioner convention — verify with your broker's contract specification; no primary source for the code itself was opened in this phase.]
- Retail XAUUSD offered by most CFD / forex brokers is an over-the-counter (OTC), bilateral contract with the broker (a CFD or leveraged rolling-spot contract referencing the spot gold price), not ownership of physical gold and not a trade on a central exchange. The UK Financial Conduct Authority (FCA) describes CFDs generally as "a way to bet on the price of a share or asset moving up or down without owning it" and as "complex financial products used to speculate on the movement in prices" carrying "a considerable risk of substantial losses" [1].
- There is therefore no single central order book and no true consolidated retail volume for XAUUSD. Any "volume" shown on a retail platform is, at most, that broker's / liquidity provider's tick count or internal flow, not global gold volume. [Inference from the OTC/CFD structure above; to be confirmed against the specific broker's execution policy in Phase 2.]
- By contrast, the wholesale spot market is centred on London OTC "loco London" gold — gold physically held in London, transferred between accounts there. The LBMA states its clearing data represents "the net volume of transfers of gold and silver physically held in London – known as Loco London – settled between the four LBMA Market Maker banks" that operate London Precious Metals Clearing Limited, and that "on average, more than 20 million ounces of gold is cleared daily in the London market" [2]. Clearing volume is net settlement volume, not gross trading volume — do not conflate the two.
- The LBMA Gold Price is a twice-daily benchmark, not a continuous market: ICE Benchmark Administration (IBA) "operates electronic auctions for spot, unallocated loco London gold and silver" at 10:30 and 15:00 London time, published as LBMA Gold Price AM and PM, and describes them as "the global benchmark prices for unallocated gold and silver delivered in London" [3]. Retail XAUUSD prices move continuously around, but are not identical to, this benchmark.
- COMEX gold futures (symbol GC, CME Group) are exchange-traded, centrally cleared, physically settled contracts: contract size 100 troy ounces, quoted in US dollars and cents per troy ounce, minimum fluctuation $0.10 per troy ounce, physical settlement, minimum 995 fineness, trading on CME Globex Sunday–Friday 6:00 p.m.–5:00 p.m. ET (5:00 p.m.–4:00 p.m. CT) with a one-hour daily break [4]. CME also lists smaller E-mini (50 oz) and E-micro (10 oz) contracts [4]. Futures have a delivery month, expiry, margining by the clearing house, and a public tape — none of which a retail CFD has in the same form.
- Physically backed gold ETFs are regulated securities holding physical gold. The World Gold Council (WGC) defines them as "regulated securities that hold gold in physical form," including open-ended funds traded on regulated exchanges [5]. An ETF share is a security; a CFD is a contract with a broker. Their costs, counterparty risk, trading hours and tax treatment differ materially.

**Scale, for context (sourced, dated)**

- WGC reported global gold market volumes averaged US$441bn per day in November 2026, of which OTC activity was US$223bn/day (LBMA OTC US$197bn/day), exchange-traded volumes US$210bn/day, and global gold ETF liquidity US$7.8bn/day; it also notes the 2025 OTC average was US$180bn/day [5]. These are wholesale estimates, not retail CFD flow.

## 2. Contract specification variability — the single biggest retail trap

**Facts / Evidence**

- Because retail XAUUSD is a broker contract, lot size, tick/pip definition, digits, minimum trade size, margin, swap/financing, trading hours, and stop-out rules are set by each broker and can differ between brokers and account types. No universal XAUUSD specification exists. [Inference from OTC structure; verify per broker.]
- [Opinion / practitioner claim — unverified] A common retail convention is 1.00 lot = 100 troy ounces, so a US$1.00/oz move ≈ US$100 per 1.00 lot, and 0.01 lot ≈ 1 oz. Some brokers use different contract sizes. This must be read from the broker's own specification sheet, never assumed, because position-size and risk calculations scale directly with it.
- [Opinion / practitioner claim — unverified] "Pip" for gold is ambiguous: brokers variously call US$0.01, US$0.10 or US$1.00 a pip/point. Any research, journal or backtest must record price moves in US$/oz (and in % or ATR units) rather than pips, or results will not transfer between brokers.
- Worked arithmetic (illustrative, not a broker quote): if contract size is 100 oz, a US$10/oz adverse move on 1.00 lot is a US$1,000 loss before costs; on 0.10 lot it is US$100. Leverage does not change that arithmetic — it only changes how much margin is required to hold the exposure.

## 3. Price drivers — overview

WGC categorises gold's key drivers into four groups: **economic expansion** (jewellery, technology, long-term savings), **risk and uncertainty** (safe-haven investment demand), **opportunity cost** (interest rates and currency), and **momentum** (capital flows, positioning, price trends) [6]. It states investment demand through ETFs, futures or OTC spot "dominates gold price changes in the short-to-medium term," driven by competing-asset performance, risk appetite, geopolitics and inflation concerns, while consumers, buy-and-hold investors and technology matter more in the longer term [6]. Document 03 examines each macro driver, its mechanism and evidence strength.

## 4. Volatility character

**Facts / Evidence**

- Gold can make large, sustained moves in both directions: WGC records five major pullbacks since 1971 (falls of roughly 42–57% in its table, based on monthly LBMA Gold Price PM), almost all related in main or in part to rising opportunity costs (real rates and the dollar) and cooling risk [6]. It also records the price more than doubling from US$1,429/oz (3 Nov 2022) to US$3,287/oz by mid-2025 [6], and 53 new all-time highs in 2025 with an annual average LBMA price of US$3,431.5/oz, +44% year on year [7].
- Safe-haven behaviour is conditional, not automatic: WGC notes that in November 2026, broad-based de-leveraging / selling for liquidity hit gold ETFs even amid equity volatility — "gold ETFs were not spared" [5]. In a liquidity scramble, gold can fall with risk assets because holders sell what is liquid.

**Hypotheses / to be measured in Phase 2 (not facts)**

- [Hypothesis] Average daily range, ATR by session, intraday volatility clustering, and gap frequency for the specific broker feed. No verified figure is stated here because no primary source for a retail-feed daily range was opened; broker/guru "average range" numbers are not presented as facts. These must be measured on defined data with stated timezone, session boundaries and sample period.
- [Hypothesis] Gold volatility is regime-dependent (higher around macro releases and crises, lower in quiet periods). Plausible and consistent with the event mechanics in Document 03, but the magnitude must be measured, not assumed.

## 5. Costs and execution mechanics

- **Spread:** the difference between broker bid and ask. It is a cost on entry/exit and typically widens when underlying liquidity thins or volatility jumps. [Opinion / practitioner claim — unverified for any specific broker; measure the actual spread distribution, including around news, in Phase 2.] Do not use a broker's advertised "from" spread as the expected cost.
- **Commission:** some account types charge per-lot commission instead of / in addition to spread. Total cost = spread + commission + financing + slippage; comparing only one component is misleading.
- **Swap / overnight financing:** leveraged rolling-spot/CFD positions held overnight normally incur (or occasionally receive) a financing adjustment reflecting interest-rate differentials and broker markup, often tripled on one weekday to cover the weekend. [Opinion / practitioner claim — unverified; read the broker's swap table and triple-swap day.] For multi-day holds this can dominate spread cost.
- **Slippage / gaps:** market orders, stops and take-profits execute at the next available price, which around news, session opens or weekends can differ materially from the requested price. A stop-loss is an instruction, not a guaranteed price, unless the broker explicitly sells guaranteed stops. [General execution mechanics; verify in broker terms.]
- **Margin and stop-out:** leverage means a small margin controls a large exposure; if equity falls to the broker's stop-out level, positions are closed automatically, potentially at the worst moment. FCA retail protections (leverage limits, margin close-out, negative-balance protection) exist in the UK — the FCA says they "prevent nearly 400,000 people a year from risking more than their original stake" [1] — but protections differ by jurisdiction and client categorisation, and offshore/unregulated providers may offer none. The FCA explicitly warns about firms pushing clients to elective-professional status or redirecting them offshore, losing protections [1].

## 6. Leverage risk

Leverage magnifies both gains and losses relative to margin and accelerates margin calls; it does not improve the probability of a trade working. CME makes the equivalent point for futures: because only a percentage of contract value is required, "it is possible to lose more than the amount of money deposited for a futures position" [4]. For CFDs the FCA's required risk warning states CFDs "come with a high risk of losing money rapidly due to leverage" (wording in FCA instrument; see Sources) [8].

## 7. Conflicting evidence / open questions

- Gold–real-yield and gold–dollar inverse correlations are regime-dependent (see Document 03): WGC states the inverse real-rate correlation was "counterbalanced by other factors" from 2022, with central-bank buying and risk hedging supporting gold even as real rates rose above 2% [9].
- Wholesale liquidity figures (WGC/LBMA) do not describe retail execution quality. A deep wholesale market can coexist with wide retail spreads and slippage at a given broker/time.
- Unverified in this phase: any specific broker's contract size, spread, swap, leverage cap, or stop-out level; average daily range; session volatility shares; retail volume. All are Phase 2 measurement tasks on named data.

## Sources

All accessed 2026-12-27.

1. FCA, "FCA warns investors in CFDs risk losing out on protections," published 30/10/2025. https://www.fca.org.uk/news/press-releases/fca-warns-investors-cfds-risk-losing-out-protections — CFD definition, risk, retail protections, offshore/elective-professional warning.
2. LBMA, "Clearing Data" (October 2026 figures). https://www.lbma.org.uk/prices-and-data/clearing-data — loco London definition, >20m oz/day cleared on average.
3. ICE Benchmark Administration, "LBMA Gold and Silver Price." https://api1.ice.com/iba/lbma-gold-silver-price — auction times 10:30/15:00 London, benchmark definition, 30-second rounds, 10,000 oz imbalance threshold.
4. CME Group, "Gold Futures and Options" fact card (©2019, PM264/0319). https://www.cmegroup.com/trading/metals/files/fact-card-gold-futures-options.pdf — GC 100 oz, $0.10 tick, physical settlement, Globex hours, leverage warning. Note: fact card is dated 2019; re-verify current specs on CME's live contract page before relying on hours.
5. World Gold Council, "November outflows end buying streak," published 8 December 2026. https://www.gold.org/goldhub/research/gold-etfs-holdings-and-flows/2026/12 — Nov 2026 volumes by segment, ETF definition, de-leveraging selling.
6. World Gold Council, "What's a bear case for gold: A historical perspective," 10 July 2025. https://www.gold.org/goldhub/research/whats-a-bear-case-for-gold — four driver groups, pullback history, investment dominance short-to-medium term.
7. World Gold Council, "Gold Demand Trends: Q4 and Full Year 2025," 29 January 2026. https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-full-year-2025 — 2025 demand, price highs, sector tonnes.
8. FCA, Conduct of Business (Contracts for Difference) Instrument 2019 (FCA 2019/78). https://www.handbook.fca.org.uk/instrument/2019/FCA_2019_78.pdf — mandated CFD risk-warning wording.
9. World Gold Council, "You asked, we answered: Are fiscal concerns driving gold?" 24 June 2025. https://www.gold.org/goldhub/gold-focus/2025/06/you-asked-we-answered-are-fiscal-concerns-driving-gold — real-rate correlation counterbalanced since 2022.

*Educational research only — not financial advice. Leveraged gold CFDs carry a high risk of loss.*
