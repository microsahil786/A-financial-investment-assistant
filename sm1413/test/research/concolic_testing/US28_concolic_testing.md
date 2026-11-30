# US28 – Concolic Testing
## 1. Objective

The objective of concolic testing is to explore alternative
execution paths within the financial goal validation function
by combining concrete execution with symbolic constraints.

## 2. Function Under Test

- Module: sm1413/financial_goals.py
- Function: validate_financial_goal()
- User Story: US28
- Constraint Solver: Z3
- Testing Framework: Python unittest

## 3. Symbolic Variables

| Variable | Description |
|----------|-------------|
| T | Target amount |
| S | Current savings |
| D | Investment duration |
| P | Financial goal priority |

## 4. Initial Concrete Input

- Target amount: 10000
- Current savings: 2000
- Duration: 24 months
- Priority: high

Expected classification: medium-term
Expected status: in-progress
Expected remaining amount: 8000

## 5. Initial Path Constraints

T > 0
S >= 0
D > 0
D > 12
D <= 60
S < T

## 6. Testing Methodology

1. Execute the initial concrete input.
2. Record symbolic predicates using the path model.
3. Construct the corresponding path constraints.
4. Negate an individual path predicate.
5. Preserve preceding path constraints.
6. Use Z3 to solve the modified constraints.
7. Generate alternative concrete inputs.
8. Execute the original financial validation function.
9. Compare expected and actual outcomes.
10. Repeat until all modelled paths are explored.

## 7. Expected Path Outcomes

| Path | Expected Outcome |
|------|------------------|
| CP01 | Invalid target amount |
| CP02 | Invalid current savings |
| CP03 | Invalid duration |
| CP04 | Short-term, achieved |
| CP05 | Short-term, in-progress |
| CP06 | Medium-term, achieved |
| CP07 | Medium-term, in-progress |
| CP08 | Long-term, achieved |
| CP09 | Long-term, in-progress |

## 8. Path Negation Example

Original condition:

D <= 60

Negated condition:

D > 60

Example satisfying input:

T = 10000
S = 2000
D = 61
P = high

Expected outcome:

Classification: long-term
Status: in-progress
Remaining amount: 8000

## 9. Coverage Results

| Metric | Actual Result |
|--------|---------------|
| Total statements | 31 |
| Executed statements | 29 |
| Missing statements | 2 |
| Statement coverage | 94% |
| Branch coverage | 100% |
| Combined coverage | 96% |
| Partial branches | 0 |
| Coverage target | 85% |
| Coverage target achieved | Yes |

These results represent the cumulative test suite coverage
of financial_goals.py, not concolic testing alone.

## 10. Limitations

- The approach uses a manually constructed symbolic path model
  rather than direct instrumentation of the original function.
- Symbolic inputs are restricted to bounded integers.
- Invalid data types and invalid priorities are not explored
  by this concolic model.
- NaN and infinity are tested separately.
- The two uncovered statements belong to the unimplemented
  US29 and US30 functions.
- Full branch coverage does not guarantee defect-free software.

## 11. Execution Evidence
## 11. Execution Evidence

| Metric | Expected | Actual |
|--------|----------|--------|
| Explored paths | 9 | 9 |
| Unique outcomes | 9 | 9 |
| Unittest methods | 1 | 1 |
| Failed tests | 0 | 0 |
| Test pass rate | 100% | 100% |
| Execution time | Not specified | 0.241 seconds |
| Execution status | Pass | Pass |

All nine modelled execution paths were successfully
explored using Z3-generated concrete inputs.

The original financial goal validation function
produced the expected outcomes for all explored paths.

Final result: PASS.

## 12. Conclusion

Model-based concolic testing complements the existing
black-box and white-box testing techniques by using symbolic
constraints to generate alternative concrete inputs.

The cumulative coverage of 96% exceeds the specified
85% coverage target.