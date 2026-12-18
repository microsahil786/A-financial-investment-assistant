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


def calculate_volatility_and_var(
    returns: Sequence[float],
    confidence_level: float = 0.95,
    periods_per_year: int = 252,
    portfolio_value: float = 10000.0,
) -> Dict[str, Any]:
    """US-23: Compute annualized volatility and Historical/Parametric Value at Risk."""
    if not isinstance(returns, (list, tuple)) or len(returns) < 3:
        raise ValidationError("returns must contain at least 3 observations.")
    if confidence_level not in (0.90, 0.95, 0.99):
        raise ValidationError("confidence_level must be 0.90, 0.95, or 0.99.")
    if periods_per_year <= 0 or portfolio_value <= 0:
        raise ValidationError("periods_per_year and portfolio_value must be positive.")

    avg_ret = _mean(returns)
    period_std = _sample_std(returns)
    annualized_vol = period_std * math.sqrt(periods_per_year)

    z_scores = {0.90: 1.2816, 0.95: 1.6449, 0.99: 2.3263}
    z = z_scores[confidence_level]

    # Parametric VaR as positive loss percentage & currency loss
    parametric_var_pct = max(0.0, -(avg_ret - z * period_std))

    # Historical VaR from sorted empirical tail quantile
    sorted_rets = sorted(returns)
    tail_idx = max(0, int(math.floor((1.0 - confidence_level) * len(sorted_rets))))
    historical_var_pct = max(0.0, -sorted_rets[tail_idx])

    return {
        "annualized_volatility": round(annualized_vol, 6),
        "parametric_var_pct": round(parametric_var_pct, 6),
        "parametric_var_amount": round(parametric_var_pct * portfolio_value, 2),
        "historical_var_pct": round(historical_var_pct, 6),
        "historical_var_amount": round(historical_var_pct * portfolio_value, 2),
    }

