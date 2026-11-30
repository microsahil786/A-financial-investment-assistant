# US28 – Final Software Testing Report

## 1. Project Information

- Project: Financial Investment Assistant
- User Story: US28
- Module: Financial Goal Planning
- Sprint: 1
- Developer: Shabana Mahammad
- Student Username: sm1413
- Programming Language: Python
- Testing Framework: unittest
- Coverage Tool: Coverage.py
- Complexity Analysis Tool: Radon
- Constraint Solver: Z3

## 2. Testing Objective

The objective is to verify the correctness, reliability
and robustness of the financial goal validation function
against its specified acceptance criteria.

The testing process combines black-box, white-box,
symbolic and model-based concolic testing techniques.

## 3. Function Under Test

Module: sm1413/financial_goals.py

Function: validate_financial_goal()

Input parameters:

- target_amount
- current_savings
- duration_months
- priority

Output attributes:

- target_amount
- current_savings
- duration_months
- priority
- classification
- status
- remaining_amount

## 4. Testing Techniques

### 4.1 Black-box Testing

- Specification-based Testing
- Equivalence Partitioning
- Boundary Value Analysis
- Category Partition Method
- Random Testing

### 4.2 White-box Testing

- Statement Coverage Testing
- Branch Coverage Testing
- Condition Testing
- Loop Testing Analysis
- Basis Path Testing
- Control Flow Analysis
- Cyclomatic Complexity Analysis

### 4.3 Advanced Testing

- Symbolic Execution
- Symbolic Execution Tree
- Path Condition Analysis
- Model-based Concolic Testing

## 5. Final Coverage Results

| Metric | Result |
|--------|--------|
| Total module statements | 31 |
| Executed statements | 29 |
| Missing statements | 2 |
| Module statement coverage | 94% |
| Total branches | 20 |
| Covered branches | 20 |
| Branch coverage | 100% |
| Partial branches | 0 |
| Combined module coverage | 96% |
| Required coverage target | 85% |
| Coverage target achieved | Yes |

The two uncovered statements belong to the
unimplemented US29 and US30 functions.

## 6. Cyclomatic Complexity

| Metric | Result |
|--------|--------|
| Function | validate_financial_goal |
| Cyclomatic complexity | 13 |
| Radon complexity grade | C |

The complexity value indicates that the function
contains multiple decision points requiring systematic
testing of alternative execution paths.

## 7. Concolic Testing Results

| Metric | Result |
|--------|--------|
| Modelled paths | 9 |
| Explored paths | 9 |
| Unique outcomes | 9 |
| Failed concolic tests | 0 |
| Concolic test pass rate | 100% |
| Execution time | 0.241 seconds |
| Result | PASS |

## 8. Final Test Execution Summary
## 8. Final Test Execution Summary

| Metric | Actual Result |
|--------|---------------|
| Total tests executed | 143 |
| Tests passed | 143 |
| Tests failed | 0 |
| Test errors | 0 |
| Overall test pass rate | 100% |
| Execution time | 0.244 seconds |
| Combined module coverage | 96% |
| Branch coverage | 100% |
| Statement coverage | 94% |
| Final test execution status | PASS |

All 143 discovered tests executed successfully without
failures or errors.

The combined module coverage exceeded the specified
85% coverage target by 11 percentage points.

## 9. Limitations

- Loop testing is not directly applicable because the
  function contains no explicit iterative structures.
- Concolic testing uses a manually constructed model
  with bounded integer inputs.
- Complete branch coverage does not guarantee complete
  condition coverage or the absence of defects.
- Random testing cannot exhaustively explore all inputs.
- US29 and US30 are outside the scope of US28.
- Independent team review and laboratory verification
  remain pending.

## 10. Conclusion

The financial goal validation function has been
evaluated using complementary software testing
techniques.

The measured combined module coverage of 96%
exceeds the required coverage threshold of 85%.

All nine modelled concolic execution paths were
successfully explored and verified.

All 143 discovered tests passed successfully, achieving
a 100% test pass rate and 96% combined module coverage.

Final acceptance remains subject to independent peer
review and Percy Gee laboratory verification.