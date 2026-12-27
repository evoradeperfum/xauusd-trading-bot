# 07 — Risk Management for XAUUSD Research

**Date:** 2026-12-27  
**Phase:** Phase 1 research only — no live trades, no strategy, no backtesting, no Phase 2  
**Status:** Research only, not financial advice.

**How to read:** **Facts/Evidence** are cited or shown by arithmetic. `[Hypothesis]` and `[Opinion — unverified]` are untested. **Illustrative numbers** show arithmetic only; they are not market data or expected returns. Targets below — ≥85% measured accuracy, minimum 1:2 reward-to-risk (R:R) — are **research targets, not guarantees**, and must never be met by manipulating definitions, samples, or reporting.

## 1. Why risk comes before prediction

**Fact/Evidence:** In 2018 ESMA reported national regulators' analyses showing 74–89% of retail CFD accounts typically lost money, with average losses per client of €1,600 to €29,000, and introduced leverage limits, margin close-out, negative-balance protection, and standardised risk warnings [1]. That figure is historical and jurisdiction-specific and predicts no individual's outcome; check current provider disclosures. Its lesson is that leveraged retail trading has a poor base rate, so Phase 1 must assume losses, costs, and error from the start.

Capital preservation keeps a researcher in the sample long enough to learn whether an edge exists. A positive-expectancy method can still ruin an account if size is too large, correlated positions are treated as independent, or a news gap jumps a stop. Small size cannot create an edge; it only slows losses from a negative-expectancy method after costs.

## 2. Risk per trade and R:R

Define **1R** as the planned loss if price reaches the stop, before slippage/gaps. Risk per trade is a fraction of equity — illustratively 0.25%, 0.5%, 1%, or 2%. `[Opinion — unverified]` Smaller fractions (e.g. 0.25–1%) are easier to defend in research because losing streaks are normal and the true edge is unknown. No percentage is proven optimal; it must be pre-specified and never raised after losses to “win it back.”

At 1:2, a win gains 2R and a loss loses 1R before costs. The attraction is a low breakeven win rate (Section 8). The trade-off: **all else equal, a target twice as far away is less likely to be reached before the stop than a nearer target.** Requiring 1:2 tends to lower hit rate, lengthen holding time, increase news/session exposure, and tempt researchers to move the stop closer merely to improve the ratio — changing the trade, not improving it. `[Hypothesis]` Whether 1:2 improves XAUUSD expectancy after costs is a Phase 2 empirical question. Partial/trailing exits also change realised R:R, so Phase 2 must report realised average win/loss and expectancy in R, not only planned ratio.

## 3. Position sizing for XAUUSD

**Fact/Evidence with caveat:** On many retail platforms one standard XAUUSD lot is 100 troy ounces, so a $1.00/oz move is $100 per 1.00 lot and $1 per 0.01 lot; contract size, minimum volume, and tick value vary by provider, whose specification is controlling [2][3]. Some providers use different sizes — never size from a generic table unverified.

```text
Risk amount ($) = Account equity ($) × Risk fraction
Lots = Risk amount ($) / (Stop distance ($/oz) × Ounces per lot)
```

**Worked example — illustrative only:** Account $10,000; risk 0.5% = $50; stop $5.00/oz; assumed 100 oz/lot.

```text
Lots = 50 / (5.00 × 100) = 0.10 lot
Check: 0.10 × 100 oz × $5.00/oz = $50 planned loss at stop
```

With an illustrative $10.00/oz stop, the same $50 risk gives 0.05 lot. Round **down** to the volume step to respect the cap; if minimum size forces more risk, skip the trade or explicitly accept higher risk. Spread, commission, swap/financing, and slippage add to loss, so allow for them or realised loss exceeds 1R. Leverage changes margin required, not money gained/lost per $/oz move; “small margin” is not “small risk.”

## 4. Stop placement: structure versus ATR

A **structure stop** sits beyond a level whose breach invalidates the idea (e.g. swing high/low, range boundary) plus a buffer. Strength: logical invalidation. Weakness: subjectivity, and obvious levels may be swept before reversal.

An **ATR stop** scales to volatility. Average True Range (Wilder, 1978) averages true range over a period (commonly 14 bars) in price units; it measures distance moved, not direction [4]. Illustratively 1.5 × ATR widens in volatile conditions and tightens in quiet ones. Weakness: it knows no invalidation — too tight inside structure when quiet, too wide after a spike for 1:2 to remain plausible.

`[Hypothesis]` A testable hybrid: place by structure, check distance in ATR units, reject stops implausibly tight versus ATR or too wide for the target to pay, then size by Section 3. Stop rules, buffers, timeframe, and ATR period must be fixed before evaluation — never chosen after seeing outcomes. Stops are not guaranteed fills; gaps and fast news can execute beyond them.

