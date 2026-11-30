# US28 – Independent Execution Paths

## 1. Objective

Identify independent execution paths within the `validate_financial_goal()` function based on its control flow and cyclomatic complexity.

## 2. Decision Node Identification

| Node | Decision condition |
|---|---|
| D1 | Target amount is not numeric |
| D2 | Target amount is not finite |
| D3 | Target amount is less than or equal to zero |
| D4 | Current savings are not numeric |
| D5 | Current savings are not finite |
| D6 | Current savings are negative |
| D7 | Duration is not an integer |
| D8 | Duration is less than or equal to zero |
| D9 | Priority is invalid |
| D10 | Duration is less than or equal to 12 |
| D11 | Duration is less than or equal to 60 |
| D12 | Current savings are greater than or equal to the target |

## 3. Cyclomatic Complexity

Cyclomatic complexity = Number of binary decision nodes + 1

V(G) = 12 + 1 = 13

This calculation agrees with the Radon complexity result of 13 (Grade C).

## 4. Independent Execution Paths

Notation:

- S: Start
- T: True decision outcome
- F: False decision outcome
- E: Exception
- R: Return result
- X: Exit

| Path | Execution sequence |
|---|---|
| P01 | S → D1(T) → E → X |
| P02 | S → D1(F) → D2(T) → E → X |
| P03 | S → D1(F) → D2(F) → D3(T) → E → X |
| P04 | S → D1(F) → D2(F) → D3(F) → D4(T) → E → X |
| P05 | S → D1(F) → D2(F) → D3(F) → D4(F) → D5(T) → E → X |
| P06 | S → D1(F) → D2(F) → D3(F) → D4(F) → D5(F) → D6(T) → E → X |
| P07 | S → D1(F) → D2(F) → D3(F) → D4(F) → D5(F) → D6(F) → D7(T) → E → X |
| P08 | S → D1(F) → D2(F) → D3(F) → D4(F) → D5(F) → D6(F) → D7(F) → D8(T) → E → X |
| P09 | S → D1(F) → D2(F) → D3(F) → D4(F) → D5(F) → D6(F) → D7(F) → D8(F) → D9(T) → E → X |
| P10 | S → D1–D9(F) → D10(T) → D12(F) → R → X |
| P11 | S → D1–D9(F) → D10(F) → D11(T) → D12(F) → R → X |
| P12 | S → D1–D9(F) → D10(F) → D11(F) → D12(F) → R → X |
| P13 | S → D1–D9(F) → D10(T) → D12(T) → R → X |

D1–D9(F) indicates that all nine validation decisions evaluate to false.

## 5. Path Traceability

| Path | Test ID | Expected outcome | Test status |
|---|---|---|---|
| P01 | BP01 | Invalid target type | Pass |
| P02 | BP02 | Non-finite target | Pass |
| P03 | BP03 | Non-positive target | Pass |
| P04 | BP04 | Invalid savings type | Pass |
| P05 | BP05 | Non-finite savings | Pass |
| P06 | BP06 | Negative savings | Pass |
| P07 | BP07 | Invalid duration type | Pass |
| P08 | BP08 | Non-positive duration | Pass |
| P09 | BP09 | Invalid priority | Pass |
| P10 | BP10 | Short-term, in-progress | Pass |
| P11 | BP11 | Medium-term, in-progress | Pass |
| P12 | BP12 | Long-term, in-progress | Pass |
| P13 | BP13 | Short-term, achieved | Pass |

## 6. Independence Justification

The selected paths introduce distinct control flow edges when considered in sequence. The first nine paths exercise separate validation failure outcomes. The remaining four paths exercise successful validation, duration classification and goal completion.

Compound Boolean conditions are represented as separate decision nodes to account for Python's short-circuit evaluation.

## 7. Execution Evidence

- Basis path test cases: 13
- Total accumulated tests: 127
- Test pass rate: 100%
- Module branch coverage: 100%
- US28 statement coverage: 100%
- Combined module coverage: 96.08%
- Total test execution time: 0.094 seconds

## 8. Limitations

Independent path testing exercises a basis set of execution paths rather than every possible execution path or input combination.

The measured branch coverage does not independently establish complete condition coverage.

US29 and US30 remain outside the current implementation scope.

## 9. Conclusion

The 13 selected execution paths provide systematic structural testing of financial goal validation, classification and completion logic. All corresponding test cases passed successfully within the accumulated test suite.