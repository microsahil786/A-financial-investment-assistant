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


def compute_beta_and_alpha(
    portfolio_returns: Sequence[float],
    benchmark_returns: Sequence[float],
    risk_free_annual: float = 0.04,
    periods_per_year: int = 12,
) -> Dict[str, Any]:
    """US-26: Compute portfolio Beta and annualized Jensen's Alpha vs benchmark."""
    if len(portfolio_returns) < 3 or len(portfolio_returns) != len(benchmark_returns):
        raise ValidationError("Return series must have identical length >= 3.")
    if periods_per_year <= 0:
        raise ValidationError("periods_per_year must be positive.")

    mean_p = _mean(portfolio_returns)
    mean_b = _mean(benchmark_returns)
    cov = sum(
        (p - mean_p) * (b - mean_b) for p, b in zip(portfolio_returns, benchmark_returns)
    ) / (len(portfolio_returns) - 1)
    var_b = sum((b - mean_b) ** 2 for b in benchmark_returns) / (len(benchmark_returns) - 1)

    if var_b <= 1e-12:
        raise ValidationError("Benchmark variance is zero; beta is undefined.")

    beta = cov / var_b
    period_rf = (1.0 + risk_free_annual) ** (1.0 / periods_per_year) - 1.0
    period_alpha = (mean_p - period_rf) - beta * (mean_b - period_rf)
    annual_alpha = period_alpha * periods_per_year

    if beta > 1.15:
        sensitivity = "AGGRESSIVE"
    elif beta < 0.85:
        sensitivity = "DEFENSIVE"
    else:
        sensitivity = "MARKET_NEUTRAL"

    return {
        "beta": round(beta, 4),
        "annualized_alpha": round(annual_alpha, 6),
        "market_sensitivity": sensitivity,
    }

