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


def validate_kyc_suitability(
    profile: InvestorProfile,
    product_risk_tier: int,
    lockup_years: int,
    investment_amount: float,
) -> Dict[str, Any]:
    """US-09: Perform regulatory suitability and capacity-for-loss check for a product."""
    if isinstance(product_risk_tier, bool) or not isinstance(product_risk_tier, int) or product_risk_tier < 1 or product_risk_tier > 5:
        raise ValidationError("product_risk_tier must be an integer between 1 and 5.")
    if isinstance(lockup_years, bool) or not isinstance(lockup_years, int) or lockup_years < 0 or lockup_years > 40:
        raise ValidationError("lockup_years must be an integer between 0 and 40.")
    if investment_amount <= 0:
        raise ValidationError("investment_amount must be greater than zero.")

    category_tier_limit = {
        "CONSERVATIVE": 1,
        "MODERATE": 2,
        "BALANCED": 3,
        "GROWTH": 4,
        "AGGRESSIVE": 5,
    }
    max_tier = category_tier_limit.get(profile.risk_category, 3)
    reasons: List[str] = []

    if product_risk_tier > max_tier:
        reasons.append(f"Product risk tier {product_risk_tier} exceeds profile limit {max_tier}.")
    if product_risk_tier >= 4 and profile.knowledge_level == "NOVICE":
        reasons.append("High-risk product is unsuitable for NOVICE knowledge level.")
    if investment_amount > profile.liquid_savings:
        reasons.append("Investment amount exceeds available liquid savings.")
    elif profile.liquid_savings - investment_amount < profile.monthly_expenses * 3:
        reasons.append("Investment leaves fewer than 3 months of liquid emergency expenses.")
    if lockup_years > 5 and profile.age >= 68:
        reasons.append("Long lock-up period is unsuitable for investor aged 68 or above.")

    suitable = len(reasons) == 0
    return {
        "suitable": suitable,
        "max_allowed_risk_tier": max_tier,
        "reasons": reasons,
    }

