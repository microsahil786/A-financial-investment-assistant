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

