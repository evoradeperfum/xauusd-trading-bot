"""Historical collection: chunked, incremental, interruption-recoverable.

Uses the existing BrokerGateway only. Collection state in SQLite means an
interrupted run resumes from the last stored timestamp instead of
re-downloading everything.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

from xauusd_bot.domain.types import TIMEFRAME_SECONDS, Timeframe
from xauusd_bot.gateway.base import BrokerGateway
from xauusd_bot.logging_.setup import get_logger
from xauusd_bot.market_data.normalization import dedupe_bars, dedupe_ticks
from xauusd_bot.market_data.quality import QualityReport, validate_bars, validate_ticks
from xauusd_bot.market_data.storage import DatasetMeta, MarketDataStore

log = get_logger("market_data.collector")
CHUNK_DAYS = 30


@dataclass
class CollectionResult:
    symbol: str
    timeframe: str
    records: int
    chunks: int
    resumed_from_ms: int | None
    quality: QualityReport


class HistoricalCollector:
    def __init__(self, gateway: BrokerGateway, store: MarketDataStore,
                 broker: str = "Exness", environment: str = "demo") -> None:
        self._gateway = gateway
        self._store = store
        self._broker = broker
        self._environment = environment

    def collect_bars(self, symbol: str, timeframe: Timeframe,
                     start_ms: int, end_ms: int) -> CollectionResult:
        last = self._store.last_collected_ms(symbol, timeframe.value, self._environment)
        resumed = None
        if last is not None and last >= start_ms:
            resumed = last
            start_ms = last + TIMEFRAME_SECONDS[timeframe] * 1000
        all_bars = []
        chunks = 0
        cursor = start_ms
        chunk_ms = CHUNK_DAYS * 86_400_000
        while cursor <= end_ms:
            chunk_end = min(end_ms, cursor + chunk_ms)
            bars = self._gateway.bars(symbol, timeframe, cursor, chunk_end)
            bars, _ = dedupe_bars(bars)
            if bars:
                self._store.write_bars(bars, self._environment)
                all_bars.extend(bars)
            chunks += 1
            cursor = chunk_end + 1
            log.info("collect_chunk", extra={"fields": {
                "symbol": symbol, "timeframe": timeframe.value, "records": len(bars)}})
        quality = validate_bars(all_bars, timeframe, now_ms=int(time.time() * 1000))
        if all_bars:
            self._store.record_dataset(DatasetMeta(
                broker=self._broker, environment=self._environment, symbol=symbol,
                timeframe=timeframe.value, collected_at_ms=int(time.time() * 1000),
                start_ms=all_bars[0].ts_utc_ms, end_ms=all_bars[-1].ts_utc_ms,
                records=len(all_bars), quality_status=quality.status,
                warnings="; ".join(quality.warnings)))
        return CollectionResult(symbol, timeframe.value, len(all_bars), chunks, resumed, quality)

    def collect_ticks(self, symbol: str, start_ms: int, end_ms: int) -> CollectionResult:
        all_ticks = []
        chunks = 0
        cursor = start_ms
        chunk_ms = 86_400_000  # 1 day per tick chunk (bounded memory)
        while cursor <= end_ms:
            chunk_end = min(end_ms, cursor + chunk_ms)
            ticks = self._gateway.ticks(symbol, cursor, chunk_end)
            ticks, _ = dedupe_ticks(ticks)
            if ticks:
                self._store.write_ticks(ticks, self._environment)
                all_ticks.extend(ticks)
            chunks += 1
            cursor = chunk_end + 1
        quality = validate_ticks(all_ticks)
        return CollectionResult(symbol, "TICKS", len(all_ticks), chunks, None, quality)
