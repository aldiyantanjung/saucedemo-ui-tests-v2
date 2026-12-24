"""Small pure helpers used by page objects and tests."""

from __future__ import annotations

import re
from decimal import Decimal

_MONEY = re.compile(r"\$\s*([\d,]+(?:\.\d+)?)")


def parse_price(text: str) -> Decimal:
    """Extract the first dollar amount from text such as 'Item total: $55.97'."""
    match = _MONEY.search(text)
    if match is None:
        raise ValueError(f"No price found in: {text!r}")
    return Decimal(match.group(1).replace(",", ""))


def format_price(value: Decimal) -> str:
    """Format a Decimal the way the site displays it, for example '$9.99'."""
    return f"${value:.2f}"
