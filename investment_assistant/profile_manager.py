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


def assess_risk_tolerance(
    age: int,
    horizon_years: int,
    income_stability_score: int,
    drawdown_reaction: str,
    knowledge_level: str,
) -> Dict[str, Any]:
    """US-02: Compute multi-factor investor risk score (0-100) and category."""
    if isinstance(age, bool) or not isinstance(age, int) or age < 18 or age > 100:
        raise ValidationError("age must be an integer between 18 and 100.")
    if isinstance(horizon_years, bool) or not isinstance(horizon_years, int) or horizon_years < 1 or horizon_years > 60:
        raise ValidationError("horizon_years must be an integer between 1 and 60.")
    if (
        isinstance(income_stability_score, bool)
        or not isinstance(income_stability_score, int)
        or income_stability_score < 1
        or income_stability_score > 10
    ):
        raise ValidationError("income_stability_score must be an integer between 1 and 10.")

    reaction_points = {
        "SELL_ALL": 5,
        "SELL_SOME": 12,
        "HOLD": 22,
        "BUY_MORE": 30,
    }
    reaction_key = drawdown_reaction.strip().upper() if isinstance(drawdown_reaction, str) else ""
    if reaction_key not in reaction_points:
        raise ValidationError(f"drawdown_reaction must be one of {tuple(reaction_points.keys())}.")

    knowledge_points = {"NOVICE": 5, "INTERMEDIATE": 12, "ADVANCED": 20}
    knowledge_key = knowledge_level.strip().upper() if isinstance(knowledge_level, str) else ""
    if knowledge_key not in knowledge_points:
        raise ValidationError(f"knowledge_level must be one of {tuple(knowledge_points.keys())}.")

    if age < 30:
        age_score = 20
    elif age < 45:
        age_score = 16
    elif age < 60:
        age_score = 10
    else:
        age_score = 4

    if horizon_years >= 15:
        horizon_score = 20
    elif horizon_years >= 7:
        horizon_score = 14
    elif horizon_years >= 3:
        horizon_score = 8
    else:
        horizon_score = 2

    stability_score = income_stability_score  # 1..10
    total_score = age_score + horizon_score + stability_score + reaction_points[reaction_key] + knowledge_points[knowledge_key]
    total_score = max(0, min(100, total_score))

    # Short horizon guardrail caps effective risk level
    if horizon_years <= 2 and total_score > 45:
        total_score = 45

    if total_score < 25:
        category = "CONSERVATIVE"
    elif total_score < 45:
        category = "MODERATE"
    elif total_score < 65:
        category = "BALANCED"
    elif total_score < 82:
        category = "GROWTH"
    else:
        category = "AGGRESSIVE"

    return {
        "risk_score": total_score,
        "risk_category": category,
        "components": {
            "age_score": age_score,
            "horizon_score": horizon_score,
            "stability_score": stability_score,
            "reaction_score": reaction_points[reaction_key],
            "knowledge_score": knowledge_points[knowledge_key],
        },
    }

