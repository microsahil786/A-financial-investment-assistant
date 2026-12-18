"""Member 4 Module (Part 1): Tax Optimization, Fee Analysis, Alerts, and Drawdown.

Implements User Stories US-31 through US-36.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import MarketAlert, Portfolio, ValidationError


def evaluate_fee_impact(
    portfolio_value: float,
    weighted_ter: float,
    platform_fee_rate: float,
    annual_gross_return: float,
    years: int,
) -> Dict[str, Any]:
    """US-34: Compute compounded fee erosion over an investment horizon."""
    if portfolio_value <= 0:
        raise ValidationError("portfolio_value must be positive.")
    if weighted_ter < 0 or platform_fee_rate < 0 or weighted_ter + platform_fee_rate >= 0.15:
        raise ValidationError("Total annual fee rate must be in [0, 0.15).")
    if annual_gross_return < -0.5 or annual_gross_return > 0.5:
        raise ValidationError("annual_gross_return must be between -0.5 and 0.5.")
    if isinstance(years, bool) or not isinstance(years, int) or years < 1 or years > 60:
        raise ValidationError("years must be an integer between 1 and 60.")

    total_fee_rate = weighted_ter + platform_fee_rate
    gross_future = portfolio_value * ((1.0 + annual_gross_return) ** years)
    net_future = portfolio_value * ((1.0 + annual_gross_return - total_fee_rate) ** years)
    fee_erosion = max(0.0, gross_future - net_future)
    erosion_pct_of_gross = fee_erosion / gross_future if gross_future > 0 else 0.0

    if total_fee_rate <= 0.0035:
        fee_rating = "LOW_COST"
    elif total_fee_rate <= 0.0085:
        fee_rating = "MODERATE_COST"
    else:
        fee_rating = "HIGH_COST"

    return {
        "total_annual_fee_rate": round(total_fee_rate, 6),
        "gross_future_value": round(gross_future, 2),
        "net_future_value": round(net_future, 2),
        "compounded_fee_erosion": round(fee_erosion, 2),
        "erosion_pct_of_gross": round(erosion_pct_of_gross, 4),
        "fee_rating": fee_rating,
    }

