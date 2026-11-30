# US28 – Symbolic Execution Tree

## 1. Objective

The objective of symbolic execution is to analyse the execution paths of the `validate_financial_goal()` function using symbolic input variables and logical constraints.

This technique identifies feasible execution paths, validation failures and successful financial goal outcomes.

## 2. Symbolic Input Variables

| Symbol | Parameter | Description |
|---|---|---|
| T | target_amount | Financial target |
| S | current_savings | Existing savings |
| D | duration_months | Investment duration |
| P | priority | Financial goal priority |

The initial symbolic path condition is True, meaning no constraints have been imposed on the inputs.

## 3. Decision Conditions

| Node | Symbolic condition |
|---|---|
| D1 | type(T) not in (int, float) |
| D2 | not isfinite(T) |
| D3 | T ≤ 0 |
| D4 | type(S) not in (int, float) |
| D5 | not isfinite(S) |
| D6 | S < 0 |
| D7 | type(D) is not int |
| D8 | D ≤ 0 |
| D9 | P not in {low, medium, high} |
| D10 | D ≤ 12 |
| D11 | D ≤ 60 |
| D12 | S ≥ T |

Each decision produces true and false outcomes. Path conditions accumulate as symbolic execution progresses through the function.

## 4. Symbolic Execution Tree

```mermaid
flowchart TD
    A([Start]) --> D1{Invalid target type?}
    D1 -->|True| E1[Target type error]
    D1 -->|False| D2{Non-finite target?}
    D2 -->|True| E2[Target value error]
    D2 -->|False| D3{T <= 0?}
    D3 -->|True| E3[Target value error]
    D3 -->|False| D4{Invalid savings type?}
    D4 -->|True| E4[Savings type error]
    D4 -->|False| D5{Non-finite savings?}
    D5 -->|True| E5[Savings value error]
    D5 -->|False| D6{S < 0?}
    D6 -->|True| E6[Savings value error]
    D6 -->|False| D7{Invalid duration type?}
    D7 -->|True| E7[Duration type error]
    D7 -->|False| D8{D <= 0?}
    D8 -->|True| E8[Duration value error]
    D8 -->|False| D9{Invalid priority?}
    D9 -->|True| E9[Priority error]
    D9 -->|False| D10{D <= 12?}
    D10 -->|True| ST[Short-term]
    D10 -->|False| D11{D <= 60?}
    D11 -->|True| MT[Medium-term]
    D11 -->|False| LT[Long-term]
    ST --> C1{S >= T?}
    MT --> C2{S >= T?}
    LT --> C3{S >= T?}
    C1 -->|True| R1[Short-term achieved]
    C1 -->|False| R2[Short-term in-progress]
    C2 -->|True| R3[Medium-term achieved]
    C2 -->|False| R4[Medium-term in-progress]
    C3 -->|True| R5[Long-term achieved]
    C3 -->|False| R6[Long-term in-progress]
```

## 5. Symbolic Output Expressions

For an achieved financial goal:

- Status = achieved
- Remaining amount = 0
- Constraint: S ≥ T

For an incomplete financial goal:

- Status = in-progress
- Remaining amount = T − S
- Constraint: S < T

## 6. Successful Execution Paths

Let V represent the conjunction of all valid input constraints:

- T is numeric, finite and positive.
- S is numeric, finite and non-negative.
- D is a positive integer.
- P belongs to {low, medium, high}.

| Path | Path condition | Expected classification | Expected status |
|---|---|---|---|
| SE10 | V AND D ≤ 12 AND S < T | Short-term | In-progress |
| SE11 | V AND D ≤ 12 AND S ≥ T | Short-term | Achieved |
| SE12 | V AND 12 < D ≤ 60 AND S < T | Medium-term | In-progress |
| SE13 | V AND 12 < D ≤ 60 AND S ≥ T | Medium-term | Achieved |
| SE14 | V AND D > 60 AND S < T | Long-term | In-progress |
| SE15 | V AND D > 60 AND S ≥ T | Long-term | Achieved |

## 7. Concrete Input Examples

| Path | T | S | D | P | Expected outcome |
|---|---|---|---|---|---|
| SE10 | 10000 | 2000 | 12 | high | Short-term, in-progress |
| SE11 | 10000 | 10000 | 12 | high | Short-term, achieved |
| SE12 | 10000 | 2000 | 24 | medium | Medium-term, in-progress |
| SE13 | 10000 | 10000 | 24 | medium | Medium-term, achieved |
| SE14 | 10000 | 2000 | 61 | low | Long-term, in-progress |
| SE15 | 10000 | 10000 | 61 | low | Long-term, achieved |

## 8. Path Analysis

- Validation failure paths: 9
- Successful execution paths: 6
- Total identified symbolic paths: 15
- Cyclomatic complexity: 13

The total number of feasible paths is greater than the cyclomatic complexity because cyclomatic complexity measures the size of an independent basis path set rather than the total number of possible execution paths.

## 9. Limitations

This analysis uses manual symbolic execution rather than an automated symbolic execution engine.

The analysis models the explicit validation decisions and assumes ordinary supported input values. Unexpected runtime exceptions and unusual Python object behaviours are outside the current model.

The function contains no explicit loops, which limits path explosion.

## 10. Conclusion

The symbolic execution tree identifies nine validation failure paths and six successful classification and completion paths. These paths provide a foundation for deriving path constraints, generating concrete test inputs and performing subsequent concolic testing.