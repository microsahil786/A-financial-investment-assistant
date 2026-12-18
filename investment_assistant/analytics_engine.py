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


def calculate_cagr_and_twr(
    beginning_value: float,
    ending_value: float,
    years: float,
    subperiod_returns: Sequence[float] | None = None,
) -> Dict[str, Any]:
    """US-22: Compute Compound Annual Growth Rate (CAGR) and Time-Weighted Return (TWR)."""
    if beginning_value <= 0 or ending_value <= 0:
        raise ValidationError("beginning_value and ending_value must be strictly positive.")
    if years <= 0:
        raise ValidationError("years must be strictly positive.")

    cagr = (ending_value / beginning_value) ** (1.0 / years) - 1.0

    twr = None
    annualized_twr = None
    if subperiod_returns is not None:
        if len(subperiod_returns) == 0:
            raise ValidationError("subperiod_returns cannot be an empty sequence when provided.")
        compounded = 1.0
        for r in subperiod_returns:
            if r <= -1.0:
                raise ValidationError("Subperiod return cannot be <= -1.0 (-100%).")
            compounded *= 1.0 + r
        twr = compounded - 1.0
        annualized_twr = (1.0 + twr) ** (1.0 / years) - 1.0

    return {
        "cagr": round(cagr, 6),
        "twr": round(twr, 6) if twr is not None else None,
        "annualized_twr": round(annualized_twr, 6) if annualized_twr is not None else None,
    }

