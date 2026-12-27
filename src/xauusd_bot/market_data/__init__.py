"""Market data: collection, normalization, validation, storage, quality."""

from xauusd_bot.market_data.base import HistoricalDataService, MarketDataService
from xauusd_bot.market_data.collector import CollectionResult, HistoricalCollector
from xauusd_bot.market_data.quality import QualityReport, validate_bars, validate_ticks
from xauusd_bot.market_data.storage import DatasetMeta, MarketDataStore

__all__ = [
    "CollectionResult", "DatasetMeta", "HistoricalCollector",
    "HistoricalDataService", "MarketDataService", "MarketDataStore",
    "QualityReport", "validate_bars", "validate_ticks",
]
