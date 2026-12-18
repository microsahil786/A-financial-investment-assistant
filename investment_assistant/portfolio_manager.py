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


def execute_sell_order(
    portfolio: Portfolio,
    ticker: str,
    quantity: float,
    price: float,
) -> Transaction:
    """US-13: Execute a sell order, updating holdings, cash, and realized P&L."""
    if not isinstance(ticker, str) or not ticker.strip():
        raise ValidationError("ticker must be a non-empty string.")
    clean_ticker = ticker.strip().upper()

    if quantity <= 0 or price <= 0:
        raise ValidationError("quantity and price must be strictly positive.")
    if clean_ticker not in portfolio.holdings:
        raise InsufficientHoldingsError(f"Ticker {clean_ticker} is not held in portfolio.")

    holding = portfolio.holdings[clean_ticker]
    if quantity > holding.quantity + 1e-9:
        raise InsufficientHoldingsError(
            f"Cannot sell {quantity} shares of {clean_ticker}; only {holding.quantity} held."
        )

    gross_proceeds = quantity * price
    fee = _calculate_trade_fee(gross_proceeds, portfolio.fee_tier, is_buy=False)
    net_proceeds = round(gross_proceeds - fee, 2)
    cost_basis = quantity * holding.average_cost
    realized_pnl = round(net_proceeds - cost_basis, 2)
    term_label = "LONG_TERM" if holding.holding_days >= 365 else "SHORT_TERM"

    portfolio.cash_balance = round(portfolio.cash_balance + net_proceeds, 2)
    remaining = round(holding.quantity - quantity, 6)
    if remaining <= 1e-6:
        del portfolio.holdings[clean_ticker]
    else:
        holding.quantity = remaining

    tx = Transaction(
        tx_id=f"TX-{len(portfolio.transactions) + 1:04d}",
        tx_type="SELL",
        ticker=clean_ticker,
        quantity=round(quantity, 6),
        price=round(price, 4),
        fee=fee,
        realized_pnl=realized_pnl,
        notes=f"{term_label} sale of {clean_ticker}",
    )
    portfolio.transactions.append(tx)
    return tx

