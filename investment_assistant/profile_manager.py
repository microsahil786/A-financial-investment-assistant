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


def _require_non_empty_str(value: str, field_name: str) -> str:
    """Validate that a string field is non-empty after stripping whitespace."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} must be a non-empty string.")
    return value.strip()


def create_investor_profile(
    investor_id: str,
    name: str,
    age: int,
    annual_income: float,
    monthly_expenses: float,
    liquid_savings: float,
    dependents: int,
    employment_type: str = "SALARIED",
    knowledge_level: str = "INTERMEDIATE",
) -> InvestorProfile:
    """US-01: Create and validate a new investor profile with tier classification.

    Classifies investor_tier into RETAIL, AFFLUENT, or HIGH_NET_WORTH based on
    annual income and liquid savings, and validates regulatory age and cash-flow rules.
    """
    clean_id = _require_non_empty_str(investor_id, "investor_id")
    clean_name = _require_non_empty_str(name, "name")

    if isinstance(age, bool) or not isinstance(age, int) or age < 18 or age > 100:
        raise ValidationError("age must be an integer between 18 and 100.")
    if annual_income < 0:
        raise ValidationError("annual_income cannot be negative.")
    if monthly_expenses < 0:
        raise ValidationError("monthly_expenses cannot be negative.")
    if liquid_savings < 0:
        raise ValidationError("liquid_savings cannot be negative.")
    if isinstance(dependents, bool) or not isinstance(dependents, int) or dependents < 0 or dependents > 20:
        raise ValidationError("dependents must be an integer between 0 and 20.")

    valid_employment = ("SALARIED", "SELF_EMPLOYED", "CONTRACTOR", "RETIRED", "STUDENT")
    emp_upper = employment_type.strip().upper() if isinstance(employment_type, str) else ""
    if emp_upper not in valid_employment:
        raise ValidationError(f"employment_type must be one of {valid_employment}.")

    valid_knowledge = ("NOVICE", "INTERMEDIATE", "ADVANCED")
    know_upper = knowledge_level.strip().upper() if isinstance(knowledge_level, str) else ""
    if know_upper not in valid_knowledge:
        raise ValidationError(f"knowledge_level must be one of {valid_knowledge}.")

    if liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000):
        tier = "HIGH_NET_WORTH"
    elif liquid_savings >= 50000 or annual_income >= 75000:
        tier = "AFFLUENT"
    else:
        tier = "RETAIL"

    return InvestorProfile(
        investor_id=clean_id,
        name=clean_name,
        age=age,
        annual_income=round(float(annual_income), 2),
        monthly_expenses=round(float(monthly_expenses), 2),
        liquid_savings=round(float(liquid_savings), 2),
        dependents=dependents,
        employment_type=emp_upper,
        investor_tier=tier,
        knowledge_level=know_upper,
    )


def assess_risk_tolerance(
    age: int,
    horizon_years: int,
    income_stability_score: int,
    drawdown_reaction: str,
    knowledge_level: str,
) -> Dict[str, Any]:
    """US-02: Compute multi-factor investor risk score (0-100) and category."""
    if isinstance(age, bool) or not isinstance(age, int) or age < 18 or age > 100:
        raise ValidationError("age must be an integer between 18 and 100.")
    if isinstance(horizon_years, bool) or not isinstance(horizon_years, int) or horizon_years < 1 or horizon_years > 60:
        raise ValidationError("horizon_years must be an integer between 1 and 60.")
    if (
        isinstance(income_stability_score, bool)
        or not isinstance(income_stability_score, int)
        or income_stability_score < 1
        or income_stability_score > 10
    ):
        raise ValidationError("income_stability_score must be an integer between 1 and 10.")

    reaction_points = {
        "SELL_ALL": 5,
        "SELL_SOME": 12,
        "HOLD": 22,
        "BUY_MORE": 30,
    }
    reaction_key = drawdown_reaction.strip().upper() if isinstance(drawdown_reaction, str) else ""
    if reaction_key not in reaction_points:
        raise ValidationError(f"drawdown_reaction must be one of {tuple(reaction_points.keys())}.")

    knowledge_points = {"NOVICE": 5, "INTERMEDIATE": 12, "ADVANCED": 20}
    knowledge_key = knowledge_level.strip().upper() if isinstance(knowledge_level, str) else ""
    if knowledge_key not in knowledge_points:
        raise ValidationError(f"knowledge_level must be one of {tuple(knowledge_points.keys())}.")

    if age < 30:
        age_score = 20
    elif age < 45:
        age_score = 16
    elif age < 60:
        age_score = 10
    else:
        age_score = 4

    if horizon_years >= 15:
        horizon_score = 20
    elif horizon_years >= 7:
        horizon_score = 14
    elif horizon_years >= 3:
        horizon_score = 8
    else:
        horizon_score = 2

    stability_score = income_stability_score  # 1..10
    total_score = age_score + horizon_score + stability_score + reaction_points[reaction_key] + knowledge_points[knowledge_key]
    total_score = max(0, min(100, total_score))

    # Short horizon guardrail caps effective risk level
    if horizon_years <= 2 and total_score > 45:
        total_score = 45

    if total_score < 25:
        category = "CONSERVATIVE"
    elif total_score < 45:
        category = "MODERATE"
    elif total_score < 65:
        category = "BALANCED"
    elif total_score < 82:
        category = "GROWTH"
    else:
        category = "AGGRESSIVE"

    return {
        "risk_score": total_score,
        "risk_category": category,
        "components": {
            "age_score": age_score,
            "horizon_score": horizon_score,
            "stability_score": stability_score,
            "reaction_score": reaction_points[reaction_key],
            "knowledge_score": knowledge_points[knowledge_key],
        },
    }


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


def compute_savings_capacity(
    annual_income: float,
    monthly_expenses: float,
    monthly_debt_payments: float,
    effective_tax_rate: float,
    emergency_shortfall: float = 0.0,
) -> Dict[str, Any]:
    """US-07: Compute monthly net income, free surplus, and investable capacity."""
    if annual_income < 0 or monthly_expenses < 0 or monthly_debt_payments < 0 or emergency_shortfall < 0:
        raise ValidationError("Financial amounts cannot be negative.")
    if effective_tax_rate < 0 or effective_tax_rate >= 0.75:
        raise ValidationError("effective_tax_rate must be in [0.0, 0.75).")

    monthly_net_income = (annual_income * (1.0 - effective_tax_rate)) / 12.0
    net_surplus = monthly_net_income - monthly_expenses - monthly_debt_payments

    if net_surplus <= 0:
        return {
            "monthly_net_income": round(monthly_net_income, 2),
            "net_surplus": round(net_surplus, 2),
            "emergency_allocation": 0.0,
            "investable_monthly_capacity": 0.0,
            "capacity_status": "DEFICIT" if net_surplus < 0 else "BREAK_EVEN",
        }

    if emergency_shortfall > 0:
        emergency_alloc = min(net_surplus * 0.5, emergency_shortfall / 6.0)
    else:
        emergency_alloc = 0.0

    investable = max(0.0, net_surplus - emergency_alloc)
    savings_rate = investable / monthly_net_income if monthly_net_income > 0 else 0.0

    if savings_rate >= 0.20:
        status = "STRONG"
    elif savings_rate >= 0.10:
        status = "MODERATE"
    else:
        status = "CONSTRAINED"

    return {
        "monthly_net_income": round(monthly_net_income, 2),
        "net_surplus": round(net_surplus, 2),
        "emergency_allocation": round(emergency_alloc, 2),
        "investable_monthly_capacity": round(investable, 2),
        "capacity_status": status,
    }


def adjust_profile_for_life_event(
    profile: InvestorProfile,
    event_type: str,
    financial_impact: float = 0.0,
) -> Dict[str, Any]:
    """US-08: Adjust investor savings, expenses, and risk score after a major life event."""
    event_key = event_type.strip().upper() if isinstance(event_type, str) else ""
    if event_key not in LIFE_EVENTS:
        raise ValidationError(f"event_type must be one of {LIFE_EVENTS}.")
    if financial_impact < 0:
        raise ValidationError("financial_impact must be non-negative.")

    old_score = profile.risk_score
    if event_key == "MARRIAGE":
        profile.monthly_expenses = round(profile.monthly_expenses * 1.15, 2)
        profile.risk_score = max(10, profile.risk_score - 3)
    elif event_key == "CHILD":
        profile.dependents += 1
        profile.monthly_expenses = round(profile.monthly_expenses + max(350.0, financial_impact), 2)
        profile.risk_score = max(10, profile.risk_score - 8)
    elif event_key == "JOB_LOSS":
        profile.employment_type = "CONTRACTOR"
        profile.liquid_savings = round(max(0.0, profile.liquid_savings - financial_impact), 2)
        profile.risk_score = max(10, profile.risk_score - 20)
    elif event_key == "RETIREMENT_NEAR":
        profile.risk_score = max(10, min(profile.risk_score, 45) - 5)
    elif event_key == "WINDFALL":
        profile.liquid_savings = round(profile.liquid_savings + financial_impact, 2)
        if financial_impact >= 100000:
            profile.investor_tier = "HIGH_NET_WORTH"
        elif profile.liquid_savings >= 50000 and profile.investor_tier == "RETAIL":
            profile.investor_tier = "AFFLUENT"
        profile.risk_score = min(95, profile.risk_score + 5)

    if profile.risk_score < 25:
        profile.risk_category = "CONSERVATIVE"
    elif profile.risk_score < 45:
        profile.risk_category = "MODERATE"
    elif profile.risk_score < 65:
        profile.risk_category = "BALANCED"
    elif profile.risk_score < 82:
        profile.risk_category = "GROWTH"
    else:
        profile.risk_category = "AGGRESSIVE"

    return {
        "event_type": event_key,
        "previous_risk_score": old_score,
        "new_risk_score": profile.risk_score,
        "new_risk_category": profile.risk_category,
        "updated_liquid_savings": profile.liquid_savings,
        "updated_monthly_expenses": profile.monthly_expenses,
        "updated_dependents": profile.dependents,
    }


def validate_kyc_suitability(
    profile: InvestorProfile,
    product_risk_tier: int,
    lockup_years: int,
    investment_amount: float,
) -> Dict[str, Any]:
    """US-09: Perform regulatory suitability and capacity-for-loss check for a product."""
    if isinstance(product_risk_tier, bool) or not isinstance(product_risk_tier, int) or product_risk_tier < 1 or product_risk_tier > 5:
        raise ValidationError("product_risk_tier must be an integer between 1 and 5.")
    if isinstance(lockup_years, bool) or not isinstance(lockup_years, int) or lockup_years < 0 or lockup_years > 40:
        raise ValidationError("lockup_years must be an integer between 0 and 40.")
    if investment_amount <= 0:
        raise ValidationError("investment_amount must be greater than zero.")

    category_tier_limit = {
        "CONSERVATIVE": 1,
        "MODERATE": 2,
        "BALANCED": 3,
        "GROWTH": 4,
        "AGGRESSIVE": 5,
    }
    max_tier = category_tier_limit.get(profile.risk_category, 3)
    reasons: List[str] = []

    if product_risk_tier > max_tier:
        reasons.append(f"Product risk tier {product_risk_tier} exceeds profile limit {max_tier}.")
    if product_risk_tier >= 4 and profile.knowledge_level == "NOVICE":
        reasons.append("High-risk product is unsuitable for NOVICE knowledge level.")
    if investment_amount > profile.liquid_savings:
        reasons.append("Investment amount exceeds available liquid savings.")
    elif profile.liquid_savings - investment_amount < profile.monthly_expenses * 3:
        reasons.append("Investment leaves fewer than 3 months of liquid emergency expenses.")
    if lockup_years > 5 and profile.age >= 68:
        reasons.append("Long lock-up period is unsuitable for investor aged 68 or above.")

    suitable = len(reasons) == 0
    return {
        "suitable": suitable,
        "max_allowed_risk_tier": max_tier,
        "reasons": reasons,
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
