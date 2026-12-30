"""Volatility-Targeted Time-Series Momentum (CTA) & Managed-Vol Engine."""

from .engine import (
    StrategyMetrics,
    VolTargetReport,
    ewma_volatility,
    generate_regime_returns,
    run_vol_target_cta_comparison,
)
from .report import render_cta_report_html

__all__ = [
    "StrategyMetrics",
    "VolTargetReport",
    "ewma_volatility",
    "generate_regime_returns",
    "run_vol_target_cta_comparison",
    "render_cta_report_html",
]
