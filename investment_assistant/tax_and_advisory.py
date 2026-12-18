"""Member 4 Module (Part 1): Tax Optimization, Fee Analysis, Alerts, and Drawdown.

Implements User Stories US-31 through US-36.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import MarketAlert, Portfolio, ValidationError


def recommend_retirement_withdrawal(
    portfolio_value: float,
    years_in_retirement: int,
    prior_year_withdrawal: float,
    inflation_rate: float,
    annual_portfolio_return: float,
) -> Dict[str, Any]:
    """US-36: Compute dynamic guardrail retirement withdrawal amount and sustainability."""
    if portfolio_value <= 0 or years_in_retirement < 1 or years_in_retirement > 60:
        raise ValidationError("portfolio_value must be positive and years_in_retirement in 1..60.")
    if prior_year_withdrawal < 0:
        raise ValidationError("prior_year_withdrawal cannot be negative.")
    if inflation_rate < -0.05 or inflation_rate > 0.25:
        raise ValidationError("inflation_rate must be between -0.05 and 0.25.")

    base_rate = 0.04 if years_in_retirement >= 25 else 0.045
    if prior_year_withdrawal == 0:
        proposed = portfolio_value * base_rate
        rule_applied = "INITIAL_SWR"
    else:
        proposed = prior_year_withdrawal * (1.0 + inflation_rate)
        rule_applied = "INFLATION_ADJUSTED"

    withdrawal_rate = proposed / portfolio_value
    if withdrawal_rate > 0.055 or annual_portfolio_return < -0.10:
        proposed = proposed * 0.90
        rule_applied = "LOWER_GUARDRAIL_CUT"
    elif withdrawal_rate < 0.032 and annual_portfolio_return > 0.08:
        proposed = proposed * 1.10
        rule_applied = "UPPER_GUARDRAIL_RAISE"

    final_rate = proposed / portfolio_value
    sustainable = final_rate <= 0.055

    return {
        "recommended_annual_withdrawal": round(proposed, 2),
        "recommended_monthly_withdrawal": round(proposed / 12.0, 2),
        "effective_withdrawal_rate": round(final_rate, 4),
        "rule_applied": rule_applied,
        "is_sustainable": sustainable,
    }

