# US28 – Requirements Traceability Matrix
## 1. User Story

As an investor, I want to validate and classify my
financial goals so that I can create a realistic
financial plan.

## 2. Objective

The Requirements Traceability Matrix establishes
traceability between acceptance criteria, implementation
logic, testing techniques and expected outcomes.

## 3. Requirements Traceability Matrix

| ID | Acceptance Criterion | Testing Technique | Expected Result |
|----|----------------------|-------------------|-----------------|
| AC01 | Target amount must be greater than zero | Boundary Value Analysis, Equivalence Partitioning, Condition Testing | Positive amounts accepted; zero and negative amounts rejected |
| AC02 | Current savings must be non-negative | Boundary Value Analysis, Equivalence Partitioning | Zero and positive savings accepted; negative savings rejected |
| AC03 | Duration must be a positive whole number | Boundary Value Analysis, Condition Testing | Positive integers accepted; invalid durations rejected |
| AC04 | Priority must be low, medium or high | Equivalence Partitioning, Category Partition | Valid priorities accepted; invalid priorities rejected |
| AC05 | Invalid inputs must produce meaningful errors | Specification-based Testing, Branch Testing | Appropriate ValueError messages returned |
| AC06 | Goals must be classified by duration | Boundary Value Analysis, Branch Testing, Symbolic Testing | Correct short-term, medium-term or long-term classification |
| AC07 | Already achieved goals must be identified | Specification-based Testing, Branch Testing, Concolic Testing | Correct goal status and remaining amount |

## 4. Implementation Traceability

| Requirement | Implementation Location |
|-------------|-------------------------|
| AC01 | financial_goals.py, lines 9–14 |
| AC02 | financial_goals.py, lines 16–23 |
| AC03 | financial_goals.py, lines 25–30 |
| AC04 | financial_goals.py, lines 32–34 |
| AC05 | financial_goals.py, validation error branches |
| AC06 | financial_goals.py, lines 36–42 |
| AC07 | financial_goals.py, lines 44–50 |

## 5. Test Evidence Summary

| Metric | Result |
|--------|--------|
| Acceptance criteria mapped | 7 |
| Total discovered tests | 143 |
| Passed tests | 143 |
| Failed tests | 0 |
| Test pass rate | 100% |
| Module statement coverage | 94% |
| Module branch coverage | 100% |
| Combined module coverage | 96% |
| Cyclomatic complexity of US28 | 13 |
| Concolic paths explored | 9 |

## 6. Verification Status

- Automated test suite: PASS
- Coverage threshold: ACHIEVED
- Concolic model exploration: PASS
- Individual requirement-to-test mapping: To be verified
- Independent peer review: PENDING
- Percy Gee laboratory verification: PENDING

## 7. Conclusion

All seven acceptance criteria have been mapped to
implementation logic and relevant testing techniques.

The automated test suite achieved a 100% pass rate,
while combined module coverage reached 96%.

The matrix supports systematic verification and
provides traceability between requirements,
implementation and testing activities.
# Python generated files
__pycache__/
*.pyc

# Coverage generated files
.coverage
.coverage.*
htmlcov/
htmlcov_*/

# IDE configuration
.idea/

# Virtual environments
.venv/
venv/

# Environment variables
.env