# XAUUSD Trading Bot — Research & Architecture

Evidence-based research and system design for an automated XAUUSD (gold) trading system.

**Stack (planned):** Exness broker · MetaTrader 5 · Python · Windows 11

> **Status:** Phase 1 research complete; Phase 2 architecture complete and validated (2026-12-27). Research and design only. No strategy has been implemented, no backtest results are claimed, and no live or demo trading has been done from this repository. Educational material only — not financial advice. Leveraged CFD trading carries a high risk of loss.

## Contents

### Phase 1 — Market research (`phase1-research/`)
1. XAUUSD market fundamentals
2. Gold market sessions
3. Macroeconomic factors
4. Trading methodologies (12 methodologies assessed for evidence and testability)
5. Liquidity and market structure
6. Volume and order flow
7. Risk management
8. Historical data requirements
9. Research sources
10. Phase 1 final report

Key Phase 1 conclusions:
- Retail XAUUSD is a broker CFD with no true traded volume on MT5 (tick volume = quote updates).
- An 85% win rate at 1:2 risk-to-reward implies +1.55R expectancy per trade before costs and is almost certainly unrealistic as stated; it is treated only as a measured research target.
- SMC/ICT concepts had no credible peer-reviewed validation in the sources reviewed; trend/momentum, volatility, and mean reversion ranked highest for testability.

### Phase 2 — Bot architecture (`phase2-architecture/`)
1. Technical architecture (modular monolith, BrokerGateway with MT5/Sim implementations)
2. MT5 + Exness integration plan (read-only spec probe first; broker specs are retrieved, never assumed)
3. Historical data collection and storage design (Parquet + SQLite, UTC-first timestamps)
4. Risk management specification (independent veto layer; no martingale/grid by construction)
5. System component diagram (Markdown/Mermaid + SVG)
6. Development roadmap and technical limitations
7. Architecture audit report (gaps, contradictions, open decisions)
8. Technical specifications (entry point, config, interfaces, risk checks R-01…R-13)
9. Component interaction and failure handling
10. Phase 2 completion checklist

## Principles

- Capital preservation before return targets.
- No martingale, no grid recovery, no loss-based lot increases.
- Every important claim is sourced or labelled as a hypothesis.
- Results are never manipulated, overfitted, or selectively reported to meet an accuracy target.
- Demo/paper validation before any live capital.
