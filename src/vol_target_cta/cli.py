"""CLI entrypoint for Volatility-Targeted CTA Engine."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import generate_regime_returns, run_vol_target_cta_comparison
from .report import render_cta_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vol-target-cta", description="Volatility-Targeted CTA & Managed-Vol Engine.")
    parser.add_argument("--target-vol", type=float, default=0.12)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--report", type=str, default=None)
    args = parser.parse_args(argv)

    rets = generate_regime_returns(n_days=756, seed=args.seed)
    rep = run_vol_target_cta_comparison(rets, target_vol=args.target_vol)
    print(
        f"VolTarget CTA: BH_DD=-{rep.buy_and_hold.max_drawdown:.1%}, "
        f"VT_Long_DD=-{rep.vol_targeted_long.max_drawdown:.1%}, "
        f"CTA_Sharpe={rep.vol_targeted_cta.sharpe_ratio:.2f} (DD=-{rep.vol_targeted_cta.max_drawdown:.1%})"
    )
    if args.report:
        render_cta_report_html(rep, args.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
