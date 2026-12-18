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


def create_portfolio(
    portfolio_id: str,
    owner_id: str,
    name: str,
    currency: str,
    initial_cash: float,
    target_allocation: Dict[str, float],
    fee_tier: str = "STANDARD",
) -> Portfolio:
    """US-11: Initialize a validated portfolio with target allocation and fee rules."""
    if not isinstance(portfolio_id, str) or not portfolio_id.strip():
        raise ValidationError("portfolio_id must be a non-empty string.")
    if not isinstance(owner_id, str) or not owner_id.strip():
        raise ValidationError("owner_id must be a non-empty string.")
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("name must be a non-empty string.")

    cur_upper = currency.strip().upper() if isinstance(currency, str) else ""
    if cur_upper not in ("GBP", "USD", "EUR"):
        raise ValidationError("currency must be one of GBP, USD, EUR.")
    if initial_cash < 0:
        raise ValidationError("initial_cash cannot be negative.")

    tier_upper = fee_tier.strip().upper() if isinstance(fee_tier, str) else ""
    if tier_upper not in ("ZERO", "STANDARD", "PREMIUM"):
        raise ValidationError("fee_tier must be ZERO, STANDARD, or PREMIUM.")

    if not isinstance(target_allocation, dict) or not target_allocation:
        raise ValidationError("target_allocation must be a non-empty dictionary.")

    cleaned_alloc: Dict[str, float] = {}
    for asset_cls, weight in target_allocation.items():
        if asset_cls not in ASSET_CLASSES:
            raise ValidationError(f"Unsupported asset class '{asset_cls}'.")
        if weight < 0 or weight > 1:
            raise ValidationError(f"Weight for '{asset_cls}' must be between 0 and 1.")
        cleaned_alloc[asset_cls] = round(float(weight), 4)

    total_weight = sum(cleaned_alloc.values())
    if abs(total_weight - 1.0) > 0.01 + 1e-9:
        raise ValidationError("target_allocation weights must sum to 1.0 within 0.01 tolerance.")

    return Portfolio(
        portfolio_id=portfolio_id.strip(),
        owner_id=owner_id.strip(),
        name=name.strip(),
        currency=cur_upper,
        cash_balance=round(float(initial_cash), 2),
        target_allocation=cleaned_alloc,
        fee_tier=tier_upper,
    )

