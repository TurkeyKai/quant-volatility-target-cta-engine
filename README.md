# Volatility-Targeted Time-Series Momentum (CTA) Engine

[![CI](https://github.com/TurkeyKai/quant-volatility-target-cta-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/quant-volatility-target-cta-engine/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Causal EWMA Volatility Scaling, 20/60d TSMOM & Crisis-Alpha Drawdown Engine (EN + 中文详解)**  
> Pure-Python CTA / Managed-Futures simulator comparing Unscaled Buy-and-Hold, **Volatility-Targeted Long** ($w_t = \min(L_{\max}, \sigma_{\text{target}} / \hat{\sigma}_{t-1})$), and **Vol-Targeted Multi-Horizon TSMOM Trend** across bull, crisis-drawdown, and recovery regimes with strictly causal execution and transaction costs.  
> 波动率目标管理与时间序列动量（CTA）回测引擎：零未来函数实现 RiskMetrics EWMA 波动率动态调仓与 20/60 日多周期趋势跟踪，直观验证 CTA 在危机高波动阶段的回撤控制与 Crisis Alpha 特性。

```bash
PYTHONPATH=src python3 -m vol_target_cta --target-vol 0.12 --report docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
