"""White-Box Research Component: Concolic Testing for Member 1 (US-01..US-10).

Tool: Python unittest + coverage.py
Methodology:
    Concolic (Concrete + Symbolic) execution begins with a concrete seed input,
    records the symbolic path condition along the concrete execution trace, then
    systematically negates branch predicates (FIFO/DFS) to synthesize new concrete
    inputs covering unexplored paths.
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


class TestMember1ConcolicTesting(unittest.TestCase):
    """Concolic testing trace suites for Member 1."""

    def test_concolic_us01_and_us02_negation_chain(self):
        # Seed 0 (US-01): (age=25, inc=30000, sav=2000) -> PC: sav<50k AND inc<75k -> RETAIL
        # Negate (inc >= 75k): Seed 1 (inc=80000, sav=2000) -> AFFLUENT
        # Negate (sav >= 250k): Seed 2 (inc=80000, sav=300000) -> HIGH_NET_WORTH
        self.assertEqual(create_investor_profile("C0", "S0", 25, 30000, 1000, 2000, 0).investor_tier, "RETAIL")
        self.assertEqual(create_investor_profile("C1", "S1", 25, 80000, 1000, 2000, 0).investor_tier, "AFFLUENT")
        self.assertEqual(create_investor_profile("C2", "S2", 25, 80000, 1000, 300000, 0).investor_tier, "HIGH_NET_WORTH")

        # Seed 0 (US-02): (age=25, h=10, s=5, 'HOLD', 'INTERMEDIATE') -> score=16+14+5+22+12=69 (Wait: age<30->20 -> 71 GROWTH)
        # Negate horizon<=2: Seed 1 (age=25, h=2, s=5, 'HOLD', 'INTERMEDIATE') -> capped at 45 (BALANCED)
        self.assertEqual(assess_risk_tolerance(25, 10, 5, "HOLD", "INTERMEDIATE")["risk_category"], "GROWTH")
        self.assertEqual(assess_risk_tolerance(25, 2, 5, "HOLD", "INTERMEDIATE")["risk_category"], "BALANCED")

    def test_concolic_us03_to_us07_negation_chain(self):
        # US-03 Seed 0 -> ADEQUATE; negate ratio>=1.0 -> PARTIAL; negate ratio>=0.5 -> CRITICAL
        self.assertEqual(calculate_emergency_fund_target(1000, "STUDENT", 0, 3000)["status"], "ADEQUATE")
        self.assertEqual(calculate_emergency_fund_target(1000, "STUDENT", 0, 2000)["status"], "PARTIAL")
        self.assertEqual(calculate_emergency_fund_target(1000, "STUDENT", 0, 1000)["status"], "CRITICAL")

        # US-04 Seed 0 -> ON_TRACK; negate funding_ratio>=1.0 -> ADJUST_CONTRIBUTION; negate >=0.8 -> EXTEND_HORIZON
        self.assertEqual(evaluate_investment_goal(InvestmentGoal("CG1", "A", 10000, 8000, 500, 3, 0.05, 0.02))["feasibility"], "ON_TRACK")
        self.assertEqual(evaluate_investment_goal(InvestmentGoal("CG2", "B", 100000, 65000, 200, 5, 0.07, 0.02))["feasibility"], "ADJUST_CONTRIBUTION")

        # US-05 Seed 0 (include_alternatives=True) -> negate -> False
        a_true = recommend_asset_allocation("BALANCED", 35, 10, True)
        a_false = recommend_asset_allocation("BALANCED", 35, 10, False)
        self.assertGreater(a_true["real_estate"], 0.0)
        self.assertEqual(a_false["real_estate"], 0.0)

        # US-06 Seed 0 (READY_TO_INVEST) -> negate dti<=0.25 -> BALANCED_INVEST_WITH_EXTRA_DEBT_PAY
        self.assertEqual(calculate_debt_to_income_readiness(5000, 500, 0.04, 0.07, "ADEQUATE")["recommendation"], "READY_TO_INVEST")
        self.assertEqual(calculate_debt_to_income_readiness(5000, 1500, 0.04, 0.07, "ADEQUATE")["recommendation"], "BALANCED_INVEST_WITH_EXTRA_DEBT_PAY")

        # US-07 Seed 0 (net_surplus <= 0) -> negate -> positive surplus
        self.assertEqual(compute_savings_capacity(12000, 1500, 0, 0.1)["capacity_status"], "DEFICIT")
        self.assertEqual(compute_savings_capacity(72000, 1500, 0, 0.2)["capacity_status"], "STRONG")

    def test_concolic_us08_to_us10_negation_chain(self):
        # US-08 -> US-09 -> US-10 concolic chain
        p = create_investor_profile("C10", "Concolic", 45, 75000, 2000, 20000, 1)
        adjust_profile_for_life_event(p, "MARRIAGE")
        self.assertTrue(validate_kyc_suitability(p, 2, 3, 5000)["suitable"])
        # Negate product_risk_tier <= max_tier
        self.assertFalse(validate_kyc_suitability(p, 5, 3, 5000)["suitable"])
        summary = generate_investor_summary(p, 200, 0.05)
        self.assertIn(summary["health_rating"], ("EXCELLENT", "GOOD", "FAIR", "NEEDS_ATTENTION"))


if __name__ == "__main__":
    unittest.main()
