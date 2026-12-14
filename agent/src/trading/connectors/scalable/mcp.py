"""Scalable Capital read arguments from the tools/list reported in issue #1367.

See https://github.com/HKUDS/Vibe-Trading/issues/1367#issuecomment-7680039816.
Portfolio selection is optional. Quotes require a single ISIN. No open-order
read is available, and these request mappings imply no holdings normalization.
"""

from __future__ import annotations

import re
from typing import Any

_REMOTE_TOOL_NAMES = {
    "account": "get_portfolio_overview",
    "positions": "get_portfolio_holdings",
    "quote": "get_security_quote",
}

_PORTFOLIO_KEYS = ("portfolioId", "portfolio_id", "account_number", "account")


def remote_tool_name(operation: str) -> str | None:
    """Return the Scalable remote tool name for a generic read operation."""
    return _REMOTE_TOOL_NAMES.get(operation)


def portfolio_arguments(arguments: dict[str, Any]) -> dict[str, str]:
    """Forward only an explicit portfolio selector."""
    for key in _PORTFOLIO_KEYS:
        value = arguments.get(key)
        if isinstance(value, str) and value.strip():
            return {"portfolioId": value.strip()}
    return {}


def _quote_isin(arguments: dict[str, Any]) -> str:
    error = "Scalable quotes require one ISIN. Tickers and batches are unsupported."
    # Generic quote callers may supply the same identifier in both forms.
    values = [arguments[key] for key in ("isin", "symbol") if key in arguments]
    if "symbols" in arguments:
        symbols = arguments["symbols"]
        if not isinstance(symbols, list) or len(symbols) != 1:
            raise ValueError(error)
        values.extend(symbols)
    if not values or not all(isinstance(value, str) for value in values):
        raise ValueError(error)
    identifiers = {value.strip().upper() for value in values}
    if len(identifiers) != 1:
        raise ValueError(error)
    isin = identifiers.pop()
    if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", isin):
        raise ValueError(error)
    return isin


def remote_arguments(operation: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Normalize generic arguments for a Scalable remote MCP operation."""
    if operation in ("account", "positions"):
        return portfolio_arguments(arguments)
    if operation == "quote":
        return {"isin": _quote_isin(arguments), **portfolio_arguments(arguments)}
    return {}
