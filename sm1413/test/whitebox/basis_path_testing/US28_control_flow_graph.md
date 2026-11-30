# US28 - Control Flow Graph Analysis

## Function Under Test

validate_financial_goal()

## Objective

To represent the control flow of the financial
goal validation function and verify its
cyclomatic complexity using nodes and edges.

## Control Flow Graph

```mermaid
flowchart TD
    N1([1. Start]) --> N2{2. Invalid target type?}

    N2 -- True --> N14[14. Raise ValueError]
    N2 -- False --> N3{3. Target not finite?}

    N3 -- True --> N14
    N3 -- False --> N4{4. Target non-positive?}

    N4 -- True --> N14
    N4 -- False --> N5{5. Invalid savings type?}

    N5 -- True --> N14
    N5 -- False --> N6{6. Savings not finite?}

    N6 -- True --> N14
    N6 -- False --> N7{7. Savings negative?}

    N7 -- True --> N14
    N7 -- False --> N8{8. Invalid duration type?}

    N8 -- True --> N14
    N8 -- False --> N9{9. Duration non-positive?}

    N9 -- True --> N14
    N9 -- False --> N10{10. Invalid priority?}

    N10 -- True --> N14
    N10 -- False --> N11{11. Duration <= 12?}

    N11 -- True --> N15[15. Short-term]
    N11 -- False --> N12{12. Duration <= 60?}

    N12 -- True --> N16[16. Medium-term]
    N12 -- False --> N17[17. Long-term]

    N15 --> N13{13. Goal achieved?}
    N16 --> N13
    N17 --> N13

    N13 -- True --> N18[18. Achieved]
    N13 -- False --> N19[19. In-progress]

    N18 --> N20[20. Return result]
    N19 --> N20

    N20 --> N21([21. Exit])
    N14 --> N21
```

## Graph Measurements

- Number of nodes (N): 21
- Number of edges (E): 32
- Connected components (P): 1
- Predicate nodes: 12

## Method 1: Edge and Node Calculation

V(G) = E - N + 2P

V(G) = 32 - 21 + 2(1)

V(G) = 13

## Method 2: Predicate Node Calculation

V(G) = Number of predicate nodes + 1

V(G) = 12 + 1

V(G) = 13

## Method 3: Automated Verification

Tool: Radon

Command:

python -m radon cc sm1413/financial_goals.py -s -a

Result: C (13)

## Comparison of Results

| Method | Complexity |
|---|---:|
| Edge and node calculation | 13 |
| Predicate node calculation | 13 |
| Radon automated analysis | 13 |

## Design Justification

Compound OR expressions are represented as
separate predicate nodes to reflect Python's
short-circuit evaluation.

Validation error paths converge at a common
abstract exception node. Individual error
messages remain distinguishable through tests.

## Limitations

The graph represents explicit application-level
control flow rather than every possible implicit
Python runtime exception.

Cyclomatic complexity does not measure
functional correctness or prove the absence
of software defects.

## Conclusion

All three calculation methods produce a
cyclomatic complexity of 13.

This establishes the structural foundation
for basis path testing.