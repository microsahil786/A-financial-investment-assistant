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


def compute_savings_capacity(
    annual_income: float,
    monthly_expenses: float,
    monthly_debt_payments: float,
    effective_tax_rate: float,
    emergency_shortfall: float = 0.0,
) -> Dict[str, Any]:
    """US-07: Compute monthly net income, free surplus, and investable capacity."""
    if annual_income < 0 or monthly_expenses < 0 or monthly_debt_payments < 0 or emergency_shortfall < 0:
        raise ValidationError("Financial amounts cannot be negative.")
    if effective_tax_rate < 0 or effective_tax_rate >= 0.75:
        raise ValidationError("effective_tax_rate must be in [0.0, 0.75).")

    monthly_net_income = (annual_income * (1.0 - effective_tax_rate)) / 12.0
    net_surplus = monthly_net_income - monthly_expenses - monthly_debt_payments

    if net_surplus <= 0:
        return {
            "monthly_net_income": round(monthly_net_income, 2),
            "net_surplus": round(net_surplus, 2),
            "emergency_allocation": 0.0,
            "investable_monthly_capacity": 0.0,
            "capacity_status": "DEFICIT" if net_surplus < 0 else "BREAK_EVEN",
        }

    if emergency_shortfall > 0:
        emergency_alloc = min(net_surplus * 0.5, emergency_shortfall / 6.0)
    else:
        emergency_alloc = 0.0

    investable = max(0.0, net_surplus - emergency_alloc)
    savings_rate = investable / monthly_net_income if monthly_net_income > 0 else 0.0

    if savings_rate >= 0.20:
        status = "STRONG"
    elif savings_rate >= 0.10:
        status = "MODERATE"
    else:
        status = "CONSTRAINED"

    return {
        "monthly_net_income": round(monthly_net_income, 2),
        "net_surplus": round(net_surplus, 2),
        "emergency_allocation": round(emergency_alloc, 2),
        "investable_monthly_capacity": round(investable, 2),
        "capacity_status": status,
    }

