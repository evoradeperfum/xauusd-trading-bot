# Feature Definitions
SMA, EMA (SMA-seeded), Wilder RSI, Wilder ATR, MACD 12/26/9, Bollinger
20/2σ (population), log returns, rolling volatility (σ of log returns),
momentum, rolling high/low, candle body/wick ratios, spread statistics,
multi-timeframe trend alignment (close vs SMA sign). All causal: value
at i uses bars[0..i] only; warm-up = None. Session windows are
configurable UTC research conventions, not verified broker sessions;
DST shifts London/NY local times — adjust windows per period.
