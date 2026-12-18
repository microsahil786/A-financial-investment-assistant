"""Member 3 Module: Risk Analytics, Performance Attribution, and Valuation.

Implements User Stories US-21 through US-30.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Sequence

from investment_assistant.models import SHOCK_SCENARIOS, ValidationError


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def _sample_std(values: Sequence[float]) -> float:
    if len(values) < 2:
        return 0.0
    avg = _mean(values)
    variance = sum((x - avg) ** 2 for x in values) / (len(values) - 1)
    return math.sqrt(variance)


def calculate_periodic_returns(
    prices: Sequence[float],
    use_log: bool = False,
) -> Dict[str, Any]:
    """US-21: Compute simple or log periodic returns and cumulative return."""
    if not isinstance(prices, (list, tuple)) or len(prices) < 2:
        raise ValidationError("prices must contain at least 2 price observations.")
    for price in prices:
        if price <= 0:
            raise ValidationError("All prices must be strictly positive.")

    periodic: List[float] = []
    for idx in range(1, len(prices)):
        prev_p = prices[idx - 1]
        curr_p = prices[idx]
        if use_log:
            periodic.append(round(math.log(curr_p / prev_p), 6))
        else:
            periodic.append(round((curr_p - prev_p) / prev_p, 6))

    cumulative_return = round((prices[-1] / prices[0]) - 1.0, 6)
    return {
        "return_type": "LOG" if use_log else "SIMPLE",
        "periodic_returns": periodic,
        "cumulative_return": cumulative_return,
        "periods": len(periodic),
    }


def calculate_cagr_and_twr(
    beginning_value: float,
    ending_value: float,
    years: float,
    subperiod_returns: Sequence[float] | None = None,
) -> Dict[str, Any]:
    """US-22: Compute Compound Annual Growth Rate (CAGR) and Time-Weighted Return (TWR)."""
    if beginning_value <= 0 or ending_value <= 0:
        raise ValidationError("beginning_value and ending_value must be strictly positive.")
    if years <= 0:
        raise ValidationError("years must be strictly positive.")

    cagr = (ending_value / beginning_value) ** (1.0 / years) - 1.0

    twr = None
    annualized_twr = None
    if subperiod_returns is not None:
        if len(subperiod_returns) == 0:
            raise ValidationError("subperiod_returns cannot be an empty sequence when provided.")
        compounded = 1.0
        for r in subperiod_returns:
            if r <= -1.0:
                raise ValidationError("Subperiod return cannot be <= -1.0 (-100%).")
            compounded *= 1.0 + r
        twr = compounded - 1.0
        annualized_twr = (1.0 + twr) ** (1.0 / years) - 1.0

    return {
        "cagr": round(cagr, 6),
        "twr": round(twr, 6) if twr is not None else None,
        "annualized_twr": round(annualized_twr, 6) if annualized_twr is not None else None,
    }


def calculate_volatility_and_var(
    returns: Sequence[float],
    confidence_level: float = 0.95,
    periods_per_year: int = 252,
    portfolio_value: float = 10000.0,
) -> Dict[str, Any]:
    """US-23: Compute annualized volatility and Historical/Parametric Value at Risk."""
    if not isinstance(returns, (list, tuple)) or len(returns) < 3:
        raise ValidationError("returns must contain at least 3 observations.")
    if confidence_level not in (0.90, 0.95, 0.99):
        raise ValidationError("confidence_level must be 0.90, 0.95, or 0.99.")
    if periods_per_year <= 0 or portfolio_value <= 0:
        raise ValidationError("periods_per_year and portfolio_value must be positive.")

    avg_ret = _mean(returns)
    period_std = _sample_std(returns)
    annualized_vol = period_std * math.sqrt(periods_per_year)

    z_scores = {0.90: 1.2816, 0.95: 1.6449, 0.99: 2.3263}
    z = z_scores[confidence_level]

    # Parametric VaR as positive loss percentage & currency loss
    parametric_var_pct = max(0.0, -(avg_ret - z * period_std))

    # Historical VaR from sorted empirical tail quantile
    sorted_rets = sorted(returns)
    tail_idx = max(0, int(math.floor((1.0 - confidence_level) * len(sorted_rets))))
    historical_var_pct = max(0.0, -sorted_rets[tail_idx])

    return {
        "annualized_volatility": round(annualized_vol, 6),
        "parametric_var_pct": round(parametric_var_pct, 6),
        "parametric_var_amount": round(parametric_var_pct * portfolio_value, 2),
        "historical_var_pct": round(historical_var_pct, 6),
        "historical_var_amount": round(historical_var_pct * portfolio_value, 2),
    }


def calculate_sharpe_and_sortino(
    returns: Sequence[float],
    risk_free_annual: float = 0.04,
    periods_per_year: int = 252,
) -> Dict[str, Any]:
    """US-24: Compute annualized Sharpe and Sortino risk-adjusted performance ratios."""
    if not isinstance(returns, (list, tuple)) or len(returns) < 2:
        raise ValidationError("returns must contain at least 2 observations.")
    if periods_per_year <= 0:
        raise ValidationError("periods_per_year must be positive.")
    if risk_free_annual < -0.05 or risk_free_annual > 0.25:
        raise ValidationError("risk_free_annual must be between -0.05 and 0.25.")

    period_rf = (1.0 + risk_free_annual) ** (1.0 / periods_per_year) - 1.0
    excess = [r - period_rf for r in returns]
    avg_excess = _mean(excess)

    total_std = _sample_std(returns)
    sharpe = (avg_excess / total_std) * math.sqrt(periods_per_year) if total_std > 1e-12 else 0.0

    downside_sq = [min(0.0, e) ** 2 for e in excess]
    downside_dev = math.sqrt(sum(downside_sq) / len(excess))
    if downside_dev > 1e-12:
        sortino = (avg_excess / downside_dev) * math.sqrt(periods_per_year)
    elif avg_excess > 0:
        sortino = 10.0  # Capped high score when no downside volatility exists
    else:
        sortino = 0.0

    if sharpe >= 1.5:
        rating = "EXCELLENT"
    elif sharpe >= 1.0:
        rating = "GOOD"
    elif sharpe >= 0.5:
        rating = "ACCEPTABLE"
    else:
        rating = "POOR"

    return {
        "sharpe_ratio": round(sharpe, 4),
        "sortino_ratio": round(sortino, 4),
        "risk_adjusted_rating": rating,
    }


def calculate_max_drawdown(equity_curve: Sequence[float]) -> Dict[str, Any]:
    """US-25: Compute maximum peak-to-trough drawdown, indices, and recovery flag."""
    if not isinstance(equity_curve, (list, tuple)) or len(equity_curve) < 2:
        raise ValidationError("equity_curve must contain at least 2 observations.")
    for val in equity_curve:
        if val <= 0:
            raise ValidationError("All equity_curve values must be strictly positive.")

    peak_val = equity_curve[0]
    peak_idx = 0
    max_dd = 0.0
    best_peak_idx = 0
    best_trough_idx = 0

    for idx, val in enumerate(equity_curve):
        if val > peak_val:
            peak_val = val
            peak_idx = idx
        dd = (peak_val - val) / peak_val
        if dd > max_dd:
            max_dd = dd
            best_peak_idx = peak_idx
            best_trough_idx = idx

    recovered = False
    if max_dd > 0:
        prior_peak = equity_curve[best_peak_idx]
        recovered = any(v >= prior_peak for v in equity_curve[best_trough_idx + 1 :])
    else:
        recovered = True

    return {
        "max_drawdown_pct": round(max_dd, 6),
        "peak_index": best_peak_idx,
        "trough_index": best_trough_idx,
        "recovered": recovered,
    }


def compute_beta_and_alpha(
    portfolio_returns: Sequence[float],
    benchmark_returns: Sequence[float],
    risk_free_annual: float = 0.04,
    periods_per_year: int = 12,
) -> Dict[str, Any]:
    """US-26: Compute portfolio Beta and annualized Jensen's Alpha vs benchmark."""
    if len(portfolio_returns) < 3 or len(portfolio_returns) != len(benchmark_returns):
        raise ValidationError("Return series must have identical length >= 3.")
    if periods_per_year <= 0:
        raise ValidationError("periods_per_year must be positive.")

    mean_p = _mean(portfolio_returns)
    mean_b = _mean(benchmark_returns)
    cov = sum(
        (p - mean_p) * (b - mean_b) for p, b in zip(portfolio_returns, benchmark_returns)
    ) / (len(portfolio_returns) - 1)
    var_b = sum((b - mean_b) ** 2 for b in benchmark_returns) / (len(benchmark_returns) - 1)

    if var_b <= 1e-12:
        raise ValidationError("Benchmark variance is zero; beta is undefined.")

    beta = cov / var_b
    period_rf = (1.0 + risk_free_annual) ** (1.0 / periods_per_year) - 1.0
    period_alpha = (mean_p - period_rf) - beta * (mean_b - period_rf)
    annual_alpha = period_alpha * periods_per_year

    if beta > 1.15:
        sensitivity = "AGGRESSIVE"
    elif beta < 0.85:
        sensitivity = "DEFENSIVE"
    else:
        sensitivity = "MARKET_NEUTRAL"

    return {
        "beta": round(beta, 4),
        "annualized_alpha": round(annual_alpha, 6),
        "market_sensitivity": sensitivity,
    }


