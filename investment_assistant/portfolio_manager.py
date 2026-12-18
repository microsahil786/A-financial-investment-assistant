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


def evaluate_concentration_risk(
    portfolio: Portfolio,
    market_prices: Dict[str, float],
    max_single_asset_weight: float = 0.25,
    max_sector_weight: float = 0.40,
) -> Dict[str, Any]:
    """US-19: Identify single-asset, sector, and currency over-concentration breaches."""
    if max_single_asset_weight <= 0 or max_single_asset_weight > 1.0:
        raise ValidationError("max_single_asset_weight must be in (0, 1].")
    if max_sector_weight <= 0 or max_sector_weight > 1.0:
        raise ValidationError("max_sector_weight must be in (0, 1].")

    valuation = calculate_portfolio_valuation(portfolio, market_prices)
    total_val = valuation["total_value"]
    if total_val <= 0:
        return {"risk_level": "LOW", "asset_breaches": [], "sector_breaches": [], "currency_exposure": {}}

    asset_breaches: List[Dict[str, Any]] = []
    sector_totals: Dict[str, float] = {}
    currency_totals: Dict[str, float] = {portfolio.currency: portfolio.cash_balance}

    for item in valuation["holdings"]:
        ticker = item["ticker"]
        holding = portfolio.holdings[ticker]
        weight = item["market_value"] / total_val
        if weight > max_single_asset_weight:
            asset_breaches.append({"ticker": ticker, "weight": round(weight, 4)})
        sector_totals[holding.sector] = sector_totals.get(holding.sector, 0.0) + item["market_value"]
        currency_totals[holding.currency] = currency_totals.get(holding.currency, 0.0) + item["market_value"]

    sector_breaches = [
        {"sector": sec, "weight": round(val / total_val, 4)}
        for sec, val in sector_totals.items()
        if (val / total_val) > max_sector_weight
    ]
    currency_exposure = {cur: round(val / total_val, 4) for cur, val in currency_totals.items()}

    breach_count = len(asset_breaches) + len(sector_breaches)
    if breach_count >= 2:
        risk_level = "HIGH"
    elif breach_count == 1:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "risk_level": risk_level,
        "asset_breaches": asset_breaches,
        "sector_breaches": sector_breaches,
        "currency_exposure": currency_exposure,
    }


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
