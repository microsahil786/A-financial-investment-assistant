"""Member 4 Module (Part 1): Tax Optimization, Fee Analysis, Alerts, and Drawdown.

Implements User Stories US-31 through US-36.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import MarketAlert, Portfolio, ValidationError


def identify_tax_loss_harvesting(
    portfolio: Portfolio,
    market_prices: Dict[str, float],
    min_loss_threshold: float = 250.0,
    estimated_trade_cost: float = 10.0,
) -> List[Dict[str, Any]]:
    """US-32: Identify taxable holdings eligible for net-beneficial tax-loss harvesting."""
    if min_loss_threshold < 0 or estimated_trade_cost < 0:
        raise ValidationError("Thresholds and costs cannot be negative.")
    if not isinstance(market_prices, dict):
        raise ValidationError("market_prices must be a dictionary.")

    candidates: List[Dict[str, Any]] = []
    for ticker, holding in portfolio.holdings.items():
        if holding.wrapper != "TAXABLE":
            continue
        price = market_prices.get(ticker)
        if price is None or price <= 0:
            continue
        unrealized_pnl = (price - holding.average_cost) * holding.quantity
        if unrealized_pnl >= 0:
            continue
        harvestable_loss = abs(unrealized_pnl)
        estimated_tax_saving = harvestable_loss * 0.20
        if harvestable_loss >= min_loss_threshold and estimated_tax_saving > estimated_trade_cost:
            wash_sale_risk = holding.holding_days < 30
            candidates.append(
                {
                    "ticker": ticker,
                    "unrealized_loss": round(harvestable_loss, 2),
                    "estimated_tax_saving": round(estimated_tax_saving, 2),
                    "net_benefit": round(estimated_tax_saving - estimated_trade_cost, 2),
                    "wash_sale_warning": wash_sale_risk,
                }
            )

    candidates.sort(key=lambda c: (-c["net_benefit"], c["ticker"]))
    return candidates

