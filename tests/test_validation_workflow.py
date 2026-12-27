"""Phase 3.2 validation workflow tests (fixtures only — not broker proof)."""
from __future__ import annotations

import json
from pathlib import Path

from xauusd_bot.cli import main
from xauusd_bot.domain.types import Bar, Timeframe
from xauusd_bot.market_data.storage import MarketDataStore
from xauusd_bot.research.gate import check_data_gate

BASE = 1_700_000_000_000
STEP = 900_000


def _bars(n: int) -> list[Bar]:
    return [Bar("XAUUSD", Timeframe.M15, BASE + i * STEP, BASE + i * STEP,
                2650.0, 2651.0, 2649.0, 2650.5, tick_volume=100,
                spread_points=25) for i in range(n)]


def test_gate_rejects_insufficient_and_passes_sufficient(tmp_path: Path) -> None:
    store = MarketDataStore(tmp_path / "md")
    store.write_bars(_bars(100), "demo")
    store.close()
    assert check_data_gate(tmp_path / "md").passed is False  # < 5000
    store = MarketDataStore(tmp_path / "md")
    store.write_bars(_bars(6000), "demo")
    store.close()
    result = check_data_gate(tmp_path / "md")
    assert result.passed is True and result.records == 6000


def test_validate_data_reports_status_fields(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    code = main(["validate-data"])
    assert code == 3  # gate failed, no data
    collection = json.loads((tmp_path / "collection_report.json").read_text())
    quality = json.loads((tmp_path / "data_quality_report.json").read_text())
    assert collection["execution_status"] == "failed_no_data"
    assert collection["verification"] == "unverified_no_collection"
    assert quality["execution_status"] == "skipped_no_data"
    assert collection["research_gate"]["passed"] is False


def test_probe_failure_report_status() -> None:
    from xauusd_bot.config.loader import load_config
    from xauusd_bot.gateway.probe import run_probe

    report = run_probe(load_config(None))  # no MT5 package on Linux
    assert report["execution_status"] == "failed"
    assert report["account"] is None  # unverified, not fabricated


def test_windows_script_safety_checks() -> None:
    script = (Path(__file__).parent.parent / "scripts" / "windows_validate.ps1").read_text()
    for required in ("Windows_NT", "terminal64", "import MetaTrader5",
                     "classification", "demo", "XAUUSD", "--days 365",
                     "validate-data", "PROBE FAILED"):
        assert required in script
    assert "password" not in script.lower().replace("no passwords", "")
