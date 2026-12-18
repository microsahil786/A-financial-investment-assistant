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


def check_rebalancing_needed(
    portfolio: Portfolio,
    market_prices: Dict[str, float],
    drift_threshold: float = 0.05,
) -> Dict[str, Any]:
    """US-15: Check whether any asset class has drifted beyond allowed threshold."""
    if drift_threshold <= 0 or drift_threshold >= 0.5:
        raise ValidationError("drift_threshold must be between 0 and 0.5 (exclusive).")

    valuation = calculate_portfolio_valuation(portfolio, market_prices)
    current_weights = valuation["class_weights"]
    drifts: Dict[str, Dict[str, float]] = {}
    breached_classes: List[str] = []

    all_classes = set(ASSET_CLASSES) | set(portfolio.target_allocation.keys())
    for cls in sorted(all_classes):
        target = portfolio.target_allocation.get(cls, 0.0)
        actual = current_weights.get(cls, 0.0)
        abs_drift = round(actual - target, 4)
        relative_drift = round(abs(abs_drift) / target, 4) if target > 0 else (1.0 if actual > 0 else 0.0)
        breached = abs(abs_drift) > drift_threshold or (target >= 0.10 and relative_drift > 0.25)
        if breached:
            breached_classes.append(cls)
        drifts[cls] = {
            "target": target,
            "actual": actual,
            "drift": abs_drift,
            "relative_drift": relative_drift,
            "breached": breached,
        }

    return {
        "needs_rebalance": len(breached_classes) > 0,
        "total_value": valuation["total_value"],
        "breached_classes": breached_classes,
        "drifts": drifts,
    }


def generate_rebalance_plan(
    portfolio: Portfolio,
    market_prices: Dict[str, float],
    drift_threshold: float = 0.05,
    min_trade_value: float = 100.0,
) -> Dict[str, Any]:
    """US-16: Generate concrete buy/sell trade amounts to restore target weights."""
    if min_trade_value < 0:
        raise ValidationError("min_trade_value cannot be negative.")

    drift_report = check_rebalancing_needed(portfolio, market_prices, drift_threshold)
    total_value = drift_report["total_value"]
    if total_value <= 0 or not drift_report["needs_rebalance"]:
        return {"rebalance_required": False, "actions": [], "projected_cash_delta": 0.0}

    actions: List[Dict[str, Any]] = []
    cash_delta = 0.0

    for cls, info in drift_report["drifts"].items():
        if cls == "cash":
            continue
        dollar_diff = round((info["target"] - info["actual"]) * total_value, 2)
        if abs(dollar_diff) < min_trade_value:
            continue
        action_type = "BUY" if dollar_diff > 0 else "SELL"
        actions.append(
            {
                "asset_class": cls,
                "action": action_type,
                "amount": round(abs(dollar_diff), 2),
                "current_weight": info["actual"],
                "target_weight": info["target"],
            }
        )
        cash_delta += -dollar_diff

    # Prioritize SELL actions before BUY actions so cash is freed first
    actions.sort(key=lambda item: (0 if item["action"] == "SELL" else 1, -item["amount"]))

    return {
        "rebalance_required": len(actions) > 0,
        "actions": actions,
        "projected_cash_delta": round(cash_delta, 2),
    }