def score_asset_fundamentals(
    pe_ratio: float,
    pb_ratio: float,
    roe: float,
    debt_to_equity: float,
    dividend_yield: float,
) -> Dict[str, Any]:
    """US-27: Score an asset's fundamental attractiveness (0-100) and valuation label."""
    if pe_ratio < 0 or pb_ratio < 0 or debt_to_equity < 0 or dividend_yield < 0:
        raise ValidationError("Valuation ratios and dividend_yield cannot be negative.")
    if roe < -1.0 or roe > 2.0:
        raise ValidationError("roe must be between -1.0 and 2.0.")

    score = 0
    if 0 < pe_ratio <= 15:
        score += 25
    elif 0 < pe_ratio <= 25:
        score += 15
    elif pe_ratio > 0:
        score += 5

    if 0 < pb_ratio <= 1.5:
        score += 20
    elif 0 < pb_ratio <= 3.0:
        score += 12
    elif pb_ratio > 0:
        score += 4

    if roe >= 0.18:
        score += 25
    elif roe >= 0.10:
        score += 15
    elif roe > 0:
        score += 5

    if debt_to_equity <= 0.5:
        score += 15
    elif debt_to_equity <= 1.2:
        score += 8

    if dividend_yield >= 0.03:
        score += 15
    elif dividend_yield >= 0.01:
        score += 8

    if score >= 70:
        label = "UNDERVALUED"
    elif score >= 45:
        label = "FAIR"
    else:
        label = "OVERVALUED"

    return {"fundamental_score": score, "valuation_label": label}