## 5. Drawdown limits and consecutive losses

Daily/weekly limits are circuit breakers. `[Opinion — unverified]` Illustrative research rules: stop for the day after −2R or −1% (first reached); pause for review after weekly −4R or a preset drawdown. Numbers must be preset, consistent with risk per trade, and trigger review, not larger size.

Losing streaks are expected. For a **specific sequence** of k losses with independent trades and win probability p, probability = (1−p)^k. Over hundreds of trades, seeing such a streak *somewhere* is more likely than for one named sequence.

| Assumed win rate p (illustrative) | 5 losses | 8 losses | 10 losses |
|---:|---:|---:|---:|
| 40% | 7.78% | 1.68% | 0.60% |
| 50% | 3.13% | 0.39% | 0.10% |
| 60% | 1.02% | 0.07% | 0.01% |

Drawdown compounds: illustratively at 1% risk, 10 losses leave 0.99^10 ≈ 90.4% (−9.6%; +10.6% to recover); at 2%, ≈81.7% (−18.3%; +22.4%); at 5%, ≈59.9% (−40.1%; +66.9%). Recovery always exceeds the loss percentage. Independence is a simplification — same-session/direction/news trades may lose together.

## 6. Exposure, correlation, and news risk

Cap aggregate open R, same-direction R, and daily R. Three simultaneous same-direction XAUUSD trades at 1% each are roughly a 3% bet on one idea, not three independent bets.

**Fact/Evidence with caveat:** Gold and the US dollar have often been negatively related long-run, but monthly-data research (1976–2017) found short-run positive correlation under extreme conditions — the relationship is regime-dependent, not mechanical [5]. `[Hypothesis]` Apply the same caution to silver (often moves with gold, but has industrial demand and typically higher volatility — unverified here) and equity indices (gold may rise or fall with risk assets depending on whether the shock is growth, inflation, real yields, or liquidity). Correlations from one window are not hedges in another; Phase 2 should measure them by stated window/regime and stress adverse moves.

Scheduled releases and central-bank decisions can widen spreads, raise slippage, and gap gold through stops. `[Opinion — unverified]` Predefine whether new trades are barred around major releases, whether open risk is reduced, and how gaps are recorded. “The stop will protect me” is not a news plan.

## 7. Ruin probability and Kelly criterion

**Ruin** is reaching a floor where trading cannot continue — zero, margin close-out, or a practical drawdown where the plan is abandoned. In classic gambler's-ruin intuition for even-money bets, win probability ≤50% before costs implies eventual ruin in the idealised fixed-stake model; with a genuine edge, ruin probability falls rapidly as bankroll risk-units rise, i.e. as bet size falls relative to capital [6]. Real payoffs vary and edge changes, but the lesson holds: **size can destroy a real edge.**

The Kelly criterion (Kelly, 1956; developed by Thorp and others) maximises expected logarithmic growth under stated probabilities/payoffs [7]. For binary net odds b-to-1, win p, loss q=1−p: f* = (bp−q)/b. Illustratively p=40%, b=2 gives f*=10% — already larger than most retail plans tolerate, assuming p and b are known exactly and trades independent.

In Phase 1 those assumptions fail: p/b are error-prone estimates (overestimating p inflates f*), outcomes are not cleanly binary, costs reduce b, and full-Kelly drawdowns may be intolerable. Fractional Kelly (e.g. ¼ or ½ f*) is a robustness compromise, only as good as the edge estimate. `[Opinion — unverified]` Use Kelly, if at all, as an upper-bound check after out-of-sample evidence. Inserting target p=85%, b=2 gives f*=(1.7−0.15)/2=77.5% per trade — an absurd prescription revealing how extraordinary the assumed edge is, not a sizing recommendation.

## 8. PERFORMANCE STANDARDS — accuracy, win rate, expectancy

### Three meanings of “accuracy”

1. **Prediction accuracy:** directional forecast right over a stated horizon (e.g. “higher in 4 hours”). Says nothing about stop, target, entry, spread, or adverse excursion first.
2. **Setup accuracy:** defined setup followed by a defined favourable event. Depends on counting ambiguous/missed/overlapping setups.
3. **Trade win rate:** completed trades with actual entry, stop, target, costs, and exits closing profitably. Only this, with average win/loss, determines expectancy.

High prediction accuracy can lose money (small wins, large losses, costs); modest win rate can profit (wins ≫ losses). Reporting one while implying another inflates performance.

### Expectancy arithmetic

