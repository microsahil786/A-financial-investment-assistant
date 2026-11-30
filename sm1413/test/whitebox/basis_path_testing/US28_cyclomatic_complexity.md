# US28 - Cyclomatic Complexity Analysis

## Function Under Test

validate_financial_goal()

## Objective

To determine the structural complexity of the
financial goal validation function and establish
a basis for independent path testing.

## Manual Calculation

| Decision | Description | Contribution |
|---|---|---:|
| D1 | Target amount type validation | 1 |
| D2 | Target amount finite and positive | 2 |
| D3 | Current savings type validation | 1 |
| D4 | Savings finite and non-negative | 2 |
| D5 | Duration type validation | 1 |
| D6 | Positive duration validation | 1 |
| D7 | Priority validation | 1 |
| D8 | Short-term classification | 1 |
| D9 | Medium-term classification | 1 |
| D10 | Goal completion status | 1 |
| Total | | 12 |

The compound OR expressions contribute two
decision points each because Python uses
short-circuit evaluation.

V(G) = P + 1

V(G) = 12 + 1

V(G) = 13

## Automated Verification

Tool: Radon

Command:

python -m radon cc sm1413/financial_goals.py -s -a

## Results

| Measurement | Result |
|---|---|
| Manual complexity | 13 |
| Automated complexity | 13 |
| Radon grade | C |
| Verification | Matched |

## Interpretation

The function has a cyclomatic complexity of 13.
The complexity primarily arises from input
validation, duration classification and goal
completion decisions.

A basis path testing strategy should therefore
consider 13 linearly independent paths using
the short-circuit control flow model.

## Limitations

Cyclomatic complexity measures structural
complexity but does not establish functional
correctness or guarantee defect-free software.

The module average complexity of 5.0 includes
two unimplemented functions and should not be
treated as the final module quality measurement.

## Conclusion
The manual calculation agrees with the automated
Radon measurement.