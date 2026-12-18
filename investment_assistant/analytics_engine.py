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


def run_stress_test_scenario(
    class_values: Dict[str, float],
    scenario: str,
) -> Dict[str, Any]:
    """US-28: Simulate macroeconomic stress test shock across asset classes."""
    if not isinstance(class_values, dict) or not class_values:
        raise ValidationError("class_values must be a non-empty dictionary.")
    scenario_key = scenario.strip().upper() if isinstance(scenario, str) else ""
    if scenario_key not in SHOCK_SCENARIOS:
        raise ValidationError(f"scenario must be one of {SHOCK_SCENARIOS}.")

    shocks = {
        "MARKET_CRASH": {"equities": -0.35, "bonds": 0.04, "cash": 0.0, "real_estate": -0.20, "commodities": -0.10},
        "RATE_HIKE": {"equities": -0.12, "bonds": -0.14, "cash": 0.02, "real_estate": -0.15, "commodities": -0.04},
        "INFLATION_SURGE": {"equities": -0.10, "bonds": -0.12, "cash": -0.05, "real_estate": 0.06, "commodities": 0.22},
        "STAGFLATION": {"equities": -0.22, "bonds": -0.10, "cash": -0.04, "real_estate": -0.08, "commodities": 0.15},
    }
    scenario_shocks = shocks[scenario_key]

    pre_total = 0.0
    post_total = 0.0
    impacts: Dict[str, float] = {}

    for cls, val in class_values.items():
        if val < 0:
            raise ValidationError(f"Asset class value for {cls} cannot be negative.")
        shock = scenario_shocks.get(cls, -0.10)
        delta = val * shock
        pre_total += val
        post_total += val + delta
        impacts[cls] = round(delta, 2)

    if pre_total <= 0:
        raise ValidationError("Total portfolio value for stress test must be positive.")

    total_impact = post_total - pre_total
    impact_pct = total_impact / pre_total

    if impact_pct <= -0.20:
        severity = "SEVERE"
    elif impact_pct <= -0.10:
        severity = "MODERATE"
    else:
        severity = "MILD"

    return {
        "scenario": scenario_key,
        "pre_shock_value": round(pre_total, 2),
        "post_shock_value": round(post_total, 2),
        "total_impact": round(total_impact, 2),
        "impact_pct": round(impact_pct, 4),
        "severity": severity,
        "class_impacts": impacts,
    }