```text
E (R/trade, before costs) = p × avg win (R) − (1−p) × avg loss (R)
```

At clean 1:2 (+2R/−1R), breakeven solves 2p−(1−p)=0: **p=33.3% before costs**. Illustratively, costs/slippage averaging 0.10R raise breakeven to (1+0.10)/3≈36.7%. Realised wins below 2R raise it further.

### Evaluating 85% accuracy at 1:2

If 85% meant **trade win rate** at realised 1:2:

```text
E = 0.85×2 − 0.15×1 = +1.55R per trade before costs
```

That is an extraordinary edge for a liquid market like gold. Compounded over many trades it implies growth competitive markets rarely allow to persist, raising questions of capacity, costs, counterparties, sample size, period, and drawdown. `[Opinion — unverified]` As a planning assumption it is almost certainly unrealistic until proven out of sample after costs — the appropriate prior given Section 1 base rates.

Inflation usually comes from definitions: direction with no stop/target; “correct” if price ever moved favourably; excluding untaken setups; cherry-picking sessions/dates; choosing rules in-sample and reporting on the same data; ignoring spread/commission/swap/slippage. **Overfitting, data-snooping, and multiple testing** formalise this: trying many variants on one history can make the best a statistical mirage that fails out of sample [8]. Undisclosed trial counts make backtests unjudgeable.

### Honest Phase 2 success criteria

`[Opinion — unverified]` Require pre-registered: positive expectancy in R **after** all costs/slippage with sample size; genuine out-of-sample/walk-forward tests with frozen rules and all variants logged; enough trades for confidence intervals on win rate, expectancy, Sharpe, and profit factor; controlled maximum drawdown/streaks within preset limits; robustness across sessions/regimes without re-tuning to rescue failure; full reporting of losses, skipped/ambiguous setups, and gaps. If unmet, the target was not achieved. **Never manipulate definitions, samples, costs, or risk to meet 85%/1:2.** A smaller real edge — or a clear negative result — beats a spectacular number that cannot survive live conditions.

## Facts/Evidence summary

- Poor retail CFD base rates in ESMA-summarised 2018 regulator studies [1]; XAUUSD commonly 100 oz/lot but provider spec controls [2][3]; ATR measures range, not direction [4]; gold–dollar correlation is regime-dependent [5]; ruin risk falls rapidly as size shrinks if an edge exists [6]; Kelly needs known probabilities/payoffs [7]; multiple testing creates false discoveries [8]; 1:2 breakeven is 33.3% before costs and 85% at 1:2 implies +1.55R/trade before costs (arithmetic).

## Hypotheses/Opinions to test later

- `[Hypothesis]` Minimum 1:2 improves expectancy after costs; structure-plus-ATR stops beat either alone; daily/weekly R limits improve survival without materially harming expectancy.
- `[Opinion — unverified]` Illustrative 0.25–1% risk, aggregate caps, news restrictions, and Kelly-as-upper-bound are prudent research constraints.

## Sources

Accessed 2026-12-27.

1. ESMA (2018), “ESMA agrees to prohibit binary options and restrict CFDs to protect retail investors.” https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors
2. PAFQ (updated 2026-12-20), “XAU/USD Contract Specification” (secondary; verify provider). https://pafq.com/en/xauusd-contract-specification
3. FX Strength Hub (2026-12-08), “Trading Gold (XAUUSD): Contract Size…” (secondary). https://fxstrengthhub.com/guides/trading-gold-xauusd-lot-size-pip-value
4. CoinGlass, “ATR: Formula, Stops, Sizing” (secondary summary of Wilder, 1978). https://www.coinglass.com/legend/indicators/atr
5. “Nonlinear dynamics of gold and the dollar,” ScienceDirect abstract. https://www.sciencedirect.com/science/article/abs/pii/S1062940820300577
6. QuanTrading, “Risk of Ruin and Money Management in Trading” (secondary exposition). https://www.quantrading.space/post.php?slug=risk-of-ruin
7. Rotando & Thorp (1992), “The Kelly Criterion and the Stock Market.” https://escholarship.org/content/qt2sf6m38g/qt2sf6m38g_noSplash_c93c560d0ba26f32d90f1244e76225c8.pdf
8. Bailey & López de Prado (2021), “How ‘Backtest Overfitting’ in Finance Leads to False Discoveries.” https://academic.oup.com/jrssig/article/18/6/22/7038278

## Disclaimer

Phase 1 research for education/planning only; not financial advice, solicitation, or a recommendation to trade. Leveraged gold trading (CFDs/futures) carries high risk of loss. Verify specifications, costs, leverage, margin, and protections with provider/regulator and consider independent professional advice.
