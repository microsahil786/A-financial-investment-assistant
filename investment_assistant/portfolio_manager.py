"""Member 2 Module: Portfolio Management, Transactions, and Rebalancing.

Implements User Stories US-11 through US-20.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import (
    ACCOUNT_WRAPPERS,
    ASSET_CLASSES,
    Holding,
    InsufficientFundsError,
    InsufficientHoldingsError,
    Portfolio,
    Transaction,
    ValidationError,
)


def simulate_dca_schedule(
    monthly_contribution: float,
    months: int,
    expected_annual_return: float,
    annual_fee_rate: float = 0.002,
    initial_lump_sum: float = 0.0,
) -> Dict[str, Any]:
    """US-20: Simulate Dollar-Cost Averaging growth net of annual fee drag."""
    if monthly_contribution <= 0:
        raise ValidationError("monthly_contribution must be positive.")
    if isinstance(months, bool) or not isinstance(months, int) or months < 1 or months > 600:
        raise ValidationError("months must be an integer between 1 and 600.")
    if expected_annual_return < -0.5 or expected_annual_return > 0.5:
        raise ValidationError("expected_annual_return must be between -0.5 and 0.5.")
    if annual_fee_rate < 0 or annual_fee_rate > 0.10:
        raise ValidationError("annual_fee_rate must be between 0.0 and 0.10.")
    if initial_lump_sum < 0:
        raise ValidationError("initial_lump_sum cannot be negative.")

    net_annual_return = expected_annual_return - annual_fee_rate
    monthly_rate = (1.0 + net_annual_return) ** (1.0 / 12.0) - 1.0
    balance = float(initial_lump_sum)
    total_contributed = float(initial_lump_sum)

    for _ in range(months):
        balance = (balance + monthly_contribution) * (1.0 + monthly_rate)
        total_contributed += monthly_contribution

    gross_monthly_rate = (1.0 + expected_annual_return) ** (1.0 / 12.0) - 1.0
    gross_balance = float(initial_lump_sum)
    for _ in range(months):
        gross_balance = (gross_balance + monthly_contribution) * (1.0 + gross_monthly_rate)

    fee_drag = max(0.0, gross_balance - balance)
    net_gain = balance - total_contributed

    return {
        "months": months,
        "total_contributed": round(total_contributed, 2),
        "ending_balance": round(balance, 2),
        "net_investment_gain": round(net_gain, 2),
        "estimated_fee_drag": round(fee_drag, 2),
        "return_multiple": round(balance / total_contributed, 4),
    }

