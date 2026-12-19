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


def calculate_emergency_fund_target(
    monthly_expenses: float,
    employment_type: str,
    dependents: int,
    liquid_savings: float,
    has_partner_income: bool = False,
) -> Dict[str, Any]:
    """US-03: Compute recommended emergency reserve months, target cash, and status."""
    if monthly_expenses <= 0:
        raise ValidationError("monthly_expenses must be greater than zero.")
    if liquid_savings < 0:
        raise ValidationError("liquid_savings cannot be negative.")
    if isinstance(dependents, bool) or not isinstance(dependents, int) or dependents < 0:
        raise ValidationError("dependents must be a non-negative integer.")

    base_months_map = {
        "SALARIED": 4,
        "SELF_EMPLOYED": 7,
        "CONTRACTOR": 6,
        "RETIRED": 9,
        "STUDENT": 3,
    }
    emp_key = employment_type.strip().upper() if isinstance(employment_type, str) else ""
    if emp_key not in base_months_map:
        raise ValidationError(f"employment_type must be one of {tuple(base_months_map.keys())}.")

    recommended_months = base_months_map[emp_key]
    if dependents > 0:
        recommended_months += min(3, dependents)
    if has_partner_income and emp_key != "RETIRED":
        recommended_months = max(3, recommended_months - 1)

    target_amount = round(monthly_expenses * recommended_months, 2)
    shortfall = round(max(0.0, target_amount - liquid_savings), 2)
    surplus = round(max(0.0, liquid_savings - target_amount), 2)
    raw_ratio = liquid_savings / target_amount
    coverage_ratio = round(raw_ratio, 4)

    if raw_ratio >= 1.0:
        status = "ADEQUATE"
    elif raw_ratio >= 0.5:
        status = "PARTIAL"
    else:
        status = "CRITICAL"

    return {
        "recommended_months": recommended_months,
        "target_amount": target_amount,
        "shortfall": shortfall,
        "surplus": surplus,
        "coverage_ratio": coverage_ratio,
        "status": status,
    }

