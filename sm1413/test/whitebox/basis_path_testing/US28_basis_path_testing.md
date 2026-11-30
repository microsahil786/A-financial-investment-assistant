# US28 – Basis Path Testing

## 1. Objective

The objective of basis path testing is to systematically exercise the independent control flow paths within the `validate_financial_goal()` function and verify its validation, classification and goal completion logic.

## 2. Cyclomatic Complexity

- Function: `validate_financial_goal()`
- Cyclomatic complexity: 13
- Radon complexity grade: C
- Designed basis path test cases: 13

Compound Boolean expressions are considered separately when calculating cyclomatic complexity.

## 3. Test Cases

| Test ID | Target | Savings | Months | Priority | Expected Result | Actual Result |
|---|---|---|---|---|---|---|
| BP01 | "10000" | 2000 | 24 | high | ValueError | Pass |
| BP02 | Infinity | 2000 | 24 | high | ValueError | Pass |
| BP03 | 0 | 2000 | 24 | high | ValueError | Pass |
| BP04 | 10000 | "2000" | 24 | high | ValueError | Pass |
| BP05 | 10000 | Infinity | 24 | high | ValueError | Pass |
| BP06 | 10000 | -1 | 24 | high | ValueError | Pass |
| BP07 | 10000 | 2000 | 12.5 | high | ValueError | Pass |
| BP08 | 10000 | 2000 | 0 | high | ValueError | Pass |
| BP09 | 10000 | 2000 | 24 | urgent | ValueError | Pass |
| BP10 | 10000 | 2000 | 12 | high | Short-term, in-progress | Pass |
| BP11 | 10000 | 2000 | 24 | medium | Medium-term, in-progress | Pass |
| BP12 | 10000 | 2000 | 61 | low | Long-term, in-progress | Pass |
| BP13 | 10000 | 10000 | 12 | high | Short-term, achieved | Pass |

## 4. Execution Results

- Total accumulated test cases: 127
- Successful tests: 127
- Failed tests: 0
- Errors: 0
- Test pass rate: 100%
- Execution time: 0.094 seconds
- Module statement coverage: 93.55%
- Module branch coverage: 100%
- Combined module coverage: 96.08%
- Uncovered lines: 66 and 72

## 5. Coverage Analysis

The remaining uncovered statements belong to the unimplemented US29 and US30 functions. These functions are outside the current US28 implementation scope.

The implemented US28 function has achieved full statement coverage, and all measured branches within the module have been exercised.

## 6. Limitations

Basis path testing does not guarantee the absence of software defects. Full branch coverage also does not establish that every possible combination of Boolean conditions or execution paths has been tested.

The independence of the selected paths should be demonstrated against the control flow graph.

## 7. Conclusion

All 127 accumulated tests executed successfully. The basis path test cases exercise input validation, financial goal classification and goal completion logic. The measured combined module coverage exceeds the stated minimum coverage target of 85% for this stage of development.