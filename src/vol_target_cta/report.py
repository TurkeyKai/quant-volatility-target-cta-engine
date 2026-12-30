"""Warm editorial HTML + inline SVG report for Volatility-Targeted CTA Engine."""

from __future__ import annotations

from pathlib import Path

from .engine import VolTargetReport


def render_cta_report_html(report: VolTargetReport, output_path: str | Path | None = None) -> str:
    """Render standalone warm SVG equity-curve comparison dashboard."""
    strats = [report.buy_and_hold, report.vol_targeted_long, report.vol_targeted_cta]
    w, h, pad_l, pad_r, pad_t, pad_b = 760, 285, 64, 28, 24, 40
    all_v = [v for s in strats for v in s.equity_curve]
    lo, hi = min(all_v) * 0.95, max(all_v) * 1.05
    n = max(len(strats[0].equity_curve) - 1, 1)

    def poly(curve: list[float]) -> str:
        step = max(1, len(curve) // 160)
        pts = []
        for i in range(0, len(curve), step):
            x = pad_l + (i / n) * (w - pad_l - pad_r)
            y = h - pad_b - ((curve[i] - lo) / max(hi - lo, 1e-6)) * (h - pad_t - pad_b)
            pts.append(f"{x:.1f},{y:.1f}")
        return " ".join(pts)

    rows = "\n".join(
        f"<tr><td><strong>{s.name}</strong></td><td>{s.cagr:+.2%}</td><td>{s.annualized_vol:.2%}</td>"
        f"<td>{s.sharpe_ratio:.2f}</td><td>-{s.max_drawdown:.2%}</td><td>{s.calmar_ratio:.2f}</td><td>{s.avg_leverage:.2f}x</td></tr>"
        for s in strats
    )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Volatility-Targeted CTA Trend Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#2c1d13;margin:0;padding:32px}}
.wrap{{max-width:920px;margin:0 auto;background:#fffdf9;border:1px solid #efd8c2;border-radius:16px;padding:28px}}
h1{{margin:0 0 6px;color:#7c2d12}} .sub{{color:#6b4c3b;margin:0 0 20px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:18px}}
th,td{{padding:8px 10px;border-bottom:1px solid #f1dfce;text-align:right}} th:first-child,td:first-child{{text-align:left}}
th{{background:#fff4e6;color:#7c2d12}}
</style></head><body><div class="wrap">
<h1>Volatility-Targeted Time-Series Momentum (CTA) Comparison</h1>
<p class="sub">Target Annualized Volatility: {report.target_vol:.0%} · Max Leverage Cap: {report.max_leverage:.1f}x · Strictly Causal EWMA Vol &amp; 20/60d TSMOM</p>
<svg viewBox="0 0 {w} {h}" width="100%" style="background:#fffaf2;border:1px solid #f1dfce;border-radius:12px">
  <polyline fill="none" stroke="#9a3412" stroke-width="2" stroke-dasharray="5,4" points="{poly(report.buy_and_hold.equity_curve)}"/>
  <polyline fill="none" stroke="#d97706" stroke-width="2.5" points="{poly(report.vol_targeted_long.equity_curve)}"/>
  <polyline fill="none" stroke="#15803d" stroke-width="3" points="{poly(report.vol_targeted_cta.equity_curve)}"/>
  <text x="{pad_l+10}" y="{pad_t+14}" font-size="12" fill="#15803d">● Vol-Targeted CTA Trend</text>
  <text x="{pad_l+200}" y="{pad_t+14}" font-size="12" fill="#d97706">● Vol-Targeted Long</text>
  <text x="{pad_l+360}" y="{pad_t+14}" font-size="12" fill="#9a3412">-- Unscaled Buy &amp; Hold</text>
</svg>
<table><thead><tr><th>Strategy</th><th>CAGR</th><th>Ann. Vol</th><th>Sharpe</th><th>Max Drawdown</th><th>Calmar</th><th>Avg Leverage</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>
"""
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    return html
