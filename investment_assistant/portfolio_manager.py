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


def apply_corporate_action(
    portfolio: Portfolio,
    ticker: str,
    action_type: str,
    ratio: float,
    reference_price: float,
    new_ticker: str = "",
) -> Dict[str, Any]:
    """US-18: Apply stock split, reverse split (with cash-in-lieu), or ticker merger."""
    clean_ticker = ticker.strip().upper() if isinstance(ticker, str) else ""
    if not clean_ticker or clean_ticker not in portfolio.holdings:
        raise InsufficientHoldingsError(f"Holding {clean_ticker} not found.")
    action_upper = action_type.strip().upper() if isinstance(action_type, str) else ""
    if action_upper not in ("SPLIT", "REVERSE_SPLIT", "MERGER"):
        raise ValidationError("action_type must be SPLIT, REVERSE_SPLIT, or MERGER.")
    if ratio <= 0 or reference_price <= 0:
        raise ValidationError("ratio and reference_price must be strictly positive.")
    if action_upper == "SPLIT" and ratio <= 1.0:
        raise ValidationError("SPLIT ratio must be greater than 1.0.")
    if action_upper == "REVERSE_SPLIT" and ratio >= 1.0:
        raise ValidationError("REVERSE_SPLIT ratio must be less than 1.0.")

    holding = portfolio.holdings[clean_ticker]
    cash_in_lieu = 0.0

    if action_upper == "SPLIT":
        holding.quantity = round(holding.quantity * ratio, 6)
        holding.average_cost = round(holding.average_cost / ratio, 4)
        final_ticker = clean_ticker
    elif action_upper == "REVERSE_SPLIT":
        raw_shares = holding.quantity * ratio
        whole_shares = int(raw_shares)
        fractional = raw_shares - whole_shares
        post_split_price = reference_price / ratio
        cash_in_lieu = round(fractional * post_split_price, 2)
        portfolio.cash_balance = round(portfolio.cash_balance + cash_in_lieu, 2)
        if whole_shares <= 0:
            del portfolio.holdings[clean_ticker]
        else:
            holding.quantity = float(whole_shares)
            holding.average_cost = round(holding.average_cost / ratio, 4)
        final_ticker = clean_ticker
    else:
        target_ticker = new_ticker.strip().upper() if isinstance(new_ticker, str) else ""
        if not target_ticker:
            raise ValidationError("new_ticker is required for MERGER corporate action.")
        del portfolio.holdings[clean_ticker]
        converted_qty = round(holding.quantity * ratio, 6)
        converted_cost = round(holding.average_cost / ratio, 4)
        if target_ticker in portfolio.holdings:
            existing = portfolio.holdings[target_ticker]
            total_qty = existing.quantity + converted_qty
            total_cost = existing.quantity * existing.average_cost + converted_qty * converted_cost
            existing.quantity = round(total_qty, 6)
            existing.average_cost = round(total_cost / total_qty, 4)
        else:
            holding.ticker = target_ticker
            holding.quantity = converted_qty
            holding.average_cost = converted_cost
            portfolio.holdings[target_ticker] = holding
        final_ticker = target_ticker

    return {
        "action_type": action_upper,
        "source_ticker": clean_ticker,
        "target_ticker": final_ticker,
        "cash_in_lieu": cash_in_lieu,
        "updated_cash_balance": portfolio.cash_balance,
    }

