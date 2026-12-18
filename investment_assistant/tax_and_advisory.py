"""Member 4 Module (Part 1): Tax Optimization, Fee Analysis, Alerts, and Drawdown.

Implements User Stories US-31 through US-36.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import MarketAlert, Portfolio, ValidationError
from investment_assistant.portfolio_manager import check_rebalancing_needed


def generate_market_alerts(
    portfolio: Portfolio,
    market_prices: Dict[str, float],
    stop_loss_pct: float = 0.15,
    take_profit_pct: float = 0.30,
    drift_threshold: float = 0.05,
) -> List[MarketAlert]:
    """US-35: Generate stop-loss, take-profit, and portfolio drift alerts."""
    if stop_loss_pct <= 0 or stop_loss_pct >= 1.0:
        raise ValidationError("stop_loss_pct must be between 0 and 1.")
    if take_profit_pct <= 0 or take_profit_pct > 5.0:
        raise ValidationError("take_profit_pct must be between 0 and 5.")

    alerts: List[MarketAlert] = []
    counter = 1

    for ticker, holding in sorted(portfolio.holdings.items()):
        if ticker not in market_prices:
            alerts.append(
                MarketAlert(
                    alert_id=f"ALT-{counter:04d}",
                    category="MISSING_PRICE",
                    severity="INFO",
                    ticker=ticker,
                    message=f"No live market price supplied for {ticker}; using cost basis.",
                )
            )
            counter += 1
            continue

        price = market_prices[ticker]
        if price <= 0:
            raise ValidationError(f"Market price for {ticker} must be positive.")
        change_pct = (price - holding.average_cost) / holding.average_cost

        if change_pct <= -stop_loss_pct:
            alerts.append(
                MarketAlert(
                    alert_id=f"ALT-{counter:04d}",
                    category="STOP_LOSS",
                    severity="CRITICAL",
                    ticker=ticker,
                    message=f"{ticker} down {change_pct * 100:.1f}% vs cost basis (threshold -{stop_loss_pct * 100:.1f}%).",
                )
            )
            counter += 1
        elif change_pct >= take_profit_pct:
            alerts.append(
                MarketAlert(
                    alert_id=f"ALT-{counter:04d}",
                    category="TAKE_PROFIT",
                    severity="WARNING",
                    ticker=ticker,
                    message=f"{ticker} up {change_pct * 100:.1f}% vs cost basis; review profit-taking.",
                )
            )
            counter += 1

    drift = check_rebalancing_needed(portfolio, market_prices, drift_threshold)
    if drift["needs_rebalance"]:
        breached = ", ".join(drift["breached_classes"])
        alerts.append(
            MarketAlert(
                alert_id=f"ALT-{counter:04d}",
                category="REBALANCE_DRIFT",
                severity="WARNING",
                ticker="PORTFOLIO",
                message=f"Target allocation drift breached in: {breached}.",
            )
        )

    return alerts

