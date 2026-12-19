"""Member 1 Module: Investor Profile, Risk Profiling, and Financial Goal Planning.

Implements User Stories US-01 through US-10.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import (
    ASSET_CLASSES,
    LIFE_EVENTS,
    RISK_CATEGORIES,
    InvestmentGoal,
    InvestorProfile,
    ValidationError,
)


def evaluate_investment_goal(goal: InvestmentGoal) -> Dict[str, Any]:
    """US-04: Project inflation-adjusted goal future value and feasibility status."""
    if goal.target_amount <= 0:
        raise ValidationError("goal.target_amount must be greater than zero.")
    if goal.current_saved < 0 or goal.monthly_contribution < 0:
        raise ValidationError("current_saved and monthly_contribution cannot be negative.")
    if goal.horizon_years < 1 or goal.horizon_years > 60:
        raise ValidationError("horizon_years must be between 1 and 60.")
    if goal.expected_annual_return < -0.5 or goal.expected_annual_return > 0.5:
        raise ValidationError("expected_annual_return must be between -0.5 and 0.5.")
    if goal.inflation_rate < -0.1 or goal.inflation_rate > 0.3:
        raise ValidationError("inflation_rate must be between -0.1 and 0.3.")

    inflation_adjusted_target = goal.target_amount * ((1.0 + goal.inflation_rate) ** goal.horizon_years)
    months = goal.horizon_years * 12
    monthly_rate = (1.0 + goal.expected_annual_return) ** (1.0 / 12.0) - 1.0

    if abs(monthly_rate) < 1e-9:
        projected_value = goal.current_saved + goal.monthly_contribution * months
        annuity_factor = float(months)
    else:
        growth_factor = (1.0 + monthly_rate) ** months
        annuity_factor = (growth_factor - 1.0) / monthly_rate
        projected_value = goal.current_saved * growth_factor + goal.monthly_contribution * annuity_factor

    gap = inflation_adjusted_target - projected_value
    funding_ratio = projected_value / inflation_adjusted_target if inflation_adjusted_target > 0 else 0.0

    required_extra_monthly = 0.0
    if gap > 0 and annuity_factor > 0:
        required_extra_monthly = gap / annuity_factor

    if funding_ratio >= 1.0:
        feasibility = "ON_TRACK"
    elif funding_ratio >= 0.80:
        feasibility = "ADJUST_CONTRIBUTION"
    elif funding_ratio >= 0.55:
        feasibility = "EXTEND_HORIZON"
    else:
        feasibility = "UNREALISTIC"

    return {
        "goal_id": goal.goal_id,
        "inflation_adjusted_target": round(inflation_adjusted_target, 2),
        "projected_value": round(projected_value, 2),
        "funding_ratio": round(funding_ratio, 4),
        "shortfall": round(max(0.0, gap), 2),
        "required_extra_monthly": round(max(0.0, required_extra_monthly), 2),
        "feasibility": feasibility,
    }

