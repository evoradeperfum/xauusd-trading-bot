"""Market-data tests with mock gateway — no live account required."""

from __future__ import annotations

from pathlib import Path

import pytest

from xauusd_bot.analysis.datasets import chronological_split
from xauusd_bot.analysis.features import (
    atr,
    bollinger,
    candle_ratios,
    ema,
    macd,
    momentum,
    mtf_trend_alignment,
    returns,
    rolling_volatility,
    rsi,
    sma,
    spread_statistics,
)
from xauusd_bot.analysis.sessions import analyze_sessions, session_of
from xauusd_bot.domain.types import Bar, Tick, Timeframe
from xauusd_bot.market_data.collector import HistoricalCollector
from xauusd_bot.market_data.normalization import (
    dedupe_bars,
    measure_server_offset_ms,
)
from xauusd_bot.market_data.quality import validate_bars, validate_ticks
from xauusd_bot.market_data.storage import MarketDataStore

BASE = 1_700_000_000_000  # fixed epoch ms
STEP = 900_000  # M15


def make_bars(n: int, start: int = BASE, price: float = 2650.0) -> list[Bar]:
    bars = []
    for i in range(n):
        close = price + i * 0.5
        bars.append(Bar(symbol="XAUUSD", timeframe=Timeframe.M15,
                        ts_utc_ms=start + i * STEP, ts_server_raw=start + i * STEP,
                        open=close - 0.25, high=close + 0.5, low=close - 0.5,
                        close=close, tick_volume=100 + i, spread_points=25))
    return bars


class MockGateway:
    def __init__(self, bars: list[Bar]) -> None:
        self._bars = bars
        self.calls = 0

    def bars(self, symbol, timeframe, start_ms, end_ms):
        self.calls += 1
        return [b for b in self._bars if start_ms <= b.ts_utc_ms <= end_ms]

    def ticks(self, symbol, start_ms, end_ms):
        return [Tick("XAUUSD", start_ms, start_ms, 2650.0, 2650.25)]


# normalization / UTC -------------------------------------------------------
def test_server_offset_measurement() -> None:
    samples = [(BASE + 7_200_000, BASE), (BASE + 7_200_100, BASE + 100)]
    assert measure_server_offset_ms(samples) == 7_200_000
    assert measure_server_offset_ms([]) is None


def test_dedupe_bars() -> None:
    bars = make_bars(5)
    deduped, duplicates = dedupe_bars(bars + bars[:2])
    assert len(deduped) == 5 and duplicates == 2


# validation / quality --------------------------------------------------------
def test_validate_bars_clean_and_gaps() -> None:
    assert validate_bars(make_bars(10), Timeframe.M15).status == "clean"
    gapped = make_bars(5) + make_bars(5, start=BASE + 8 * STEP)
    report = validate_bars(gapped, Timeframe.M15)
    assert report.missing_candles == 3
    assert report.gaps and report.status == "gaps_present"


def test_validate_bars_invalid_ohlc_and_prices() -> None:
    bad = [Bar("XAUUSD", Timeframe.M15, BASE, BASE, 100, 90, 110, 100),
           Bar("XAUUSD", Timeframe.M15, BASE + STEP, BASE + STEP, -1, 1, 1, 1)]
    report = validate_bars(bad, Timeframe.M15)
    assert report.invalid_ohlc == 1 and report.invalid_prices == 1
    assert report.status == "issues_found"


def test_validate_ticks() -> None:
    ticks = [Tick("XAUUSD", BASE, BASE, 2650.0, 2650.25),
             Tick("XAUUSD", BASE, BASE, 2650.0, 2650.25),
             Tick("XAUUSD", BASE - 1000, BASE, 2651.0, 2650.0)]
    report = validate_ticks(ticks)
    assert report.duplicates == 1 and report.invalid_spreads == 1
    assert report.out_of_order == 1


