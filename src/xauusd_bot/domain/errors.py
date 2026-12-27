"""Error taxonomy (phase2-architecture/08, section 3).

Every gateway failure is one of these types — never ``None``-as-error.
"""


class GatewayError(Exception):
    """Base class for all broker-gateway failures."""

    def __init__(self, message: str, *, broker_code: int | None = None) -> None:
        super().__init__(message)
        self.broker_code = broker_code


class NotConnectedError(GatewayError):
    """Terminal not connected or gateway used before connect()."""


class WrongAccountError(GatewayError):
    """Connected account does not match the configured expectation."""


class SymbolNotFoundError(GatewayError):
    """Configured/discovered symbol does not exist on this account."""


class SpecInvalidError(GatewayError):
    """Retrieved contract specification failed validation."""


class StaleDataError(GatewayError):
    """Latest tick/bar is older than the configured threshold."""


class MarketClosedError(GatewayError):
    """Symbol is not in a tradable session (or session state is uncertain)."""


class BrokerRejectedError(GatewayError):
    """Broker rejected a request with a retcode."""


class AmbiguousResultError(GatewayError):
    """Send outcome unknown. Reconcile first; never blind-retry."""
