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


def calculate_debt_to_income_readiness(
    monthly_gross_income: float,
    monthly_debt_payments: float,
    highest_debt_apr: float,
    expected_market_return: float,
    emergency_fund_status: str,
) -> Dict[str, Any]:
    """US-06: Determine whether investor should prioritize debt repayment or investing."""
    if monthly_gross_income <= 0:
        raise ValidationError("monthly_gross_income must be greater than zero.")
    if monthly_debt_payments < 0 or highest_debt_apr < 0:
        raise ValidationError("debt payments and APR cannot be negative.")
    if expected_market_return < -0.5 or expected_market_return > 0.5:
        raise ValidationError("expected_market_return must be between -0.5 and 0.5.")

    status_key = emergency_fund_status.strip().upper() if isinstance(emergency_fund_status, str) else ""
    if status_key not in ("ADEQUATE", "PARTIAL", "CRITICAL"):
        raise ValidationError("emergency_fund_status must be ADEQUATE, PARTIAL, or CRITICAL.")

    dti_ratio = round(monthly_debt_payments / monthly_gross_income, 4)

    if status_key == "CRITICAL":
        recommendation = "BUILD_EMERGENCY_FUND_FIRST"
        invest_share = 0.0
    elif dti_ratio > 0.43 or highest_debt_apr >= 0.12:
        recommendation = "PAY_HIGH_INTEREST_DEBT"
        invest_share = 0.15 if status_key == "ADEQUATE" else 0.0
    elif highest_debt_apr > expected_market_return + 0.02:
        recommendation = "SPLIT_DEBT_AND_INVEST"
        invest_share = 0.40
    elif dti_ratio > 0.25:
        recommendation = "BALANCED_INVEST_WITH_EXTRA_DEBT_PAY"
        invest_share = 0.65
    else:
        recommendation = "READY_TO_INVEST"
        invest_share = 1.0 if status_key == "ADEQUATE" else 0.75

    return {
        "dti_ratio": dti_ratio,
        "recommendation": recommendation,
        "suggested_surplus_invest_share": invest_share,
    }

