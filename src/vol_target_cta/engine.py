"""Pure-Python EWMA Volatility Targeting & Multi-Horizon Time-Series Momentum (CTA) Engine."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class StrategyMetrics:
    """Risk-adjusted performance metrics for one strategy."""

    name: str
    cagr: float
    annualized_vol: float
    sharpe_ratio: float
    max_drawdown: float
    calmar_ratio: float
    avg_leverage: float
    equity_curve: list[float]


@dataclass(frozen=True)
class VolTargetReport:
    """Head-to-head comparison of Buy-and-Hold vs. Vol-Targeted Equity vs. Vol-Targeted CTA Trend."""

    target_vol: float
    max_leverage: float
    buy_and_hold: StrategyMetrics
    vol_targeted_long: StrategyMetrics
    vol_targeted_cta: StrategyMetrics


def generate_regime_returns(n_days: int = 756, seed: int = 42) -> list[float]:
    """Generate 3-year daily returns featuring Calm Bull -> High-Vol Crisis Drawdown -> Recovery Trend."""
    if n_days < 150:
        raise ValueError("Need at least 150 trading days.")
    rng = random.Random(seed)
    rets: list[float] = []
    for t in range(n_days):
        if t < int(n_days * 0.42):
            rets.append(rng.gauss(0.00055, 0.0085))
        elif t < int(n_days * 0.62):
            rets.append(rng.gauss(-0.0022, 0.0260))
        else:
            rets.append(rng.gauss(0.00065, 0.0110))
    return rets


def ewma_volatility(returns: list[float], lam: float = 0.94) -> list[float]:
    """Causal RiskMetrics EWMA annualized volatility series (strictly t-1 info for day t)."""
    if not (0.5 < lam < 1.0):
        raise ValueError("EWMA decay lambda must be in (0.5, 1.0).")
    vols: list[float] = []
    var = (0.15 ** 2) / 252.0
    for r in returns:
        vols.append(math.sqrt(max(var, 1e-10) * 252.0))
        var = lam * var + (1.0 - lam) * (r * r)
    return vols


def _summarize(name: str, daily_rets: list[float], leverages: list[float]) -> StrategyMetrics:
    eq = [1.0]
    peak = 1.0
    max_dd = 0.0
    for r in daily_rets:
        v = max(1e-6, eq[-1] * (1.0 + r))
        eq.append(v)
        if v > peak:
            peak = v
        dd = (peak - v) / peak
        if dd > max_dd:
            max_dd = dd
    n = len(daily_rets)
    cagr = (eq[-1] ** (252.0 / n)) - 1.0
    mean_r = sum(daily_rets) / n
    vol = math.sqrt(sum((r - mean_r) ** 2 for r in daily_rets) / max(n - 1, 1) * 252.0)
    sharpe = (mean_r * 252.0) / max(vol, 1e-9)
    calmar = cagr / max(max_dd, 1e-6)
    avg_lev = sum(abs(x) for x in leverages) / max(len(leverages), 1)
    return StrategyMetrics(
        name=name,
        cagr=round(cagr, 4),
        annualized_vol=round(vol, 4),
        sharpe_ratio=round(sharpe, 3),
        max_drawdown=round(max_dd, 4),
        calmar_ratio=round(calmar, 3),
        avg_leverage=round(avg_lev, 3),
        equity_curve=[round(v, 5) for v in eq],
    )


def run_vol_target_cta_comparison(
    returns: list[float],
    target_vol: float = 0.12,
    max_leverage: float = 1.5,
    cost_bps: float = 2.0,
) -> VolTargetReport:
    """Backtest Buy-and-Hold vs. Vol-Targeted Long vs. Multi-Horizon CTA TSMOM (zero look-ahead)."""
    if len(returns) < 130 or target_vol <= 0 or max_leverage <= 0:
        raise ValueError("Require >= 130 returns and positive target_vol / max_leverage.")
    vols = ewma_volatility(returns)

    # Build cumulative price proxy strictly up to t-1 for TSMOM signals
    px = [1.0]
    for r in returns:
        px.append(px[-1] * (1.0 + r))

    bh_rets: list[float] = []
    vt_rets: list[float] = []
    cta_rets: list[float] = []
    bh_lev: list[float] = []
    vt_lev: list[float] = []
    cta_lev: list[float] = []

    prev_vt_w = 0.0
    prev_cta_w = 0.0
    for t in range(60, len(returns)):
        vol_t = max(vols[t], 0.04)  # Strictly causal t-1 EWMA vol
        base_scale = min(max_leverage, target_vol / vol_t)

        # Multi-horizon causal TSMOM signal using prices up to t (before return[t] realizes)
        m20 = 1.0 if px[t] >= px[t - 20] else -1.0
        m60 = 1.0 if px[t] >= px[t - 60] else -1.0
        trend_sig = 0.5 * (m20 + m60)

        w_vt = base_scale
        w_cta = base_scale * trend_sig

        c_vt = abs(w_vt - prev_vt_w) * (cost_bps / 10_000.0)
        c_cta = abs(w_cta - prev_cta_w) * (cost_bps / 10_000.0)
        prev_vt_w, prev_cta_w = w_vt, w_cta

        r_t = returns[t]
        bh_rets.append(r_t)
        vt_rets.append(w_vt * r_t - c_vt)
        cta_rets.append(w_cta * r_t - c_cta)
        bh_lev.append(1.0)
        vt_lev.append(w_vt)
        cta_lev.append(w_cta)

    return VolTargetReport(
        target_vol=target_vol,
        max_leverage=max_leverage,
        buy_and_hold=_summarize("Buy & Hold", bh_rets, bh_lev),
        vol_targeted_long=_summarize("Vol-Targeted Long", vt_rets, vt_lev),
        vol_targeted_cta=_summarize("Vol-Targeted CTA Trend", cta_rets, cta_lev),
    )
