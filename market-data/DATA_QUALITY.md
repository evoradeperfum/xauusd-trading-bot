# Data Quality
Checks: duplicates, missing candles, invalid OHLC, zero/negative/NaN
prices, invalid spreads, out-of-order, gaps (classified likely market
closure vs missing/interruption), incomplete last candle, abnormal tick
sequences. Output: structured JSON QualityReport. Missing prices are
never filled or invented.
