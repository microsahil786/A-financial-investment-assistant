# US28 – Symbolic Path Conditions

## 1. Objective

The objective is to derive logical constraints for each feasible execution path within the `validate_financial_goal()` function and identify concrete input values that satisfy these constraints.

## 2. Symbolic Variables

- T: Target amount
- S: Current savings
- D: Duration in months
- P: Financial goal priority

## 3. Constraint Definitions

| Constraint | Description |
|---|---|
| C1 | T has type int or float |
| C2 | T is finite |
| C3 | T > 0 |
| C4 | S has type int or float |
| C5 | S is finite |
| C6 | S ≥ 0 |
| C7 | D has type int |
| C8 | D > 0 |
| C9 | P belongs to {low, medium, high} |

Let V = C1 ∧ C2 ∧ C3 ∧ C4 ∧ C5 ∧ C6 ∧ C7 ∧ C8 ∧ C9.

V represents successful input validation.

## 4. Validation Failure Path Conditions

| Path | Path condition | Expected result |
|---|---|---|
| SE01 | ¬C1 | Target type error |
| SE02 | C1 ∧ ¬C2 | Target value error |
| SE03 | C1 ∧ C2 ∧ ¬C3 | Target value error |
| SE04 | C1–C3 ∧ ¬C4 | Savings type error |
| SE05 | C1–C4 ∧ ¬C5 | Savings value error |
| SE06 | C1–C5 ∧ ¬C6 | Savings value error |
| SE07 | C1–C6 ∧ ¬C7 | Duration type error |
| SE08 | C1–C7 ∧ ¬C8 | Duration value error |
| SE09 | C1–C8 ∧ ¬C9 | Priority error |

The notation C1–Cn represents the conjunction of all constraints from C1 to Cn.

## 5. Successful Path Conditions

| Path | Path condition | Classification | Status |
|---|---|---|---|
| SE10 | V ∧ D ≤ 12 ∧ S < T | Short-term | In-progress |
| SE11 | V ∧ D ≤ 12 ∧ S ≥ T | Short-term | Achieved |
| SE12 | V ∧ 12 < D ≤ 60 ∧ S < T | Medium-term | In-progress |
| SE13 | V ∧ 12 < D ≤ 60 ∧ S ≥ T | Medium-term | Achieved |
| SE14 | V ∧ D > 60 ∧ S < T | Long-term | In-progress |
| SE15 | V ∧ D > 60 ∧ S ≥ T | Long-term | Achieved |

## 6. Constraint Satisfaction and Concrete Inputs

| Path | Target | Savings | Duration | Priority |
|---|---|---|---|---|
| SE01 | "10000" | 2000 | 24 | high |
| SE02 | Infinity | 2000 | 24 | high |
| SE03 | 0 | 2000 | 24 | high |
| SE04 | 10000 | "2000" | 24 | high |
| SE05 | 10000 | Infinity | 24 | high |
| SE06 | 10000 | -1 | 24 | high |
| SE07 | 10000 | 2000 | 12.5 | high |
| SE08 | 10000 | 2000 | 0 | high |
| SE09 | 10000 | 2000 | 24 | urgent |
| SE10 | 10000 | 2000 | 12 | high |
| SE11 | 10000 | 10000 | 12 | high |
| SE12 | 10000 | 2000 | 24 | medium |
| SE13 | 10000 | 10000 | 24 | medium |
| SE14 | 10000 | 2000 | 61 | low |
| SE15 | 10000 | 10000 | 61 | low |

## 7. Infeasible Path Examples

The following constraint combinations are infeasible:

- D ≤ 12 ∧ D > 60
- S < T ∧ S ≥ T
- T > 0 ∧ T ≤ 0
- S ≥ 0 ∧ S < 0

These combinations contain contradictory constraints and cannot be satisfied simultaneously.

## 8. Path Feasibility Analysis

- Identified feasible validation failure paths: 9
- Identified feasible successful paths: 6
- Total feasible paths within the model: 15
- Independent basis paths: 13
- Cyclomatic complexity: 13

## 9. Limitations

The path constraints were derived and solved manually. No automated constraint solver was used during this stage.

The analysis covers the explicit validation and classification logic rather than all possible Python runtime behaviours.

## 10. Conclusion

The derived path conditions provide concrete input examples for each of the 15 modelled execution paths. These inputs form the basis of executable symbolic-path-derived tests and subsequent concolic testing.