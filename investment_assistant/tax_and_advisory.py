"""Member 4 Module (Part 1): Tax Optimization, Fee Analysis, Alerts, and Drawdown.

Implements User Stories US-31 through US-36.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import MarketAlert, Portfolio, ValidationError


def optimize_account_wrapper_allocation(
    assets: List[Dict[str, Any]],
    isa_remaining_allowance: float,
    pension_remaining_allowance: float,
) -> Dict[str, Any]:
    """US-33: Place tax-inefficient high-yield/high-growth assets into ISA/Pension first."""
    if isa_remaining_allowance < 0 or pension_remaining_allowance < 0:
        raise ValidationError("Remaining wrapper allowances cannot be negative.")
    if not isinstance(assets, list) or not assets:
        raise ValidationError("assets must be a non-empty list.")

    scored_assets: List[Dict[str, Any]] = []
    for item in assets:
        ticker = str(item.get("ticker", "")).strip().upper()
        amount = float(item.get("amount", 0.0))
        expected_yield = float(item.get("expected_yield", 0.0))
        expected_growth = float(item.get("expected_growth", 0.0))
        if not ticker or amount <= 0 or expected_yield < 0 or expected_growth < 0:
            raise ValidationError("Each asset requires valid ticker, amount>0, and non-negative yield/growth.")
        tax_drag_score = expected_yield * 0.3375 + expected_growth * 0.24
        scored_assets.append(
            {
                "ticker": ticker,
                "amount": amount,
                "tax_drag_score": round(tax_drag_score, 6),
            }
        )

    scored_assets.sort(key=lambda a: (-a["tax_drag_score"], -a["amount"], a["ticker"]))
    isa_left = float(isa_remaining_allowance)
    pension_left = float(pension_remaining_allowance)
    allocations: List[Dict[str, Any]] = []

    for asset in scored_assets:
        remaining = asset["amount"]
        if pension_left > 0:
            put_pension = min(remaining, pension_left)
            pension_left -= put_pension
            remaining -= put_pension
            allocations.append({"ticker": asset["ticker"], "wrapper": "PENSION", "amount": round(put_pension, 2)})
        if remaining > 0 and isa_left > 0:
            put_isa = min(remaining, isa_left)
            isa_left -= put_isa
            remaining -= put_isa
            allocations.append({"ticker": asset["ticker"], "wrapper": "ISA", "amount": round(put_isa, 2)})
        if remaining > 0:
            allocations.append({"ticker": asset["ticker"], "wrapper": "TAXABLE", "amount": round(remaining, 2)})

    return {
        "allocations": allocations,
        "unused_isa_allowance": round(isa_left, 2),
        "unused_pension_allowance": round(pension_left, 2),
    }

