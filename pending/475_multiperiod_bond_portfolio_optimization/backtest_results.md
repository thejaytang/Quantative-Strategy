# backtest_results — 475_multiperiod_bond_portfolio_optimization

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C114；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/475_multiperiod_bond_portfolio_optimization && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 08:12:24 CET；耗时：11s；退出码：0
- 日志路径：/workspace/investment-system/strategies/475_multiperiod_bond_portfolio_optimization/logs/run_20261127_081224.log
- 日志 sha256：8d1f97b1e7087219ea8c83d97ae2f85929e07ea1f824a5a2ee59d8ff42d4b791
- 全样本 n_trades：13
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
PARAM_COMBOS_TRIED: 1
DATA_FETCHED_AT: 2026-11-27T07:09:03.804373+00:00
Source timestamps: Yahoo Finance 2026-11-27T07:09:03.804373+00:00, FRED 2026-11-27T07:11:11.077954+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return adjusted close
Benchmark: equal-weight buy-and-hold SHY, IEI, IEF. Excess Sharpe vs BIL.
IS strategy {"cagr": 0.03578983489399401, "ann_vol": 0.030278048091209347, "sharpe": 1.1765840753796655, "sharpe_excess": 0.9366826553245022, "max_drawdown": -0.039546100119171035, "total_return": 0.23437768582399943, "turnover": 9.0, "n_trades": 9}
IS benchmark {"cagr": 0.024297827977028952, "ann_vol": 0.030202593400592573, "sharpe": 0.8100042804148011, "sharpe_excess": 0.5695278706286959, "max_drawdown": -0.048859541409977836, "total_return": 0.15460488000026684, "turnover": 1.0, "n_trades": 3}
OOS strategy {"cagr": 0.01274127785562884, "ann_vol": 0.05165135765018223, "sharpe": 0.27092135753610835, "sharpe_excess": -0.25846887191908197, "max_drawdown": -0.08900228994784953, "total_return": 0.0900942900497732, "turnover": 4.0, "n_trades": 4}
OOS benchmark {"cagr": 0.008267859998643434, "ann_vol": 0.04506370865034343, "sharpe": 0.20522644754621924, "sharpe_excess": -0.40194733700860524, "max_drawdown": -0.14986783229144773, "total_return": 0.05770492693239837, "turnover": 0.0, "n_trades": 0}
FULL strategy {"cagr": 0.02345796723064164, "ann_vol": 0.042996369489064996, "sharpe": 0.5607848845512665, "sharpe_excess": 0.14358961678750892, "max_drawdown": -0.08900228994784798, "total_return": 0.3455880670815996, "turnover": 13.0, "n_trades": 13}
FULL benchmark {"cagr": 0.015734599701452856, "ann_vol": 0.03882409771787838, "sharpe": 0.4215349503576599, "sharpe_excess": -0.04047434514464659, "max_drawdown": -0.14986783229144884, "total_return": 0.22123127023646938, "turnover": 1.0, "n_trades": 3}
RESULTS_JSON: {"strategy": "475_multiperiod_bond_portfolio_optimization", "data_range": {"start": "2014-01-03", "end": "2026-10-30"}, "is": {"cagr": 0.03578983489399401, "ann_vol": 0.030278048091209347, "sharpe": 1.1765840753796655, "sharpe_excess": 0.9366826553245022, "max_drawdown": -0.039546100119171035, "total_return": 0.23437768582399943, "turnover": 9.0, "n_trades": 9}, "oos": {"cagr": 0.01274127785562884, "ann_vol": 0.05165135765018223, "sharpe": 0.27092135753610835, "sharpe_excess": -0.25846887191908197, "max_drawdown": -0.08900228994784953, "total_return": 0.0900942900497732, "turnover": 4.0, "n_trades": 4}, "full": {"cagr": 0.02345796723064164, "ann_vol": 0.042996369489064996, "sharpe": 0.5607848845512665, "sharpe_excess": 0.14358961678750892, "max_drawdown": -0.08900228994784798, "total_return": 0.3455880670815996, "turnover": 13.0, "n_trades": 13}, "benchmark": {"cagr": 0.015734599701452856, "ann_vol": 0.03882409771787838, "sharpe": 0.4215349503576599, "sharpe_excess": -0.04047434514464659, "max_drawdown": -0.14986783229144884, "total_return": 0.22123127023646938, "turnover": 1.0, "n_trades": 3}}
```
