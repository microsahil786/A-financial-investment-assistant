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


def process_dividend_payout(
    portfolio: Portfolio,
    ticker: str,
    dividend_per_share: float,
    current_price: float,
    withholding_tax_rate: float = 0.15,
    reinvest: bool = False,
) -> Dict[str, Any]:
    """US-17: Process cash or DRIP dividend payout after withholding tax."""
    if not isinstance(ticker, str) or not ticker.strip():
        raise ValidationError("ticker must be a non-empty string.")
    clean_ticker = ticker.strip().upper()
    if clean_ticker not in portfolio.holdings:
        raise InsufficientHoldingsError(f"Ticker {clean_ticker} not held in portfolio.")
    if dividend_per_share <= 0 or current_price <= 0:
        raise ValidationError("dividend_per_share and current_price must be positive.")
    if withholding_tax_rate < 0 or withholding_tax_rate > 0.5:
        raise ValidationError("withholding_tax_rate must be between 0.0 and 0.5.")

    holding = portfolio.holdings[clean_ticker]
    gross_amount = holding.quantity * dividend_per_share
    tax_withheld = round(gross_amount * withholding_tax_rate, 2)
    net_dividend = round(gross_amount - tax_withheld, 2)
    shares_added = 0.0

    if reinvest and net_dividend > 0:
        shares_added = round(net_dividend / current_price, 6)
        old_total_cost = holding.quantity * holding.average_cost
        new_qty = holding.quantity + shares_added
        holding.average_cost = round((old_total_cost + net_dividend) / new_qty, 4)
        holding.quantity = round(new_qty, 6)
        mode = "DRIP"
    else:
        portfolio.cash_balance = round(portfolio.cash_balance + net_dividend, 2)
        mode = "CASH"

    portfolio.transactions.append(
        Transaction(
            tx_id=f"TX-{len(portfolio.transactions) + 1:04d}",
            tx_type="DIVIDEND",
            ticker=clean_ticker,
            quantity=shares_added,
            price=round(current_price, 4),
            fee=tax_withheld,
            realized_pnl=net_dividend,
            notes=f"{mode} dividend payout",
        )
    )

    return {
        "ticker": clean_ticker,
        "mode": mode,
        "gross_dividend": round(gross_amount, 2),
        "tax_withheld": tax_withheld,
        "net_dividend": net_dividend,
        "shares_added": shares_added,
        "updated_cash_balance": portfolio.cash_balance,
    }

