"""Member 1 Module: Investor Profile, Risk Profiling, and Financial Goal Planning.

Implements User Stories US-01 through US-10.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import (
    ASSET_CLASSES,
    LIFE_EVENTS,
    RISK_CATEGORIES,
    InvestmentGoal,
    InvestorProfile,
    ValidationError,
)


def calculate_emergency_fund_target(
    monthly_expenses: float,
    employment_type: str,
    dependents: int,
    liquid_savings: float,
    has_partner_income: bool = False,
) -> Dict[str, Any]:
    """US-03: Compute recommended emergency reserve months, target cash, and status."""
    if monthly_expenses <= 0:
        raise ValidationError("monthly_expenses must be greater than zero.")
    if liquid_savings < 0:
        raise ValidationError("liquid_savings cannot be negative.")
    if isinstance(dependents, bool) or not isinstance(dependents, int) or dependents < 0:
        raise ValidationError("dependents must be a non-negative integer.")

    base_months_map = {
        "SALARIED": 4,
        "SELF_EMPLOYED": 7,
        "CONTRACTOR": 6,
        "RETIRED": 9,
        "STUDENT": 3,
    }
    emp_key = employment_type.strip().upper() if isinstance(employment_type, str) else ""
    if emp_key not in base_months_map:
        raise ValidationError(f"employment_type must be one of {tuple(base_months_map.keys())}.")

    recommended_months = base_months_map[emp_key]
    if dependents > 0:
        recommended_months += min(3, dependents)
    if has_partner_income and emp_key != "RETIRED":
        recommended_months = max(3, recommended_months - 1)

    target_amount = round(monthly_expenses * recommended_months, 2)
    shortfall = round(max(0.0, target_amount - liquid_savings), 2)
    surplus = round(max(0.0, liquid_savings - target_amount), 2)
    raw_ratio = liquid_savings / target_amount
    coverage_ratio = round(raw_ratio, 4)

    if raw_ratio >= 1.0:
        status = "ADEQUATE"
    elif raw_ratio >= 0.5:
        status = "PARTIAL"
    else:
        status = "CRITICAL"

    return {
        "recommended_months": recommended_months,
        "target_amount": target_amount,
        "shortfall": shortfall,
        "surplus": surplus,
        "coverage_ratio": coverage_ratio,
        "status": status,
    }


def evaluate_investment_goal(goal: InvestmentGoal) -> Dict[str, Any]:
    """US-04: Project inflation-adjusted goal future value and feasibility status."""
    if goal.target_amount <= 0:
        raise ValidationError("goal.target_amount must be greater than zero.")
    if goal.current_saved < 0 or goal.monthly_contribution < 0:
        raise ValidationError("current_saved and monthly_contribution cannot be negative.")
    if goal.horizon_years < 1 or goal.horizon_years > 60:
        raise ValidationError("horizon_years must be between 1 and 60.")
    if goal.expected_annual_return < -0.5 or goal.expected_annual_return > 0.5:
        raise ValidationError("expected_annual_return must be between -0.5 and 0.5.")
    if goal.inflation_rate < -0.1 or goal.inflation_rate > 0.3:
        raise ValidationError("inflation_rate must be between -0.1 and 0.3.")

    inflation_adjusted_target = goal.target_amount * ((1.0 + goal.inflation_rate) ** goal.horizon_years)
    months = goal.horizon_years * 12
    monthly_rate = (1.0 + goal.expected_annual_return) ** (1.0 / 12.0) - 1.0

    if abs(monthly_rate) < 1e-9:
        projected_value = goal.current_saved + goal.monthly_contribution * months
        annuity_factor = float(months)
    else:
        growth_factor = (1.0 + monthly_rate) ** months
        annuity_factor = (growth_factor - 1.0) / monthly_rate
        projected_value = goal.current_saved * growth_factor + goal.monthly_contribution * annuity_factor

    gap = inflation_adjusted_target - projected_value
    funding_ratio = projected_value / inflation_adjusted_target if inflation_adjusted_target > 0 else 0.0

    required_extra_monthly = 0.0
    if gap > 0 and annuity_factor > 0:
        required_extra_monthly = gap / annuity_factor

    if funding_ratio >= 1.0:
        feasibility = "ON_TRACK"
    elif funding_ratio >= 0.80:
        feasibility = "ADJUST_CONTRIBUTION"
    elif funding_ratio >= 0.55:
        feasibility = "EXTEND_HORIZON"
    else:
        feasibility = "UNREALISTIC"

    return {
        "goal_id": goal.goal_id,
        "inflation_adjusted_target": round(inflation_adjusted_target, 2),
        "projected_value": round(projected_value, 2),
        "funding_ratio": round(funding_ratio, 4),
        "shortfall": round(max(0.0, gap), 2),
        "required_extra_monthly": round(max(0.0, required_extra_monthly), 2),
        "feasibility": feasibility,
    }


def recommend_asset_allocation(
    risk_category: str,
    age: int,
    horizon_years: int,
    include_alternatives: bool = True,
) -> Dict[str, float]:
    """US-05: Recommend normalized asset-class target weights summing to 1.0."""
    cat_upper = risk_category.strip().upper() if isinstance(risk_category, str) else ""
    if cat_upper not in RISK_CATEGORIES:
        raise ValidationError(f"risk_category must be one of {RISK_CATEGORIES}.")
    if isinstance(age, bool) or not isinstance(age, int) or age < 18 or age > 100:
        raise ValidationError("age must be an integer between 18 and 100.")
    if isinstance(horizon_years, bool) or not isinstance(horizon_years, int) or horizon_years < 1 or horizon_years > 60:
        raise ValidationError("horizon_years must be an integer between 1 and 60.")

    base_models: Dict[str, Dict[str, float]] = {
        "CONSERVATIVE": {"equities": 0.20, "bonds": 0.50, "cash": 0.25, "real_estate": 0.05, "commodities": 0.00},
        "MODERATE": {"equities": 0.40, "bonds": 0.40, "cash": 0.12, "real_estate": 0.05, "commodities": 0.03},
        "BALANCED": {"equities": 0.55, "bonds": 0.30, "cash": 0.05, "real_estate": 0.06, "commodities": 0.04},
        "GROWTH": {"equities": 0.72, "bonds": 0.16, "cash": 0.02, "real_estate": 0.06, "commodities": 0.04},
        "AGGRESSIVE": {"equities": 0.84, "bonds": 0.06, "cash": 0.00, "real_estate": 0.06, "commodities": 0.04},
    }
    weights = dict(base_models[cat_upper])

    # Age glide-path adjustment for older investors
    if age >= 60:
        shift = min(0.15, weights["equities"] * 0.25)
        weights["equities"] -= shift
        weights["bonds"] += shift * 0.7
        weights["cash"] += shift * 0.3

    # Short horizon shift toward liquid cash/bonds
    if horizon_years <= 3:
        eq_shift = weights["equities"] * 0.5
        weights["equities"] -= eq_shift
        weights["cash"] += eq_shift * 0.6
        weights["bonds"] += eq_shift * 0.4

    if not include_alternatives:
        alt_total = weights["real_estate"] + weights["commodities"]
        weights["real_estate"] = 0.0
        weights["commodities"] = 0.0
        weights["equities"] += alt_total * 0.6
        weights["bonds"] += alt_total * 0.4

    # Normalize cleanly to sum to exactly 1.0000
    rounded = {k: round(weights[k], 4) for k in ASSET_CLASSES}
    diff = round(1.0 - sum(rounded.values()), 4)
    rounded["bonds"] = round(rounded["bonds"] + diff, 4)
    return rounded


def calculate_debt_to_income_readiness(
    monthly_gross_income: float,
    monthly_debt_payments: float,
    highest_debt_apr: float,
    expected_market_return: float,
    emergency_fund_status: str,
) -> Dict[str, Any]:
    """US-06: Determine whether investor should prioritize debt repayment or investing."""
    if monthly_gross_income <= 0:
        raise ValidationError("monthly_gross_income must be greater than zero.")
    if monthly_debt_payments < 0 or highest_debt_apr < 0:
        raise ValidationError("debt payments and APR cannot be negative.")
    if expected_market_return < -0.5 or expected_market_return > 0.5:
        raise ValidationError("expected_market_return must be between -0.5 and 0.5.")

    status_key = emergency_fund_status.strip().upper() if isinstance(emergency_fund_status, str) else ""
    if status_key not in ("ADEQUATE", "PARTIAL", "CRITICAL"):
        raise ValidationError("emergency_fund_status must be ADEQUATE, PARTIAL, or CRITICAL.")

    dti_ratio = round(monthly_debt_payments / monthly_gross_income, 4)

    if status_key == "CRITICAL":
        recommendation = "BUILD_EMERGENCY_FUND_FIRST"
        invest_share = 0.0
    elif dti_ratio > 0.43 or highest_debt_apr >= 0.12:
        recommendation = "PAY_HIGH_INTEREST_DEBT"
        invest_share = 0.15 if status_key == "ADEQUATE" else 0.0
    elif highest_debt_apr > expected_market_return + 0.02:
        recommendation = "SPLIT_DEBT_AND_INVEST"
        invest_share = 0.40
    elif dti_ratio > 0.25:
        recommendation = "BALANCED_INVEST_WITH_EXTRA_DEBT_PAY"
        invest_share = 0.65
    else:
        recommendation = "READY_TO_INVEST"
        invest_share = 1.0 if status_key == "ADEQUATE" else 0.75

    return {
        "dti_ratio": dti_ratio,
        "recommendation": recommendation,
        "suggested_surplus_invest_share": invest_share,
    }


def generate_investor_summary(
    profile: InvestorProfile,
    monthly_debt_payments: float = 0.0,
    highest_debt_apr: float = 0.0,
) -> Dict[str, Any]:
    """US-10: Compute holistic investor financial health score (0-100) and action items."""
    if monthly_debt_payments < 0 or highest_debt_apr < 0:
        raise ValidationError("monthly_debt_payments and highest_debt_apr cannot be negative.")

    ef = calculate_emergency_fund_target(
        monthly_expenses=max(1.0, profile.monthly_expenses),
        employment_type=profile.employment_type,
        dependents=profile.dependents,
        liquid_savings=profile.liquid_savings,
    )
    monthly_income = max(1.0, profile.annual_income / 12.0)
    dti = calculate_debt_to_income_readiness(
        monthly_gross_income=monthly_income,
        monthly_debt_payments=monthly_debt_payments,
        highest_debt_apr=highest_debt_apr,
        expected_market_return=0.07,
        emergency_fund_status=ef["status"],
    )

    score = 40
    actions: List[str] = []

    if ef["status"] == "ADEQUATE":
        score += 25
    elif ef["status"] == "PARTIAL":
        score += 12
        actions.append(f"Increase emergency fund by {ef['shortfall']:.2f}.")
    else:
        actions.append(f"Urgently build emergency reserve (shortfall {ef['shortfall']:.2f}).")

    if dti["dti_ratio"] <= 0.20:
        score += 20
    elif dti["dti_ratio"] <= 0.36:
        score += 10
        actions.append("Keep debt-to-income ratio below 20% before increasing leverage.")
    else:
        actions.append("Prioritize reducing high debt-to-income ratio.")

    if len(profile.goals) == 0:
        actions.append("Define at least one measurable investment goal.")
    else:
        on_track_count = sum(1 for g in profile.goals if evaluate_investment_goal(g)["feasibility"] == "ON_TRACK")
        goal_points = int(15 * (on_track_count / len(profile.goals)))
        score += goal_points
        if on_track_count < len(profile.goals):
            actions.append("Review underfunded investment goals and adjust contributions.")

    score = max(0, min(100, score))
    if score >= 80:
        rating = "EXCELLENT"
    elif score >= 60:
        rating = "GOOD"
    elif score >= 40:
        rating = "FAIR"
    else:
        rating = "NEEDS_ATTENTION"

    return {
        "investor_id": profile.investor_id,
        "health_score": score,
        "health_rating": rating,
        "emergency_fund_status": ef["status"],
        "dti_recommendation": dti["recommendation"],
        "recommended_allocation": recommend_asset_allocation(profile.risk_category, profile.age, 10),
        "action_items": actions,
    }