def run_stress_test_scenario(
    class_values: Dict[str, float],
    scenario: str,
) -> Dict[str, Any]:
    """US-28: Simulate macroeconomic stress test shock across asset classes."""
    if not isinstance(class_values, dict) or not class_values:
        raise ValidationError("class_values must be a non-empty dictionary.")
    scenario_key = scenario.strip().upper() if isinstance(scenario, str) else ""
    if scenario_key not in SHOCK_SCENARIOS:
        raise ValidationError(f"scenario must be one of {SHOCK_SCENARIOS}.")

    shocks = {
        "MARKET_CRASH": {"equities": -0.35, "bonds": 0.04, "cash": 0.0, "real_estate": -0.20, "commodities": -0.10},
        "RATE_HIKE": {"equities": -0.12, "bonds": -0.14, "cash": 0.02, "real_estate": -0.15, "commodities": -0.04},
        "INFLATION_SURGE": {"equities": -0.10, "bonds": -0.12, "cash": -0.05, "real_estate": 0.06, "commodities": 0.22},
        "STAGFLATION": {"equities": -0.22, "bonds": -0.10, "cash": -0.04, "real_estate": -0.08, "commodities": 0.15},
    }
    scenario_shocks = shocks[scenario_key]

    pre_total = 0.0
    post_total = 0.0
    impacts: Dict[str, float] = {}

    for cls, val in class_values.items():
        if val < 0:
            raise ValidationError(f"Asset class value for {cls} cannot be negative.")
        shock = scenario_shocks.get(cls, -0.10)
        delta = val * shock
        pre_total += val
        post_total += val + delta
        impacts[cls] = round(delta, 2)

    if pre_total <= 0:
        raise ValidationError("Total portfolio value for stress test must be positive.")

    total_impact = post_total - pre_total
    impact_pct = total_impact / pre_total

    if impact_pct <= -0.20:
        severity = "SEVERE"
    elif impact_pct <= -0.10:
        severity = "MODERATE"
    else:
        severity = "MILD"

    return {
        "scenario": scenario_key,
        "pre_shock_value": round(pre_total, 2),
        "post_shock_value": round(post_total, 2),
        "total_impact": round(total_impact, 2),
        "impact_pct": round(impact_pct, 4),
        "severity": severity,
        "class_impacts": impacts,
    }


