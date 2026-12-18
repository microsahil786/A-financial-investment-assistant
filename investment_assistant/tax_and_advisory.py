"""Member 4 Module (Part 1): Tax Optimization, Fee Analysis, Alerts, and Drawdown.

Implements User Stories US-31 through US-36.
"""

from __future__ import annotations

from typing import Any, Dict, List

from investment_assistant.models import MarketAlert, Portfolio, ValidationError


def calculate_capital_gains_tax(
    realized_gains: float,
    realized_losses: float,
    carryforward_losses: float,
    tax_band: str,
    annual_allowance: float = 3000.0,
    is_tax_free_wrapper: bool = False,
) -> Dict[str, Any]:
    """US-31: Compute capital gains tax after loss offsets and annual exemption."""
    if realized_gains < 0 or realized_losses < 0 or carryforward_losses < 0 or annual_allowance < 0:
        raise ValidationError("Gains, losses, and allowance cannot be negative.")
    band_upper = tax_band.strip().upper() if isinstance(tax_band, str) else ""
    if band_upper not in ("BASIC", "HIGHER", "ADDITIONAL"):
        raise ValidationError("tax_band must be BASIC, HIGHER, or ADDITIONAL.")

    if is_tax_free_wrapper:
        return {
            "net_gain_before_allowance": 0.0,
            "taxable_gain": 0.0,
            "tax_rate": 0.0,
            "tax_due": 0.0,
            "remaining_carryforward_loss": round(realized_losses + carryforward_losses, 2),
        }

    total_losses = realized_losses + carryforward_losses
    net_gain = realized_gains - total_losses

    if net_gain <= 0:
        return {
            "net_gain_before_allowance": round(net_gain, 2),
            "taxable_gain": 0.0,
            "tax_rate": 0.0,
            "tax_due": 0.0,
            "remaining_carryforward_loss": round(abs(net_gain), 2),
        }

    taxable_gain = max(0.0, net_gain - annual_allowance)
    rate_map = {"BASIC": 0.18, "HIGHER": 0.24, "ADDITIONAL": 0.24}
    tax_rate = rate_map[band_upper]
    tax_due = round(taxable_gain * tax_rate, 2)

    return {
        "net_gain_before_allowance": round(net_gain, 2),
        "taxable_gain": round(taxable_gain, 2),
        "tax_rate": tax_rate,
        "tax_due": tax_due,
        "remaining_carryforward_loss": 0.0,
    }

