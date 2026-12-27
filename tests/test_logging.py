import json
from pathlib import Path

from xauusd_bot.config.models import AppConfig
from xauusd_bot.logging_.setup import get_logger, setup_logging


def test_structured_json_record(config: AppConfig) -> None:
    setup_logging(config.logging)
    get_logger("test").info("hello_event", extra={"fields": {"answer": 42}})
    log_file = Path(config.logging.directory) / "xauusd_bot.log"
    record = json.loads(log_file.read_text(encoding="utf-8").strip().splitlines()[-1])
    assert record["event"] == "hello_event"
    assert record["level"] == "INFO"
    assert record["logger"] == "xauusd_bot.test"
    assert record["answer"] == 42
    assert "ts_utc" in record


def test_log_rotation(config: AppConfig) -> None:
    config.logging.max_bytes = 1024
    config.logging.backup_count = 2
    setup_logging(config.logging)
    logger = get_logger("rotation")
    for i in range(100):
        logger.info("padding_event", extra={"fields": {"i": i, "pad": "x" * 100}})
    rotated = list(Path(config.logging.directory).glob("xauusd_bot.log.*"))
    assert rotated, "expected at least one rotated log file"
