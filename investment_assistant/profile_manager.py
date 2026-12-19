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


def adjust_profile_for_life_event(
    profile: InvestorProfile,
    event_type: str,
    financial_impact: float = 0.0,
) -> Dict[str, Any]:
    """US-08: Adjust investor savings, expenses, and risk score after a major life event."""
    event_key = event_type.strip().upper() if isinstance(event_type, str) else ""
    if event_key not in LIFE_EVENTS:
        raise ValidationError(f"event_type must be one of {LIFE_EVENTS}.")
    if financial_impact < 0:
        raise ValidationError("financial_impact must be non-negative.")

    old_score = profile.risk_score
    if event_key == "MARRIAGE":
        profile.monthly_expenses = round(profile.monthly_expenses * 1.15, 2)
        profile.risk_score = max(10, profile.risk_score - 3)
    elif event_key == "CHILD":
        profile.dependents += 1
        profile.monthly_expenses = round(profile.monthly_expenses + max(350.0, financial_impact), 2)
        profile.risk_score = max(10, profile.risk_score - 8)
    elif event_key == "JOB_LOSS":
        profile.employment_type = "CONTRACTOR"
        profile.liquid_savings = round(max(0.0, profile.liquid_savings - financial_impact), 2)
        profile.risk_score = max(10, profile.risk_score - 20)
    elif event_key == "RETIREMENT_NEAR":
        profile.risk_score = max(10, min(profile.risk_score, 45) - 5)
    elif event_key == "WINDFALL":
        profile.liquid_savings = round(profile.liquid_savings + financial_impact, 2)
        if financial_impact >= 100000:
            profile.investor_tier = "HIGH_NET_WORTH"
        elif profile.liquid_savings >= 50000 and profile.investor_tier == "RETAIL":
            profile.investor_tier = "AFFLUENT"
        profile.risk_score = min(95, profile.risk_score + 5)

    if profile.risk_score < 25:
        profile.risk_category = "CONSERVATIVE"
    elif profile.risk_score < 45:
        profile.risk_category = "MODERATE"
    elif profile.risk_score < 65:
        profile.risk_category = "BALANCED"
    elif profile.risk_score < 82:
        profile.risk_category = "GROWTH"
    else:
        profile.risk_category = "AGGRESSIVE"

    return {
        "event_type": event_key,
        "previous_risk_score": old_score,
        "new_risk_score": profile.risk_score,
        "new_risk_category": profile.risk_category,
        "updated_liquid_savings": profile.liquid_savings,
        "updated_monthly_expenses": profile.monthly_expenses,
        "updated_dependents": profile.dependents,
    }

