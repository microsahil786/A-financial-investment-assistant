"""Member 4 Module (Part 3): Text-Based Advisory Reporting & CLI Dispatcher.

Implements User Stories US-39 and US-40.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List

from investment_assistant.analytics_engine import (
    rank_investment_opportunities,
    run_stress_test_scenario,
)
from investment_assistant.models import (
    ApplicationState,
    InvestmentAssistantError,
    InvestmentGoal,
    ValidationError,
)
from investment_assistant.portfolio_manager import (
    calculate_portfolio_valuation,
    check_rebalancing_needed,
    create_portfolio,
    execute_buy_order,
    execute_sell_order,
    generate_rebalance_plan,
)
from investment_assistant.profile_manager import (
    assess_risk_tolerance,
    create_investor_profile,
    generate_investor_summary,
    recommend_asset_allocation,
)
from investment_assistant.storage import load_application_state, save_application_state
from investment_assistant.tax_and_advisory import (
    calculate_capital_gains_tax,
    generate_market_alerts,
    identify_tax_loss_harvesting,
)


def export_investment_report_text(
    state: ApplicationState,
    investor_id: str,
    portfolio_id: str,
    output_path: str | None = None,
) -> str:
    """US-39: Format a complete plain-text financial advisory report and optionally save it."""
    if investor_id not in state.investors:
        raise ValidationError(f"Investor '{investor_id}' not found in state.")
    if portfolio_id not in state.portfolios:
        raise ValidationError(f"Portfolio '{portfolio_id}' not found in state.")

    investor = state.investors[investor_id]
    portfolio = state.portfolios[portfolio_id]

    summary = generate_investor_summary(investor)
    valuation = calculate_portfolio_valuation(portfolio, state.market_prices)
    rebalance = generate_rebalance_plan(portfolio, state.market_prices)
    alerts = generate_market_alerts(portfolio, state.market_prices)
    tlh = identify_tax_loss_harvesting(portfolio, state.market_prices)

    class_vals = {
        cls: valuation["total_value"] * valuation["class_weights"].get(cls, 0.0)
        for cls in ("equities", "bonds", "cash", "real_estate", "commodities")
    }
    stress = (
        run_stress_test_scenario(class_vals, "MARKET_CRASH")
        if valuation["total_value"] > 0
        else None
    )

    lines: List[str] = [
        "=" * 72,
        f"FINANCIAL INVESTMENT ASSISTANT REPORT - {investor.name} ({investor.investor_id})",
        "=" * 72,
        f"Tier: {investor.investor_tier} | Risk: {investor.risk_category} ({investor.risk_score}/100)",
        f"Financial Health: {summary['health_score']}/100 ({summary['health_rating']})",
        f"Emergency Fund Status: {summary['emergency_fund_status']}",
        "-" * 72,
        f"PORTFOLIO: {portfolio.name} ({portfolio.portfolio_id}) [{portfolio.currency}]",
        f"Total Value: {valuation['total_value']:.2f} | Cash: {valuation['cash_balance']:.2f}",
        f"Unrealized P&L: {valuation['unrealized_pnl']:.2f} ({valuation['unrealized_pnl_pct']:.2f}%)",
        "Holdings:",
    ]

    if not valuation["holdings"]:
        lines.append("  (No active asset holdings)")
    else:
        for h in valuation["holdings"]:
            lines.append(
                f"  - {h['ticker']} [{h['asset_class']}]: qty={h['quantity']} "
                f"@ {h['market_price']:.2f} = {h['market_value']:.2f} "
                f"(P&L: {h['unrealized_pnl']:+.2f})"
            )

    lines.append("-" * 72)
    lines.append(f"Rebalancing Required: {'YES' if rebalance['rebalance_required'] else 'NO'}")
    for act in rebalance["actions"]:
        lines.append(
            f"  * {act['action']} {act['asset_class']}: {act['amount']:.2f} "
            f"(actual {act['current_weight']*100:.1f}% vs target {act['target_weight']*100:.1f}%)"
        )

    if stress is not None:
        lines.append(
            f"Market Crash Stress Test: {stress['impact_pct']*100:.2f}% "
            f"(Post-Shock: {stress['post_shock_value']:.2f}, Severity: {stress['severity']})"
        )

    lines.append(f"Tax-Loss Harvesting Candidates: {len(tlh)}")
    lines.append(f"Active Alerts ({len(alerts)}):")
    for alert in alerts:
        lines.append(f"  [{alert.severity}] {alert.category} ({alert.ticker}): {alert.message}")

    if summary["action_items"]:
        lines.append("Recommended Actions:")
        for item in summary["action_items"]:
            lines.append(f"  -> {item}")
    lines.append("=" * 72)

    report_text = "\n".join(lines)
    if output_path is not None and output_path.strip():
        abs_out = os.path.abspath(output_path.strip())
        parent = os.path.dirname(abs_out)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(abs_out, "w", encoding="utf-8") as handle:
            handle.write(report_text)

    return report_text


def create_sample_state() -> ApplicationState:
    """Create a realistic pre-populated ApplicationState for demo and CLI testing."""
    state = ApplicationState()
    investor = create_investor_profile(
        investor_id="INV-001",
        name="Alex Mercer",
        age=32,
        annual_income=82000.0,
        monthly_expenses=2800.0,
        liquid_savings=22000.0,
        dependents=1,
        employment_type="SALARIED",
        knowledge_level="INTERMEDIATE",
    )
    risk = assess_risk_tolerance(
        age=investor.age,
        horizon_years=15,
        income_stability_score=8,
        drawdown_reaction="HOLD",
        knowledge_level=investor.knowledge_level,
    )
    investor.risk_score = risk["risk_score"]
    investor.risk_category = risk["risk_category"]
    investor.goals.append(
        InvestmentGoal(
            goal_id="G-01",
            name="Retirement Nest Egg",
            target_amount=450000.0,
            current_saved=35000.0,
            monthly_contribution=950.0,
            horizon_years=25,
            expected_annual_return=0.07,
        )
    )
    state.investors[investor.investor_id] = investor

    target_alloc = recommend_asset_allocation(investor.risk_category, investor.age, 15)
    portfolio = create_portfolio(
        portfolio_id="PORT-001",
        owner_id=investor.investor_id,
        name="Core Long-Term Portfolio",
        currency="GBP",
        initial_cash=25000.0,
        target_allocation=target_alloc,
        fee_tier="STANDARD",
    )
    execute_buy_order(portfolio, "VWRL", "equities", 120.0, 100.0, sector="GLOBAL_INDEX", wrapper="ISA")
    execute_buy_order(portfolio, "IGLT", "bonds", 150.0, 40.0, sector="GOV_BONDS", wrapper="ISA")
    execute_buy_order(portfolio, "IUKP", "real_estate", 50.0, 30.0, sector="REAL_ESTATE", wrapper="TAXABLE")
    execute_buy_order(portfolio, "SGLN", "commodities", 30.0, 35.0, sector="GOLD", wrapper="TAXABLE")

    state.portfolios[portfolio.portfolio_id] = portfolio
    state.market_prices = {
        "VWRL": 112.0,
        "IGLT": 38.5,
        "IUKP": 22.0,
        "SGLN": 41.0,
    }
    return state

