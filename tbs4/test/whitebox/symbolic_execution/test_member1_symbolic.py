"""White-Box Research Component: Symbolic Execution for Member 1 (US-01..US-10).

Tool: Python unittest + coverage.py
Methodology:
    For each function, symbolic inputs (alpha_i) are traced down the Symbolic
    Execution Tree. At each conditional branch, a Path Condition (PC) is formed
    as a conjunction of symbolic predicates, and concrete test values satisfying
    each feasible PC are solved and executed.
"""

import unittest

from investment_assistant.models import InvestmentGoal
from investment_assistant.profile_manager import (
    adjust_profile_for_life_event,
    assess_risk_tolerance,
    calculate_debt_to_income_readiness,
    calculate_emergency_fund_target,
    compute_savings_capacity,
    create_investor_profile,
    evaluate_investment_goal,
    generate_investor_summary,
    recommend_asset_allocation,
    validate_kyc_suitability,
)


class TestMember1SymbolicExecution(unittest.TestCase):
    """Symbolic Execution path-condition verification for Member 1."""

    def test_symbolic_us01_investor_tier_tree(self):
        # Symbolic vars: inc = alpha_inc, sav = alpha_sav (with valid age=30, exp=1500, dep=0)
        # PC1: sav >= 250000 -> tier = HIGH_NET_WORTH
        # PC2: sav < 250000 AND inc >= 150000 AND sav >= 100000 -> tier = HIGH_NET_WORTH
        # PC3: sav < 250000 AND NOT(inc>=150000 AND sav>=100000) AND (sav >= 50000 OR inc >= 75000) -> AFFLUENT
        # PC4: sav < 50000 AND inc < 75000 -> RETAIL
        self.assertEqual(create_investor_profile("SE1", "A", 30, 30000, 1500, 250000, 0).investor_tier, "HIGH_NET_WORTH")
        self.assertEqual(create_investor_profile("SE2", "B", 30, 150000, 1500, 100000, 0).investor_tier, "HIGH_NET_WORTH")
        self.assertEqual(create_investor_profile("SE3", "C", 30, 75000, 1500, 10000, 0).investor_tier, "AFFLUENT")
        self.assertEqual(create_investor_profile("SE4", "D", 30, 40000, 1500, 10000, 0).investor_tier, "RETAIL")

    def test_symbolic_us02_risk_score_tree(self):
        # Symbolic vars: a = alpha_age, h = alpha_hor, s = alpha_stab, r = alpha_react, k = alpha_know
        # PC_cap: h <= 2 AND (age_score + hor_score + s + r_pts + k_pts) > 45 -> capped at 45 (BALANCED)
        # PC_low: a >= 60 AND h < 3 AND s=1 AND r='SELL_ALL' AND k='NOVICE' -> total = 4+2+1+5+5 = 17 < 25 (CONSERVATIVE)
        capped = assess_risk_tolerance(22, 2, 10, "BUY_MORE", "ADVANCED")
        self.assertEqual(capped["risk_score"], 45)
        self.assertEqual(capped["risk_category"], "BALANCED")
        low = assess_risk_tolerance(65, 1, 1, "SELL_ALL", "NOVICE")
        self.assertEqual(low["risk_score"], 17)
        self.assertEqual(low["risk_category"], "CONSERVATIVE")

    def test_symbolic_us03_us04_us05_paths(self):
        # US-03 PC: emp='CONTRACTOR', dep=2 -> months=6+2=8; partner=True -> months=7; sav=7*1000=7000 -> ratio=1.0 (ADEQUATE)
        self.assertEqual(calculate_emergency_fund_target(1000, "CONTRACTOR", 2, 7000, True)["status"], "ADEQUATE")
        # US-04 PC: monthly_rate == 0 (expected_annual_return = 0) -> linear annuity branch
        self.assertEqual(evaluate_investment_goal(InvestmentGoal("SG1", "Linear", 12000, 6000, 500, 1, 0.0, 0.0))["projected_value"], 12000.0)
        # US-05 PC: age >= 60 AND horizon <= 3 AND not include_alternatives
        alloc = recommend_asset_allocation("BALANCED", 62, 2, False)
        self.assertAlmostEqual(sum(alloc.values()), 1.0, places=4)

    def test_symbolic_us06_to_us10_paths(self):
        # US-06 PC: status='ADEQUATE' AND dti<=0.43 AND apr<0.12 AND apr > ret+0.02 -> SPLIT_DEBT_AND_INVEST
        self.assertEqual(calculate_debt_to_income_readiness(5000, 1000, 0.10, 0.07, "ADEQUATE")["recommendation"], "SPLIT_DEBT_AND_INVEST")
        # US-07 PC: net_surplus > 0 AND emergency_shortfall > 0 AND savings_rate >= 0.20
        cap = compute_savings_capacity(120000, 2000, 0, 0.20, 6000)
        self.assertEqual(cap["capacity_status"], "STRONG")
        # US-08 PC: event='JOB_LOSS' -> contractor + reduced savings + reduced risk score
        p = create_investor_profile("SE5", "E", 40, 60000, 2000, 12000, 0)
        p.risk_score = 50
        res = adjust_profile_for_life_event(p, "JOB_LOSS", 4000)
        self.assertEqual(res["new_risk_score"], 30)
        # US-09 PC: all suitability checks pass
        p.risk_category = "BALANCED"
        p.liquid_savings = 30000
        self.assertTrue(validate_kyc_suitability(p, 2, 2, 5000)["suitable"])
        # US-10 PC: summary with goals all ON_TRACK
        p.goals.append(InvestmentGoal("SG2", "Track", 10000, 8000, 500, 2, 0.06, 0.01))
        self.assertGreaterEqual(generate_investor_summary(p, 100, 0.03)["health_score"], 60)


if __name__ == "__main__":
    unittest.main()
