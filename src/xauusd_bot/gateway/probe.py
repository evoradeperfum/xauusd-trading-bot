"""Read-only probe report generation (Implementation Step 2).

Connects, validates the demo account, discovers/validates the exact target
symbol, and returns a structured JSON-serialisable report. Sensitive account
information is masked. No orders are placed; no settings are changed.
"""

from __future__ import annotations

import dataclasses
from datetime import UTC, datetime
from typing import Any

from xauusd_bot.config.models import AppConfig
from xauusd_bot.domain.errors import GatewayError, SymbolNotFoundError
from xauusd_bot.gateway.mt5_adapter import ReadOnlyMT5Gateway, mask_login
from xauusd_bot.gateway.validation import validate_account, validate_symbol
from xauusd_bot.logging_.setup import get_logger

log = get_logger("gateway.probe")


def run_probe(config: AppConfig, gateway: ReadOnlyMT5Gateway | None = None) -> dict[str, Any]:
    target_symbol = config.symbol.name or "XAUUSD"
    report: dict[str, Any] = {
        "report": "mt5_readonly_probe",
        "timestamp_utc": datetime.now(tz=UTC).isoformat(),
        "mode": "read_only",
        "execution_status": "pending",
        "target_symbol": target_symbol,
        "connection": {"status": "not_started"},
        "account": None,
        "broker": None,
        "symbol": None,
        "validation": [],
        "errors": [],
        "warnings": [],
    }
    gw = gateway or ReadOnlyMT5Gateway(config)
    try:
        terminal = gw.connect()
        report["connection"] = {
            "status": "connected",
            "terminal_connected": terminal.connected,
            "trade_allowed": terminal.trade_allowed,
            "terminal_build": terminal.build,
            "terminal_name": terminal.name,
        }
        report["broker"] = {"company": terminal.company}

        account = gw.account()  # raises unless confirmed demo (fail closed)
        report["account"] = {
            "login_masked": mask_login(account.login),
            "classification": account.classification,
            "server": account.server,
            "company": account.company,
            "currency": account.currency,
            "leverage": account.leverage,
            "balance": account.balance,
            "equity": account.equity,
            "margin": account.margin,
            "free_margin": account.free_margin,
            "margin_level": account.margin_level,
            "trade_allowed": account.trade_allowed,
            "trade_expert_allowed": account.trade_expert_allowed,
        }
        report["broker"] = {"company": account.company or terminal.company, "server": account.server}
        report["validation"] += [
            dataclasses.asdict(c)
            for c in validate_account(account, expect_demo=config.account.expect_demo)
        ]

        try:
            spec = gw.symbol_spec(target_symbol)
        except SymbolNotFoundError as exc:
            report["errors"].append(str(exc))
            report["gold_candidates"] = [dataclasses.asdict(r) for r in gw.gold_candidates()]
            report["connection"]["status"] = "connected_symbol_missing"
            report["execution_status"] = "failed"
            return report

        tick = gw.tick(target_symbol)
        spec_dict = dataclasses.asdict(spec)
        spec_dict.pop("raw", None)  # raw dump stays local; report carries validated fields
        spec_dict["spread_price"] = tick.ask - tick.bid
        report["symbol"] = spec_dict
        report["validation"] += [dataclasses.asdict(c) for c in validate_symbol(spec, tick)]
        if spec.name != target_symbol:
            report["warnings"].append(
                f"Resolved symbol {spec.name!r} differs from target {target_symbol!r}."
            )
        report["connection"]["status"] = "ok"
        report["execution_status"] = "succeeded"
        log.info(
            "probe_completed",
            extra={"fields": {"symbol": spec.name, "classification": account.classification}},
        )
        return report
    except GatewayError as exc:
        report["connection"]["status"] = "failed"
        report["execution_status"] = "failed"
        report["errors"].append(f"{type(exc).__name__}: {exc}")
        log.error("probe_failed", extra={"fields": {"error": type(exc).__name__}})
        return report
    finally:
        gw.disconnect()
