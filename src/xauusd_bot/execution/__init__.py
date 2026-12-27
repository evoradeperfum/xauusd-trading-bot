"""Execution service interface. Disabled in Step 1 by design."""

from xauusd_bot.execution.base import DisabledExecutionService, ExecutionService

__all__ = ["DisabledExecutionService", "ExecutionService"]
