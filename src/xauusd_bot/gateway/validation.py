"""Broker specification validation (fail closed, exact reasons).

Values are always retrieved from MT5; this module only checks coherence.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from xauusd_bot.domain.types import AccountState, SymbolSpec, Tick

# ENUM_SYMBOL_TRADE_MODE: 0 disabled, 1 long only, 2 short only, 3 close only, 4 full
TRADE_MODE_FULL = 4


@dataclass(frozen=True)
class ValidationCheck:
    name: str
    passed: bool
    detail: str = ""


def _positive_finite(name: str, value: float) -> ValidationCheck:
    ok = isinstance(value, (int, float)) and math.isfinite(value) and value > 0
    return ValidationCheck(name, ok, f"{name}={value!r}" + ("" if ok else " (must be positive and finite)"))


def validate_account(account: AccountState, *, expect_demo: bool = True) -> list[ValidationCheck]:
    checks = [
        ValidationCheck(
            "account_is_demo",
            account.classification == "demo" and account.is_demo,
            f"classification={account.classification!r}",
        )
        if expect_demo
        else ValidationCheck("account_classification_known", account.classification != "unknown",
                             f"classification={account.classification!r}"),
        ValidationCheck("account_currency_present", bool(account.currency), account.currency),
        ValidationCheck("account_leverage_positive", account.leverage > 0, f"leverage={account.leverage}"),
        ValidationCheck(
            "account_balances_finite",
            all(math.isfinite(v) for v in (account.balance, account.equity, account.margin, account.free_margin)),
            "balance/equity/margin/free_margin must be finite",
        ),
    ]
    return checks


def validate_symbol(spec: SymbolSpec, tick: Tick) -> list[ValidationCheck]:
    checks: list[ValidationCheck] = [
        ValidationCheck("symbol_name_present", bool(spec.name), spec.name),
        ValidationCheck("symbol_visible_or_selected", spec.visible or spec.select,
                        f"visible={spec.visible} select={spec.select}"),
        _positive_finite("bid", tick.bid),
        _positive_finite("ask", tick.ask),
        ValidationCheck("ask_not_below_bid", tick.ask >= tick.bid, f"bid={tick.bid} ask={tick.ask}"),
        ValidationCheck("digits_non_negative", spec.digits >= 0, f"digits={spec.digits}"),
        _positive_finite("point", spec.point),
        _positive_finite("tick_size", spec.tick_size),
        _positive_finite("tick_value", spec.tick_value),
        _positive_finite("contract_size", spec.contract_size),
        _positive_finite("volume_min", spec.volume_min),
        _positive_finite("volume_max", spec.volume_max),
        _positive_finite("volume_step", spec.volume_step),
        ValidationCheck(
            "volume_min_not_above_max",
            spec.volume_min <= spec.volume_max,
            f"min={spec.volume_min} max={spec.volume_max}",
        ),
        ValidationCheck(
            "volume_step_coherent",
            spec.volume_step > 0
            and spec.volume_step <= spec.volume_min
            and _is_multiple(spec.volume_min, spec.volume_step)
            and _is_multiple(spec.volume_max, spec.volume_step),
            f"min={spec.volume_min} max={spec.volume_max} step={spec.volume_step}",
        ),
        ValidationCheck("stops_level_non_negative", spec.stops_level_points >= 0,
                        f"stops_level={spec.stops_level_points}"),
        ValidationCheck("freeze_level_non_negative", spec.freeze_level_points >= 0,
                        f"freeze_level={spec.freeze_level_points}"),
        ValidationCheck(
            "symbol_tradable",
            spec.trade_mode == TRADE_MODE_FULL,
            f"trade_mode={spec.trade_mode} (4=full; 0=disabled,1=long only,2=short only,3=close only)",
        ),
        ValidationCheck(
            "swap_values_finite",
            math.isfinite(spec.swap_long) and math.isfinite(spec.swap_short),
            f"swap_long={spec.swap_long} swap_short={spec.swap_short} swap_mode={spec.swap_mode}",
        ),
    ]
    return checks


def _is_multiple(value: float, step: float) -> bool:
    if step <= 0:
        return False
    ratio = value / step
    return math.isfinite(ratio) and abs(ratio - round(ratio)) < 1e-6


def all_passed(checks: list[ValidationCheck]) -> bool:
    return all(c.passed for c in checks)


def failed(checks: list[ValidationCheck]) -> list[ValidationCheck]:
    return [c for c in checks if not c.passed]
