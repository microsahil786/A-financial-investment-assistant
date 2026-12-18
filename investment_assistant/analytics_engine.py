"""Member 3 Module: Risk Analytics, Performance Attribution, and Valuation.

Implements User Stories US-21 through US-30.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Sequence

from investment_assistant.models import SHOCK_SCENARIOS, ValidationError


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def _sample_std(values: Sequence[float]) -> float:
    if len(values) < 2:
        return 0.0
    avg = _mean(values)
    variance = sum((x - avg) ** 2 for x in values) / (len(values) - 1)
    return math.sqrt(variance)


def calculate_periodic_returns(
    prices: Sequence[float],
    use_log: bool = False,
) -> Dict[str, Any]:
    """US-21: Compute simple or log periodic returns and cumulative return."""
    if not isinstance(prices, (list, tuple)) or len(prices) < 2:
        raise ValidationError("prices must contain at least 2 price observations.")
    for price in prices:
        if price <= 0:
            raise ValidationError("All prices must be strictly positive.")

    periodic: List[float] = []
    for idx in range(1, len(prices)):
        prev_p = prices[idx - 1]
        curr_p = prices[idx]
        if use_log:
            periodic.append(round(math.log(curr_p / prev_p), 6))
        else:
            periodic.append(round((curr_p - prev_p) / prev_p, 6))

    cumulative_return = round((prices[-1] / prices[0]) - 1.0, 6)
    return {
        "return_type": "LOG" if use_log else "SIMPLE",
        "periodic_returns": periodic,
        "cumulative_return": cumulative_return,
        "periods": len(periodic),
    }

