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


def recommend_asset_allocation(
    risk_category: str,
    age: int,
    horizon_years: int,
    include_alternatives: bool = True,
) -> Dict[str, float]:
    """US-05: Recommend normalized asset-class target weights summing to 1.0."""
    cat_upper = risk_category.strip().upper() if isinstance(risk_category, str) else ""
    if cat_upper not in RISK_CATEGORIES:
        raise ValidationError(f"risk_category must be one of {RISK_CATEGORIES}.")
    if isinstance(age, bool) or not isinstance(age, int) or age < 18 or age > 100:
        raise ValidationError("age must be an integer between 18 and 100.")
    if isinstance(horizon_years, bool) or not isinstance(horizon_years, int) or horizon_years < 1 or horizon_years > 60:
        raise ValidationError("horizon_years must be an integer between 1 and 60.")

    base_models: Dict[str, Dict[str, float]] = {
        "CONSERVATIVE": {"equities": 0.20, "bonds": 0.50, "cash": 0.25, "real_estate": 0.05, "commodities": 0.00},
        "MODERATE": {"equities": 0.40, "bonds": 0.40, "cash": 0.12, "real_estate": 0.05, "commodities": 0.03},
        "BALANCED": {"equities": 0.55, "bonds": 0.30, "cash": 0.05, "real_estate": 0.06, "commodities": 0.04},
        "GROWTH": {"equities": 0.72, "bonds": 0.16, "cash": 0.02, "real_estate": 0.06, "commodities": 0.04},
        "AGGRESSIVE": {"equities": 0.84, "bonds": 0.06, "cash": 0.00, "real_estate": 0.06, "commodities": 0.04},
    }
    weights = dict(base_models[cat_upper])

    # Age glide-path adjustment for older investors
    if age >= 60:
        shift = min(0.15, weights["equities"] * 0.25)
        weights["equities"] -= shift
        weights["bonds"] += shift * 0.7
        weights["cash"] += shift * 0.3

    # Short horizon shift toward liquid cash/bonds
    if horizon_years <= 3:
        eq_shift = weights["equities"] * 0.5
        weights["equities"] -= eq_shift
        weights["cash"] += eq_shift * 0.6
        weights["bonds"] += eq_shift * 0.4

    if not include_alternatives:
        alt_total = weights["real_estate"] + weights["commodities"]
        weights["real_estate"] = 0.0
        weights["commodities"] = 0.0
        weights["equities"] += alt_total * 0.6
        weights["bonds"] += alt_total * 0.4

    # Normalize cleanly to sum to exactly 1.0000
    rounded = {k: round(weights[k], 4) for k in ASSET_CLASSES}
    diff = round(1.0 - sum(rounded.values()), 4)
    rounded["bonds"] = round(rounded["bonds"] + diff, 4)
    return rounded