# storage / collector -----------------------------------------------------------
def test_parquet_sqlite_roundtrip_and_incremental(tmp_path: Path) -> None:
    store = MarketDataStore(tmp_path / "md")
    gateway = MockGateway(make_bars(100))
    collector = HistoricalCollector(gateway, store, environment="demo")
    result = collector.collect_bars("XAUUSD", Timeframe.M15, BASE, BASE + 99 * STEP)
    assert result.records == 100 and result.quality.status == "clean"
    read = store.read_bars("XAUUSD", Timeframe.M15, "demo", BASE, BASE + 99 * STEP)
    assert len(read) == 100 and read[0].close == 2650.0
    assert store.datasets()[0]["environment"] == "demo"
    # Incremental: second run over same range downloads nothing new.
    again = collector.collect_bars("XAUUSD", Timeframe.M15, BASE, BASE + 99 * STEP)
    assert again.records == 0 and again.resumed_from_ms == BASE + 99 * STEP
    # Environment separation: real partition is empty.
    assert store.read_bars("XAUUSD", Timeframe.M15, "real", BASE, BASE + 99 * STEP) == []
    store.close()


def test_interrupted_collection_resumes(tmp_path: Path) -> None:
    store = MarketDataStore(tmp_path / "md")
    bars = make_bars(50)
    collector = HistoricalCollector(MockGateway(bars), store, environment="demo")
    first = collector.collect_bars("XAUUSD", Timeframe.M15, BASE, BASE + 24 * STEP)
    assert first.records == 25
    # Simulate interruption then resume over the full range.
    second = collector.collect_bars("XAUUSD", Timeframe.M15, BASE, BASE + 49 * STEP)
    assert second.records == 25
    assert len(store.read_bars("XAUUSD", Timeframe.M15, "demo", BASE, BASE + 49 * STEP)) == 50
    store.close()


def test_tick_collection_storage(tmp_path: Path) -> None:
    store = MarketDataStore(tmp_path / "md")
    collector = HistoricalCollector(MockGateway([]), store, environment="demo")
    result = collector.collect_ticks("XAUUSD", BASE, BASE + 1000)
    assert result.records >= 1
    store.close()


# features ----------------------------------------------------------------------
def test_feature_known_values() -> None:
    closes = [float(i) for i in range(1, 31)]
    assert sma(closes, 5)[4] == 3.0
    assert sma(closes, 5)[3] is None  # warm-up
    assert ema([10.0] * 30, 10)[-1] == pytest.approx(10.0)
    assert rsi([float(i) for i in range(30)], 14)[-1] == 100.0
    line, signal, hist = macd([100.0] * 60)
    assert line[-1] == pytest.approx(0.0) and signal[-1] == pytest.approx(0.0)
    upper, middle, lower = bollinger([100.0] * 30)
    assert upper[-1] == middle[-1] == lower[-1] == 100.0
    assert returns([100.0, 110.0])[1] == pytest.approx(0.0953102, abs=1e-6)
    assert momentum(closes, 10)[-1] == 10.0
    assert rolling_volatility([100.0] * 30)[-1] == 0.0
    bars = make_bars(30)
    assert atr(bars, 14)[-1] is not None and atr(bars, 14)[0] is None
    ratios = candle_ratios(bars[0])
    assert 0 <= ratios["body_ratio"] <= 1
    assert spread_statistics(bars)["mean"] == 25.0


def test_no_lookahead() -> None:
    closes = [100.0 + i for i in range(40)]
    full = sma(closes, 10)
    truncated = sma(closes[:25], 10)
    # Past feature values must not change when future data is added.
    assert full[:25] == truncated
    full_rsi = rsi(closes, 14)
    assert full_rsi[:25] == rsi(closes[:25], 14)


def test_mtf_alignment_and_sessions() -> None:
    bars = make_bars(30)
    alignment = mtf_trend_alignment({"M15": bars, "H1": bars})
    assert alignment == {"M15": 1, "H1": 1}
    assert "london" in session_of(BASE - (BASE % 86_400_000) + 10 * 3_600_000)
    stats = analyze_sessions(bars)
    assert {s.session for s in stats} >= {"asian", "london", "new_york"}


def test_chronological_split_no_leakage() -> None:
    bars = make_bars(100)
    split = chronological_split(bars, 0.6, 0.2, embargo_bars=5)
    assert len(split.train) == 60
    assert split.train[-1].ts_utc_ms < split.validation[0].ts_utc_ms
    assert split.validation[-1].ts_utc_ms < split.test[0].ts_utc_ms
    with pytest.raises(ValueError):
        chronological_split(list(reversed(bars)))
