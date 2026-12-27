# MT5 + Exness Integration Plan

**Date:** 2026-12-27 · **Status:** Architecture validated 2026-12-27. Read-only first; nothing here has been run against your account yet.

## 1. The honest starting point

Actual Exness contract specifications for **your** account — contract size, tick size/value, volume min/max/step, spread behaviour, commission, swap, stops/freeze levels, filling modes, margin/leverage rules, exact symbol name (suffixes differ by account type), server timezone — **cannot be retrieved from here**. They live in your MT5 terminal logged into your Exness account on your Windows 11 PC. Third-party websites quoting "Exness XAUUSD specs" are affiliate content and were deliberately not trusted in this design.

So the first implementation step (after your approval) is a **read-only probe script** you run on Windows. It places no orders. It dumps everything below to a JSON file you send back, and only then do sizing/cost calculations get real numbers.

## 2. Connection model

- Install on Windows 11: MT5 terminal (from Exness, so the server list is correct), Python 3.11/3.12 64-bit, `pip install MetaTrader5 pandas pyarrow` in a venv. The package ships Windows-only wheels [1].
- `mt5.initialize(path=...)` connects to the local terminal; login can be passed or (preferred) done manually in the terminal so the bot never stores your password. Bot config holds only: terminal path, expected account login (to verify it's connected to the right account), symbol name, magic number [2][3].
- Startup verification sequence (fail = refuse to trade, alert):
  1. `initialize()` succeeds; `terminal_info()` shows connected, trade allowed.
  2. `account_info()` login matches expected account; account is demo unless live explicitly enabled; currency, leverage, margin mode recorded.
  3. `symbol_select(symbol, True)`; `symbol_info(symbol)` returns non-None; spec snapshot saved and diffed against the previous snapshot (spec changes are logged as events — brokers do change swaps/margin).
  4. `symbol_info_tick(symbol)` returns a fresh tick (age check) with ask > bid > 0.
  5. Reconcile open positions/orders with local state before any signal processing.

## 3. Read-only probe specification (first deliverable after approval)

The probe collects and saves, with UTC timestamp:

- `terminal_info()` and `account_info()` (login redacted in any shared copy).
- Full `symbol_info(symbol)._asdict()` — every field, including: `digits`, `point`, `spread`, `spread_float`, `trade_contract_size`, `trade_tick_size`, `trade_tick_value`, `trade_tick_value_profit/loss`, `volume_min/max/step/limit`, `trade_stops_level`, `trade_freeze_level`, `trade_exemode`, `filling_mode`, `swap_mode`, `swap_long`, `swap_short`, `swap_rollover3days`, `margin_initial`, `margin_maintenance`, currency fields, session/trade times where exposed.
- A tick sample (e.g. 10 minutes of `symbol_info_tick` polling) to see live spread and quote frequency.
- History depth check per timeframe (M1, M5, M15, H1, H4, D1): earliest available bar via `copy_rates_from_pos` probing, and tick history depth via `copy_ticks_from` — broker tick history is typically shallow; we measure it instead of guessing.
- Server-time offset measurement: compare tick server time vs local UTC to estimate broker timezone offset, repeated across days to detect DST behaviour.
- Cross-checks: `order_calc_margin` and `order_calc_profit` for a hypothetical 0.01-lot trade (calculation only, no order) to verify tick-value math against the broker's own calculator.

**Acceptance criteria:** probe JSON reviewed together; spec table filled with retrieved values; any field that is zero/missing flagged; symbol name and account type confirmed. No sizing code is finalised before this.

## 4. Data retrieval functions used

| Need | Function | Notes |
|---|---|---|
| Live quote | `symbol_info_tick` | Poll; check tick age; bid/ask/spread derived |
| Recent bars | `copy_rates_from_pos` | Position 0 = forming bar — signals use closed bars only (position ≥ 1) |
| Historical bars | `copy_rates_range` / `copy_rates_from` | Chunked backfill; verify count returned vs requested |
| Historical ticks | `copy_ticks_range` / `copy_ticks_from` | Depth is broker-limited; measure first |
| Account | `account_info` | Equity/balance/margin/free margin each cycle |
| Positions/orders | `positions_get`, `orders_get` | Ground truth for reconciliation |
| History | `history_deals_get`, `history_orders_get` | Fills, commission, swap actually charged |
| Pre-trade check | `order_check`, `order_calc_margin`, `order_calc_profit` | Before every send |
| Execution | `order_send` | Only via TradeExecutor with RiskManager approval |
| Errors | `last_error` | Logged with every failure |

## 5. Execution safety rules

- Every order carries server-side SL and TP at submission. No naked positions, ever.
- `deviation` (max slippage in points) set explicitly and conservatively; filling mode chosen from the symbol's retrieved `filling_mode`, not hardcoded.
- Ambiguous `order_send` result (None/timeout/unexpected retcode): **do not resend**. Reconcile via positions/history first; only if provably absent may the signal be re-evaluated (and by then it will usually have expired).
- Magic number unique to this bot; comment encodes signal_id. Manual trades on the same account are detected, counted toward exposure, never modified by the bot.
- Connection loss: stop new orders, keep polling for reconnection with backoff, alert, full reconciliation on reconnect. Existing SL/TP are server-side and remain active while disconnected.
- The bot never stores the account password; terminal stays logged in by you. If the terminal is logged into the wrong account, startup check refuses to run.

## 6. Questions needed from you before implementation

1. Exness account type: Standard / Standard Cent / Pro / Raw Spread / Zero? (Determines commission structure and symbol suffix.)
2. Do you already have an Exness **demo** account on MT5, or should Phase 2 start by creating one? (Design assumes demo first.)
3. Exact symbol name as shown in your Market Watch (e.g. `XAUUSD` vs a suffixed variant).
4. Is the Windows PC able to stay on during London/New York hours for data collection, or is a Windows VPS already planned?

## Sources

1. PyPI metatrader5 (Windows wheels): https://pypi.org/project/metatrader5/5.0.5370/ (accessed 2026-12-27)
2. MQL5 Reference, Python integration `symbol_info`: https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfo_py (accessed 2026-12-27)
3. MQL5 Python function list: https://www.mql5.com/en/forum/393357/page37 (accessed 2026-12-27)
4. Exness official account pages (spread variability, lot limits): https://www.exness.com/standard-accounts/ · https://www.exness.com/pro-accounts/ (accessed 2026-12-27)