def calculate_correlation_diversification(
    asset_returns: Dict[str, Sequence[float]],
) -> Dict[str, Any]:
    """US-29: Compute pairwise Pearson correlations and diversification benefit score."""
    if not isinstance(asset_returns, dict) or len(asset_returns) < 2:
        raise ValidationError("asset_returns must contain at least 2 assets.")

    tickers = sorted(asset_returns.keys())
    expected_len = len(asset_returns[tickers[0]])
    if expected_len < 3:
        raise ValidationError("Each asset return series must have at least 3 observations.")
    for t in tickers:
        if len(asset_returns[t]) != expected_len:
            raise ValidationError("All asset return series must have equal length.")

    matrix: Dict[str, Dict[str, float]] = {t: {} for t in tickers}
    pair_corrs: List[float] = []

    for i, t1 in enumerate(tickers):
        for j, t2 in enumerate(tickers):
            if i == j:
                matrix[t1][t2] = 1.0
                continue
            if j < i:
                matrix[t1][t2] = matrix[t2][t1]
                continue
            r1 = asset_returns[t1]
            r2 = asset_returns[t2]
            m1, m2 = _mean(r1), _mean(r2)
            s1, s2 = _sample_std(r1), _sample_std(r2)
            if s1 <= 1e-12 or s2 <= 1e-12:
                corr = 0.0
            else:
                cov = sum((a - m1) * (b - m2) for a, b in zip(r1, r2)) / (expected_len - 1)
                corr = max(-1.0, min(1.0, cov / (s1 * s2)))
            corr_rounded = round(corr, 4)
            matrix[t1][t2] = corr_rounded
            pair_corrs.append(corr_rounded)

    avg_corr = sum(pair_corrs) / len(pair_corrs)
    if avg_corr <= 0.30:
        quality = "HIGH_DIVERSIFICATION"
    elif avg_corr <= 0.65:
        quality = "MODERATE_DIVERSIFICATION"
    else:
        quality = "LOW_DIVERSIFICATION"

    return {
        "average_pairwise_correlation": round(avg_corr, 4),
        "diversification_quality": quality,
        "correlation_matrix": matrix,
    }


def rank_investment_opportunities(
    candidates: List[Dict[str, Any]],
    investor_risk_category: str,
) -> List[Dict[str, Any]]:
    """US-30: Filter and rank investment candidates by composite risk-return-value score."""
    risk_tier_caps = {
        "CONSERVATIVE": 2,
        "MODERATE": 3,
        "BALANCED": 3,
        "GROWTH": 4,
        "AGGRESSIVE": 5,
    }
    cat_key = investor_risk_category.strip().upper() if isinstance(investor_risk_category, str) else ""
    if cat_key not in risk_tier_caps:
        raise ValidationError(f"Unsupported investor_risk_category '{investor_risk_category}'.")
    if not isinstance(candidates, list):
        raise ValidationError("candidates must be a list of dictionaries.")

    max_risk = risk_tier_caps[cat_key]
    ranked: List[Dict[str, Any]] = []

    for item in candidates:
        ticker = str(item.get("ticker", "")).strip().upper()
        risk_tier = int(item.get("risk_tier", 3))
        expected_return = float(item.get("expected_return", 0.0))
        volatility = float(item.get("volatility", 0.15))
        fundamental_score = float(item.get("fundamental_score", 50.0))

        if not ticker or volatility <= 0 or risk_tier < 1 or risk_tier > 5:
            raise ValidationError("Invalid candidate attributes: ticker, volatility>0, risk_tier 1..5 required.")

        if risk_tier > max_risk:
            continue

        sharpe_proxy = (expected_return - 0.03) / volatility
        composite = round(0.45 * fundamental_score + 35.0 * sharpe_proxy + 100.0 * expected_return, 2)
        ranked.append(
            {
                "ticker": ticker,
                "risk_tier": risk_tier,
                "composite_score": composite,
                "expected_return": expected_return,
                "volatility": volatility,
            }
        )

    ranked.sort(key=lambda x: (-x["composite_score"], x["volatility"], x["ticker"]))
    return ranked
