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


def calculate_portfolio_valuation(
    portfolio: Portfolio,
    market_prices: Dict[str, float],
) -> Dict[str, Any]:
    """US-14: Compute total portfolio value, unrealized P&L, and asset-class weights."""
    if not isinstance(market_prices, dict):
        raise ValidationError("market_prices must be a dictionary.")

    holdings_value = 0.0
    total_cost_basis = 0.0
    class_values: Dict[str, float] = {cls: 0.0 for cls in ASSET_CLASSES}
    class_values["cash"] = round(portfolio.cash_balance, 2)
    holding_details: List[Dict[str, Any]] = []

    for ticker, holding in portfolio.holdings.items():
        price = market_prices.get(ticker, holding.average_cost)
        if price <= 0:
            raise ValidationError(f"Market price for {ticker} must be positive.")
        market_val = holding.quantity * price
        cost_val = holding.quantity * holding.average_cost
        pnl = market_val - cost_val
        holdings_value += market_val
        total_cost_basis += cost_val
        class_values[holding.asset_class] = class_values.get(holding.asset_class, 0.0) + market_val
        holding_details.append(
            {
                "ticker": ticker,
                "asset_class": holding.asset_class,
                "quantity": holding.quantity,
                "market_price": round(price, 4),
                "market_value": round(market_val, 2),
                "unrealized_pnl": round(pnl, 2),
            }
        )

    total_value = round(holdings_value + portfolio.cash_balance, 2)
    if total_value > 0:
        class_weights = {cls: round(val / total_value, 4) for cls, val in class_values.items()}
    else:
        class_weights = {cls: 0.0 for cls in ASSET_CLASSES}

    unrealized_pnl = round(holdings_value - total_cost_basis, 2)
    unrealized_pct = round((unrealized_pnl / total_cost_basis) * 100.0, 2) if total_cost_basis > 0 else 0.0

    return {
        "portfolio_id": portfolio.portfolio_id,
        "total_value": total_value,
        "holdings_value": round(holdings_value, 2),
        "cash_balance": round(portfolio.cash_balance, 2),
        "total_cost_basis": round(total_cost_basis, 2),
        "unrealized_pnl": unrealized_pnl,
        "unrealized_pnl_pct": unrealized_pct,
        "class_weights": class_weights,
        "holdings": holding_details,
    }

