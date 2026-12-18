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


def calculate_sharpe_and_sortino(
    returns: Sequence[float],
    risk_free_annual: float = 0.04,
    periods_per_year: int = 252,
) -> Dict[str, Any]:
    """US-24: Compute annualized Sharpe and Sortino risk-adjusted performance ratios."""
    if not isinstance(returns, (list, tuple)) or len(returns) < 2:
        raise ValidationError("returns must contain at least 2 observations.")
    if periods_per_year <= 0:
        raise ValidationError("periods_per_year must be positive.")
    if risk_free_annual < -0.05 or risk_free_annual > 0.25:
        raise ValidationError("risk_free_annual must be between -0.05 and 0.25.")

    period_rf = (1.0 + risk_free_annual) ** (1.0 / periods_per_year) - 1.0
    excess = [r - period_rf for r in returns]
    avg_excess = _mean(excess)

    total_std = _sample_std(returns)
    sharpe = (avg_excess / total_std) * math.sqrt(periods_per_year) if total_std > 1e-12 else 0.0

    downside_sq = [min(0.0, e) ** 2 for e in excess]
    downside_dev = math.sqrt(sum(downside_sq) / len(excess))
    if downside_dev > 1e-12:
        sortino = (avg_excess / downside_dev) * math.sqrt(periods_per_year)
    elif avg_excess > 0:
        sortino = 10.0  # Capped high score when no downside volatility exists
    else:
        sortino = 0.0

    if sharpe >= 1.5:
        rating = "EXCELLENT"
    elif sharpe >= 1.0:
        rating = "GOOD"
    elif sharpe >= 0.5:
        rating = "ACCEPTABLE"
    else:
        rating = "POOR"

    return {
        "sharpe_ratio": round(sharpe, 4),
        "sortino_ratio": round(sortino, 4),
        "risk_adjusted_rating": rating,
    }

