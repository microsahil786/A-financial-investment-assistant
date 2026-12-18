"""Member 4 Module (Part 1): Tax Optimization, Fee Analysis, Alerts, and Drawdown.

Implements User Stories US-31 through US-36.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import MarketAlert, Portfolio, ValidationError
from investment_assistant.portfolio_manager import check_rebalancing_needed


def calculate_capital_gains_tax(
    realized_gains: float,
    realized_losses: float,
    carryforward_losses: float,
    tax_band: str,
    annual_allowance: float = 3000.0,
    is_tax_free_wrapper: bool = False,
) -> Dict[str, Any]:
    """US-31: Compute capital gains tax after loss offsets and annual exemption."""
    if realized_gains < 0 or realized_losses < 0 or carryforward_losses < 0 or annual_allowance < 0:
        raise ValidationError("Gains, losses, and allowance cannot be negative.")
    band_upper = tax_band.strip().upper() if isinstance(tax_band, str) else ""
    if band_upper not in ("BASIC", "HIGHER", "ADDITIONAL"):
        raise ValidationError("tax_band must be BASIC, HIGHER, or ADDITIONAL.")

    if is_tax_free_wrapper:
        return {
            "net_gain_before_allowance": 0.0,
            "taxable_gain": 0.0,
            "tax_rate": 0.0,
            "tax_due": 0.0,
            "remaining_carryforward_loss": round(realized_losses + carryforward_losses, 2),
        }

    total_losses = realized_losses + carryforward_losses
    net_gain = realized_gains - total_losses

    if net_gain <= 0:
        return {
            "net_gain_before_allowance": round(net_gain, 2),
            "taxable_gain": 0.0,
            "tax_rate": 0.0,
            "tax_due": 0.0,
            "remaining_carryforward_loss": round(abs(net_gain), 2),
        }

    taxable_gain = max(0.0, net_gain - annual_allowance)
    rate_map = {"BASIC": 0.18, "HIGHER": 0.24, "ADDITIONAL": 0.24}
    tax_rate = rate_map[band_upper]
    tax_due = round(taxable_gain * tax_rate, 2)

    return {
        "net_gain_before_allowance": round(net_gain, 2),
        "taxable_gain": round(taxable_gain, 2),
        "tax_rate": tax_rate,
        "tax_due": tax_due,
        "remaining_carryforward_loss": 0.0,
    }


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


def optimize_account_wrapper_allocation(
    assets: List[Dict[str, Any]],
    isa_remaining_allowance: float,
    pension_remaining_allowance: float,
) -> Dict[str, Any]:
    """US-33: Place tax-inefficient high-yield/high-growth assets into ISA/Pension first."""
    if isa_remaining_allowance < 0 or pension_remaining_allowance < 0:
        raise ValidationError("Remaining wrapper allowances cannot be negative.")
    if not isinstance(assets, list) or not assets:
        raise ValidationError("assets must be a non-empty list.")

    scored_assets: List[Dict[str, Any]] = []
    for item in assets:
        ticker = str(item.get("ticker", "")).strip().upper()
        amount = float(item.get("amount", 0.0))
        expected_yield = float(item.get("expected_yield", 0.0))
        expected_growth = float(item.get("expected_growth", 0.0))
        if not ticker or amount <= 0 or expected_yield < 0 or expected_growth < 0:
            raise ValidationError("Each asset requires valid ticker, amount>0, and non-negative yield/growth.")
        tax_drag_score = expected_yield * 0.3375 + expected_growth * 0.24
        scored_assets.append(
            {
                "ticker": ticker,
                "amount": amount,
                "tax_drag_score": round(tax_drag_score, 6),
            }
        )

    scored_assets.sort(key=lambda a: (-a["tax_drag_score"], -a["amount"], a["ticker"]))
    isa_left = float(isa_remaining_allowance)
    pension_left = float(pension_remaining_allowance)
    allocations: List[Dict[str, Any]] = []

    for asset in scored_assets:
        remaining = asset["amount"]
        if pension_left > 0:
            put_pension = min(remaining, pension_left)
            pension_left -= put_pension
            remaining -= put_pension
            allocations.append({"ticker": asset["ticker"], "wrapper": "PENSION", "amount": round(put_pension, 2)})
        if remaining > 0 and isa_left > 0:
            put_isa = min(remaining, isa_left)
            isa_left -= put_isa
            remaining -= put_isa
            allocations.append({"ticker": asset["ticker"], "wrapper": "ISA", "amount": round(put_isa, 2)})
        if remaining > 0:
            allocations.append({"ticker": asset["ticker"], "wrapper": "TAXABLE", "amount": round(remaining, 2)})

    return {
        "allocations": allocations,
        "unused_isa_allowance": round(isa_left, 2),
        "unused_pension_allowance": round(pension_left, 2),
    }


def evaluate_fee_impact(
    portfolio_value: float,
    weighted_ter: float,
    platform_fee_rate: float,
    annual_gross_return: float,
    years: int,
) -> Dict[str, Any]:
    """US-34: Compute compounded fee erosion over an investment horizon."""
    if portfolio_value <= 0:
        raise ValidationError("portfolio_value must be positive.")
    if weighted_ter < 0 or platform_fee_rate < 0 or weighted_ter + platform_fee_rate >= 0.15:
        raise ValidationError("Total annual fee rate must be in [0, 0.15).")
    if annual_gross_return < -0.5 or annual_gross_return > 0.5:
        raise ValidationError("annual_gross_return must be between -0.5 and 0.5.")
    if isinstance(years, bool) or not isinstance(years, int) or years < 1 or years > 60:
        raise ValidationError("years must be an integer between 1 and 60.")

    total_fee_rate = weighted_ter + platform_fee_rate
    gross_future = portfolio_value * ((1.0 + annual_gross_return) ** years)
    net_future = portfolio_value * ((1.0 + annual_gross_return - total_fee_rate) ** years)
    fee_erosion = max(0.0, gross_future - net_future)
    erosion_pct_of_gross = fee_erosion / gross_future if gross_future > 0 else 0.0

    if total_fee_rate <= 0.0035:
        fee_rating = "LOW_COST"
    elif total_fee_rate <= 0.0085:
        fee_rating = "MODERATE_COST"
    else:
        fee_rating = "HIGH_COST"

    return {
        "total_annual_fee_rate": round(total_fee_rate, 6),
        "gross_future_value": round(gross_future, 2),
        "net_future_value": round(net_future, 2),
        "compounded_fee_erosion": round(fee_erosion, 2),
        "erosion_pct_of_gross": round(erosion_pct_of_gross, 4),
        "fee_rating": fee_rating,
    }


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


def recommend_retirement_withdrawal(
    portfolio_value: float,
    years_in_retirement: int,
    prior_year_withdrawal: float,
    inflation_rate: float,
    annual_portfolio_return: float,
) -> Dict[str, Any]:
    """US-36: Compute dynamic guardrail retirement withdrawal amount and sustainability."""
    if portfolio_value <= 0 or years_in_retirement < 1 or years_in_retirement > 60:
        raise ValidationError("portfolio_value must be positive and years_in_retirement in 1..60.")
    if prior_year_withdrawal < 0:
        raise ValidationError("prior_year_withdrawal cannot be negative.")
    if inflation_rate < -0.05 or inflation_rate > 0.25:
        raise ValidationError("inflation_rate must be between -0.05 and 0.25.")

    base_rate = 0.04 if years_in_retirement >= 25 else 0.045
    if prior_year_withdrawal == 0:
        proposed = portfolio_value * base_rate
        rule_applied = "INITIAL_SWR"
    else:
        proposed = prior_year_withdrawal * (1.0 + inflation_rate)
        rule_applied = "INFLATION_ADJUSTED"

    withdrawal_rate = proposed / portfolio_value
    if withdrawal_rate > 0.055 or annual_portfolio_return < -0.10:
        proposed = proposed * 0.90
        rule_applied = "LOWER_GUARDRAIL_CUT"
    elif withdrawal_rate < 0.032 and annual_portfolio_return > 0.08:
        proposed = proposed * 1.10
        rule_applied = "UPPER_GUARDRAIL_RAISE"

    final_rate = proposed / portfolio_value
    sustainable = final_rate <= 0.055

    return {
        "recommended_annual_withdrawal": round(proposed, 2),
        "recommended_monthly_withdrawal": round(proposed / 12.0, 2),
        "effective_withdrawal_rate": round(final_rate, 4),
        "rule_applied": rule_applied,
        "is_sustainable": sustainable,
    }
