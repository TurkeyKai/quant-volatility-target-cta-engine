"""Unit tests for Volatility-Targeted CTA Engine."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from vol_target_cta import (
    ewma_volatility,
    generate_regime_returns,
    render_cta_report_html,
    run_vol_target_cta_comparison,
)


class TestVolTargetCTA(unittest.TestCase):
    def test_vol_targeting_cuts_crisis_drawdown_versus_buy_and_hold(self) -> None:
        rets = generate_regime_returns(n_days=756, seed=42)
        rep = run_vol_target_cta_comparison(rets, target_vol=0.12)
        self.assertLess(rep.vol_targeted_long.max_drawdown, rep.buy_and_hold.max_drawdown)
        self.assertLess(rep.vol_targeted_long.annualized_vol, rep.buy_and_hold.annualized_vol)

    def test_cta_trend_achieves_higher_sharpe_during_crisis_regime(self) -> None:
        rets = generate_regime_returns(n_days=756, seed=42)
        rep = run_vol_target_cta_comparison(rets, target_vol=0.12)
        self.assertGreater(rep.vol_targeted_cta.sharpe_ratio, rep.buy_and_hold.sharpe_ratio)

    def test_ewma_volatility_reacts_to_volatility_shock(self) -> None:
        calm = [0.004 if i % 2 == 0 else -0.004 for i in range(60)]
        shock = [0.03 if i % 2 == 0 else -0.03 for i in range(40)]
        vols = ewma_volatility(calm + shock)
        self.assertGreater(vols[-1], vols[55] * 2.5)

    def test_ewma_vol_is_strictly_causal(self) -> None:
        r1 = [0.01] * 20 + [0.005] * 10
        r2 = [0.01] * 20 + [0.25] * 10
        v1 = ewma_volatility(r1)
        v2 = ewma_volatility(r2)
        # At index 20, shock in r2[20] has NOT yet been seen by vols[20]
        self.assertAlmostEqual(v1[20], v2[20], places=10)

    def test_leverage_respects_max_cap(self) -> None:
        rets = generate_regime_returns(n_days=400, seed=7)
        rep = run_vol_target_cta_comparison(rets, target_vol=0.12, max_leverage=1.25)
        self.assertLessEqual(rep.vol_targeted_long.avg_leverage, 1.25 + 1e-6)

    def test_invalid_lambda_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            ewma_volatility([0.01, -0.01], lam=1.2)

    def test_short_return_series_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            run_vol_target_cta_comparison([0.01] * 50)

    def test_warm_svg_report_renders(self) -> None:
        rep = run_vol_target_cta_comparison(generate_regime_returns(seed=42))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cta.html"
            html = render_cta_report_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)


if __name__ == "__main__":
    unittest.main()
