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


def _calculate_trade_fee(trade_value: float, fee_tier: str, is_buy: bool) -> float:
    """Compute brokerage commission and stamp duty based on fee tier."""
    tier_rates = {
        "ZERO": (0.0, 0.0),
        "STANDARD": (0.0025, 2.0),
        "PREMIUM": (0.001, 0.0),
    }
    rate, min_fee = tier_rates[fee_tier]
    commission = max(min_fee, trade_value * rate) if trade_value > 0 else 0.0
    stamp_duty = trade_value * 0.005 if is_buy and fee_tier != "ZERO" else 0.0
    return round(commission + stamp_duty, 2)


def execute_buy_order(
    portfolio: Portfolio,
    ticker: str,
    asset_class: str,
    quantity: float,
    price: float,
    allow_fractional: bool = True,
    sector: str = "GENERAL",
    wrapper: str = "TAXABLE",
) -> Transaction:
    """US-12: Execute a buy order with cash, lot-size, fee, and cost-basis checks."""
    if not isinstance(ticker, str) or not ticker.strip():
        raise ValidationError("ticker must be a non-empty string.")
    clean_ticker = ticker.strip().upper()

    if asset_class not in ASSET_CLASSES:
        raise ValidationError(f"asset_class must be one of {ASSET_CLASSES}.")
    if quantity <= 0 or price <= 0:
        raise ValidationError("quantity and price must be strictly positive.")
    if not allow_fractional and quantity != int(quantity):
        raise ValidationError("Fractional shares are disallowed when allow_fractional=False.")
    wrapper_upper = wrapper.strip().upper() if isinstance(wrapper, str) else ""
    if wrapper_upper not in ACCOUNT_WRAPPERS:
        raise ValidationError(f"wrapper must be one of {ACCOUNT_WRAPPERS}.")

    trade_value = quantity * price
    fee = _calculate_trade_fee(trade_value, portfolio.fee_tier, is_buy=True)
    total_cost = round(trade_value + fee, 2)

    if total_cost > portfolio.cash_balance:
        raise InsufficientFundsError(
            f"Required {total_cost:.2f} exceeds available cash {portfolio.cash_balance:.2f}."
        )

    portfolio.cash_balance = round(portfolio.cash_balance - total_cost, 2)
    effective_unit_cost = total_cost / quantity

    if clean_ticker in portfolio.holdings:
        existing = portfolio.holdings[clean_ticker]
        new_qty = existing.quantity + quantity
        new_avg = ((existing.quantity * existing.average_cost) + total_cost) / new_qty
        existing.quantity = round(new_qty, 6)
        existing.average_cost = round(new_avg, 4)
    else:
        portfolio.holdings[clean_ticker] = Holding(
            ticker=clean_ticker,
            asset_class=asset_class,
            quantity=round(quantity, 6),
            average_cost=round(effective_unit_cost, 4),
            sector=sector.strip().upper() if sector else "GENERAL",
            currency=portfolio.currency,
            holding_days=0,
            wrapper=wrapper_upper,
        )

    tx = Transaction(
        tx_id=f"TX-{len(portfolio.transactions) + 1:04d}",
        tx_type="BUY",
        ticker=clean_ticker,
        quantity=round(quantity, 6),
        price=round(price, 4),
        fee=fee,
        realized_pnl=0.0,
        notes=f"Bought {quantity} {clean_ticker} in {wrapper_upper}",
    )
    portfolio.transactions.append(tx)
    return tx

