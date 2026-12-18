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


def calculate_max_drawdown(equity_curve: Sequence[float]) -> Dict[str, Any]:
    """US-25: Compute maximum peak-to-trough drawdown, indices, and recovery flag."""
    if not isinstance(equity_curve, (list, tuple)) or len(equity_curve) < 2:
        raise ValidationError("equity_curve must contain at least 2 observations.")
    for val in equity_curve:
        if val <= 0:
            raise ValidationError("All equity_curve values must be strictly positive.")

    peak_val = equity_curve[0]
    peak_idx = 0
    max_dd = 0.0
    best_peak_idx = 0
    best_trough_idx = 0

    for idx, val in enumerate(equity_curve):
        if val > peak_val:
            peak_val = val
            peak_idx = idx
        dd = (peak_val - val) / peak_val
        if dd > max_dd:
            max_dd = dd
            best_peak_idx = peak_idx
            best_trough_idx = idx

    recovered = False
    if max_dd > 0:
        prior_peak = equity_curve[best_peak_idx]
        recovered = any(v >= prior_peak for v in equity_curve[best_trough_idx + 1 :])
    else:
        recovered = True

    return {
        "max_drawdown_pct": round(max_dd, 6),
        "peak_index": best_peak_idx,
        "trough_index": best_trough_idx,
        "recovered": recovered,
    }

