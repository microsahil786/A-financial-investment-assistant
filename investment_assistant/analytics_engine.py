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


def score_asset_fundamentals(
    pe_ratio: float,
    pb_ratio: float,
    roe: float,
    debt_to_equity: float,
    dividend_yield: float,
) -> Dict[str, Any]:
    """US-27: Score an asset's fundamental attractiveness (0-100) and valuation label."""
    if pe_ratio < 0 or pb_ratio < 0 or debt_to_equity < 0 or dividend_yield < 0:
        raise ValidationError("Valuation ratios and dividend_yield cannot be negative.")
    if roe < -1.0 or roe > 2.0:
        raise ValidationError("roe must be between -1.0 and 2.0.")

    score = 0
    if 0 < pe_ratio <= 15:
        score += 25
    elif 0 < pe_ratio <= 25:
        score += 15
    elif pe_ratio > 0:
        score += 5

    if 0 < pb_ratio <= 1.5:
        score += 20
    elif 0 < pb_ratio <= 3.0:
        score += 12
    elif pb_ratio > 0:
        score += 4

    if roe >= 0.18:
        score += 25
    elif roe >= 0.10:
        score += 15
    elif roe > 0:
        score += 5

    if debt_to_equity <= 0.5:
        score += 15
    elif debt_to_equity <= 1.2:
        score += 8

    if dividend_yield >= 0.03:
        score += 15
    elif dividend_yield >= 0.01:
        score += 8

    if score >= 70:
        label = "UNDERVALUED"
    elif score >= 45:
        label = "FAIR"
    else:
        label = "OVERVALUED"

    return {"fundamental_score": score, "valuation_label": label}

