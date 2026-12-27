# Strategy Implementation
`src/xauusd_bot/research/`: gate, setups (ATR SL, ≥1:2 RR validation,
confidence=None until calibrated), structure (causal swings confirmed
at i+strength, BOS/CHoCH), strategies (trend following EMA pullback,
breakout consolidation+ATR, mean reversion RSI+Bollinger+vol filter,
market structure BOS), mtf (closed-bar-only HTF trend, M5–H4, M15
primary). Session windows provisional UTC conventions until validated
against broker data. No execution path, no martingale/grid, sizing
never increases after losses, no hardcoded pip/spec values.
