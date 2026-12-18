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


def calculate_correlation_diversification(
    asset_returns: Dict[str, Sequence[float]],
) -> Dict[str, Any]:
    """US-29: Compute pairwise Pearson correlations and diversification benefit score."""
    if not isinstance(asset_returns, dict) or len(asset_returns) < 2:
        raise ValidationError("asset_returns must contain at least 2 assets.")

    tickers = sorted(asset_returns.keys())
    expected_len = len(asset_returns[tickers[0]])
    if expected_len < 3:
        raise ValidationError("Each asset return series must have at least 3 observations.")
    for t in tickers:
        if len(asset_returns[t]) != expected_len:
            raise ValidationError("All asset return series must have equal length.")

    matrix: Dict[str, Dict[str, float]] = {t: {} for t in tickers}
    pair_corrs: List[float] = []

    for i, t1 in enumerate(tickers):
        for j, t2 in enumerate(tickers):
            if i == j:
                matrix[t1][t2] = 1.0
                continue
            if j < i:
                matrix[t1][t2] = matrix[t2][t1]
                continue
            r1 = asset_returns[t1]
            r2 = asset_returns[t2]
            m1, m2 = _mean(r1), _mean(r2)
            s1, s2 = _sample_std(r1), _sample_std(r2)
            if s1 <= 1e-12 or s2 <= 1e-12:
                corr = 0.0
            else:
                cov = sum((a - m1) * (b - m2) for a, b in zip(r1, r2)) / (expected_len - 1)
                corr = max(-1.0, min(1.0, cov / (s1 * s2)))
            corr_rounded = round(corr, 4)
            matrix[t1][t2] = corr_rounded
            pair_corrs.append(corr_rounded)

    avg_corr = sum(pair_corrs) / len(pair_corrs)
    if avg_corr <= 0.30:
        quality = "HIGH_DIVERSIFICATION"
    elif avg_corr <= 0.65:
        quality = "MODERATE_DIVERSIFICATION"
    else:
        quality = "LOW_DIVERSIFICATION"

    return {
        "average_pairwise_correlation": round(avg_corr, 4),
        "diversification_quality": quality,
        "correlation_matrix": matrix,
    }

