"""Command-line interface (doc 08, section 1).

Step 1 implemented the command structure, ``status``, ``stop``, and a
read-only ``run`` heartbeat loop. Step 2 adds ``probe``: a strictly
read-only MT5 connection that validates the demo account and exact symbol
specifications. Later-step commands report that they are not implemented
yet. Nothing here places or simulates orders.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from xauusd_bot import __version__
from xauusd_bot.app.health import read_heartbeat
from xauusd_bot.app.lifecycle import Application
from xauusd_bot.config.loader import ConfigError, load_config
from xauusd_bot.config.models import AppConfig
from xauusd_bot.logging_.setup import setup_logging

_NOT_YET = {
    "measure": "Step 4 (data validation, storage, measurement)",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="xauusd-bot",
        description="XAUUSD trading bot (read-only MT5 probe; no strategy, no execution)",
    )
    parser.add_argument("--version", action="version", version=f"xauusd-bot {__version__}")
    parser.add_argument("--config", type=Path, default=None, help="Path to TOML config file")
    sub = parser.add_subparsers(dest="command", required=True)

    for name, help_text in [
        ("status", "Show heartbeat/health state"),
        ("measure", "Measurement reports (Step 4, not implemented yet)"),

        ("stop", "Request graceful shutdown via stop file"),
    ]:
        sub.add_parser(name, help=help_text)

    validate = sub.add_parser(
        "validate-data", help="Write collection/quality/gate reports from stored data")
    validate.add_argument("--timeframe", default="M15",
                          choices=["M1", "M5", "M15", "M30", "H1", "H4", "D1"])
    validate.add_argument("--environment", default="demo", choices=["demo", "real"])

    backtest = sub.add_parser(
        "backtest", help="Strategy research backtest (gated on genuine data)")
    backtest.add_argument("--timeframe", default="M15",
                          choices=["M1", "M5", "M15", "M30", "H1", "H4", "D1"])
    backtest.add_argument("--environment", default="demo", choices=["demo", "real"])

    collect = sub.add_parser(
        "collect", help="Collect historical bars/ticks (read-only, Windows MT5)")
    collect.add_argument("--symbol", default=None)
    collect.add_argument("--timeframe", default="M15",
                         choices=["M1", "M5", "M15", "M30", "H1", "H4", "D1", "TICKS"])
    collect.add_argument("--days", type=int, default=30)

    probe = sub.add_parser(
        "probe", help="Read-only MT5 connection + demo/symbol validation report (Step 2)"
    )
    probe.add_argument(
        "--output", type=Path, default=Path("probe_report.json"),
        help="Where to write the JSON report (default: probe_report.json)",
    )

    run = sub.add_parser("run", help="Run the application loop (read-only)")
    run.add_argument("--mode", choices=["readonly"], default="readonly")
    run.add_argument(
        "--duration-seconds",
        type=float,
        default=None,
        help="Stop automatically after N seconds (testing/smoke runs)",
    )
    return parser


def _load(args: argparse.Namespace) -> AppConfig:
    return load_config(args.config)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = _load(args)
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2

    if args.command in _NOT_YET:
        print(
            f"'{args.command}' is not implemented in Step 1; it belongs to {_NOT_YET[args.command]}. "
            "No MT5 connection was made and no order path exists.",
            file=sys.stderr,
        )
        return 2

    if args.command == "validate-data":
        setup_logging(config.logging)
        from datetime import UTC, datetime
        from pathlib import Path as _Path

        from xauusd_bot.domain.types import Timeframe
        from xauusd_bot.market_data.quality import validate_bars
        from xauusd_bot.market_data.storage import MarketDataStore
        from xauusd_bot.research.gate import check_data_gate

        root = _Path(config.data.directory) / "market_data"
        tf = Timeframe(args.timeframe)
        gate = check_data_gate(root, timeframe=tf, environment=args.environment)
        bars = []
        datasets = []
        if root.is_dir():
            store = MarketDataStore(root)
            try:
                bars = store.read_bars("XAUUSD", tf, args.environment, 0, 2**62)
                datasets = store.datasets()
            finally:
                store.close()
        quality = validate_bars(bars, tf)
        def _iso(ms):
            return datetime.fromtimestamp(ms / 1000, tz=UTC).isoformat() if ms else None
        collection = {
            "execution_status": "succeeded" if bars else "failed_no_data",
            "verification": "genuine_stored_data" if bars else "unverified_no_collection",
            "symbol": "XAUUSD", "timeframe": tf.value,
            "environment": args.environment, "total_bars": len(bars),
            "first_candle_utc": _iso(bars[0].ts_utc_ms) if bars else None,
            "last_candle_utc": _iso(bars[-1].ts_utc_ms) if bars else None,
            "datasets_provenance": datasets,
            "timestamp_normalization": "measured server offset at collection; raw preserved",
            "research_gate": gate.to_dict(),
        }
        _Path("collection_report.json").write_text(json.dumps(collection, indent=2))
        quality_dict = quality.to_dict()
        quality_dict["execution_status"] = "succeeded" if bars else "skipped_no_data"
        _Path("data_quality_report.json").write_text(
            json.dumps(quality_dict, indent=2))
        print(json.dumps(collection, indent=2))
        return 0 if gate.passed else 3

    if args.command == "backtest":
        setup_logging(config.logging)
        from pathlib import Path as _Path

        from xauusd_bot.domain.types import Timeframe
        from xauusd_bot.market_data.storage import MarketDataStore
        from xauusd_bot.research.backtest import run_backtest
        from xauusd_bot.research.gate import check_data_gate
        from xauusd_bot.research.metrics import compute_metrics, rank_strategies
        from xauusd_bot.research.strategies import all_strategies

        root = _Path(config.data.directory) / "market_data"
        gate = check_data_gate(root, timeframe=Timeframe(args.timeframe),
                               environment=args.environment)
        print(json.dumps({"data_gate": gate.to_dict()}, indent=2))
        if not gate.passed:
            print("Research pipeline stopped at the data validation gate. "
                  "No performance results produced.", file=sys.stderr)
            return 3
        store = MarketDataStore(root)
        try:
            bars = store.read_bars("XAUUSD", Timeframe(args.timeframe),
                                   args.environment, 0, 2**62)
        finally:
            store.close()
        metrics = [compute_metrics(run_backtest(s, bars)) for s in all_strategies()]
        print(json.dumps({"ranked_out_of_sample_pending":
                          [m.to_dict() for m in rank_strategies(metrics)]},
                         indent=2, default=str))
        return 0

    if args.command == "collect":
        setup_logging(config.logging)
        import time as _time
        from pathlib import Path as _Path

        from xauusd_bot.domain.types import Timeframe
        from xauusd_bot.gateway.mt5_adapter import ReadOnlyMT5Gateway
        from xauusd_bot.market_data.collector import HistoricalCollector
        from xauusd_bot.market_data.normalization import sample_offset
        from xauusd_bot.market_data.storage import MarketDataStore

        symbol = args.symbol or config.symbol.name or "XAUUSD"
        gateway = ReadOnlyMT5Gateway(config)
        try:
            gateway.connect()
            account = gateway.account()  # demo-only, fail closed
            gateway.symbol_spec(symbol)  # exact symbol, no substitution
            gateway.server_offset_ms = sample_offset(gateway, symbol)
            store = MarketDataStore(_Path(config.data.directory) / "market_data")
            collector = HistoricalCollector(gateway, store, environment=account.classification)
            end_ms = int(_time.time() * 1000)
            if args.timeframe != "TICKS":
                from xauusd_bot.domain.types import TIMEFRAME_SECONDS
                step = TIMEFRAME_SECONDS[Timeframe(args.timeframe)] * 1000
                end_ms = (end_ms // step) * step - 1  # exclude incomplete candle
            start_ms = end_ms - args.days * 86_400_000
            if args.timeframe == "TICKS":
                result = collector.collect_ticks(symbol, start_ms, end_ms)
            else:
                result = collector.collect_bars(
                    symbol, Timeframe(args.timeframe), start_ms, end_ms)
            print(json.dumps({
                "symbol": result.symbol, "timeframe": result.timeframe,
                "records": result.records, "chunks": result.chunks,
                "resumed_from_ms": result.resumed_from_ms,
                "server_offset_ms": gateway.server_offset_ms,
                "quality": result.quality.to_dict(),
            }, indent=2))
            return 0
        except Exception as exc:
            print(f"Collection failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 2
        finally:
            gateway.disconnect()

    if args.command == "probe":
        setup_logging(config.logging)
        from xauusd_bot.gateway.probe import run_probe

        report = run_probe(config)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        print(json.dumps(report, indent=2, default=str))
        print(f"Report written to {args.output}", file=sys.stderr)
        return 0 if report["connection"]["status"] == "ok" else 2

    if args.command == "status":
        heartbeat = read_heartbeat(config.app.heartbeat_file)
        if heartbeat is None:
            print(json.dumps({"state": "not_running", "heartbeat_file": str(config.app.heartbeat_file)}))
            return 0
        print(
            json.dumps(
                {
                    "state": heartbeat.state,
                    "mode": heartbeat.mode,
                    "pid": heartbeat.pid,
                    "heartbeat_age_ms": heartbeat.age_ms(),
                }
            )
        )
        return 0

    if args.command == "stop":
        config.app.stop_file.parent.mkdir(parents=True, exist_ok=True)
        config.app.stop_file.write_text("stop requested\n", encoding="utf-8")
        print(f"Stop requested via {config.app.stop_file}")
        return 0

    if args.command == "run":
        setup_logging(config.logging)
        app = Application(config, mode=args.mode)
        return app.run(duration_seconds=args.duration_seconds)

    return 2  # pragma: no cover - argparse enforces the command set


if __name__ == "__main__":
    raise SystemExit(main())
