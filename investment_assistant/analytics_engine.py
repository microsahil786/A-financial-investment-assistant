"""Member 3 Module: Risk Analytics, Performance Attribution, and Valuation.

Implements User Stories US-21 through US-30.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Sequence

from investment_assistant.models import SHOCK_SCENARIOS, ValidationError


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def _sample_std(values: Sequence[float]) -> float:
    if len(values) < 2:
        return 0.0
    avg = _mean(values)
    variance = sum((x - avg) ** 2 for x in values) / (len(values) - 1)
    return math.sqrt(variance)


def rank_investment_opportunities(
    candidates: List[Dict[str, Any]],
    investor_risk_category: str,
) -> List[Dict[str, Any]]:
    """US-30: Filter and rank investment candidates by composite risk-return-value score."""
    risk_tier_caps = {
        "CONSERVATIVE": 2,
        "MODERATE": 3,
        "BALANCED": 3,
        "GROWTH": 4,
        "AGGRESSIVE": 5,
    }
    cat_key = investor_risk_category.strip().upper() if isinstance(investor_risk_category, str) else ""
    if cat_key not in risk_tier_caps:
        raise ValidationError(f"Unsupported investor_risk_category '{investor_risk_category}'.")
    if not isinstance(candidates, list):
        raise ValidationError("candidates must be a list of dictionaries.")

    max_risk = risk_tier_caps[cat_key]
    ranked: List[Dict[str, Any]] = []

    for item in candidates:
        ticker = str(item.get("ticker", "")).strip().upper()
        risk_tier = int(item.get("risk_tier", 3))
        expected_return = float(item.get("expected_return", 0.0))
        volatility = float(item.get("volatility", 0.15))
        fundamental_score = float(item.get("fundamental_score", 50.0))

        if not ticker or volatility <= 0 or risk_tier < 1 or risk_tier > 5:
            raise ValidationError("Invalid candidate attributes: ticker, volatility>0, risk_tier 1..5 required.")

        if risk_tier > max_risk:
            continue

        sharpe_proxy = (expected_return - 0.03) / volatility
        composite = round(0.45 * fundamental_score + 35.0 * sharpe_proxy + 100.0 * expected_return, 2)
        ranked.append(
            {
                "ticker": ticker,
                "risk_tier": risk_tier,
                "composite_score": composite,
                "expected_return": expected_return,
                "volatility": volatility,
            }
        )

    ranked.sort(key=lambda x: (-x["composite_score"], x["volatility"], x["ticker"]))
    return ranked

