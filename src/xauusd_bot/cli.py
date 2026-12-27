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
    "collect": "Step 3 (historical data collector)",
    "measure": "Step 4 (data validation, storage, measurement)",
    "backtest": "Steps 5/8 (simulation broker, backtesting)",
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
        ("collect", "Historical/live data collection (Step 3, not implemented yet)"),
        ("measure", "Measurement reports (Step 4, not implemented yet)"),
        ("backtest", "Backtest replay (Steps 5/8, not implemented yet)"),
        ("stop", "Request graceful shutdown via stop file"),
    ]:
        sub.add_parser(name, help=help_text)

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
