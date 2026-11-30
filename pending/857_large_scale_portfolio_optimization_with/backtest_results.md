# backtest_results — 857_large_scale_portfolio_optimization_with

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C521；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/857_large_scale_portfolio_optimization_with && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:28:29 CET；耗时：23s；退出码：0
- 日志路径：/workspace/investment-system/strategies/857_large_scale_portfolio_optimization_with/logs/run_20261128_042829.log
- 日志 sha256：ef761a1d135234fff0a8154c7417b083e7fc89edbde8da89d597e3a5e836270d
- 全样本 n_trades：1963
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:24:42+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return Open and Close
ROBUSTNESS (IS only)
momentum_9_months: {"cagr": 0.1429145649897947, "ann_vol": 0.13553943881717742, "sharpe": 1.0536858686194503, "sharpe_excess": 1.0083857635300126, "max_drawdown": -0.16114908782419646, "total_return": 1.5446962173693901, "turnover": 3.3444845957339377, "n_trades": 1178}
momentum_9_months_execution: {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0, "min_cash_weight": 9.130465098880452e-13, "rebalance_count": 84}
momentum_15_months: {"cagr": 0.13062973752898333, "ann_vol": 0.13687889092731303, "sharpe": 0.9657175355824956, "sharpe_excess": 0.9211401395867431, "max_drawdown": -0.2022984913457515, "total_return": 1.3594981980797431, "turnover": 2.3575912147648324, "n_trades": 992}
momentum_15_months_execution: {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0, "min_cash_weight": 9.261312092225308e-13, "rebalance_count": 84}
turnover_limit_20pct: {"cagr": 0.12486206622038587, "ann_vol": 0.13549465036655597, "sharpe": 0.9364217045867951, "sharpe_excess": 0.8912209048231164, "max_drawdown": -0.16909844201819668, "total_return": 1.2766137224266432, "turnover": 2.3394920401745223, "n_trades": 1147}
turnover_limit_20pct_execution: {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0, "min_cash_weight": 9.247773725431307e-13, "rebalance_count": 84}
turnover_limit_40pct: {"cagr": 0.10873782861380166, "ann_vol": 0.13836000488182937, "sharpe": 0.8154806465187127, "sharpe_excess": 0.7712379186976988, "max_drawdown": -0.201027056269236, "total_return": 1.0580042749083134, "turnover": 3.2273480517651896, "n_trades": 978}
turnover_limit_40pct_execution: {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0, "min_cash_weight": 9.265250714933278e-13, "rebalance_count": 84}
double_friction: {"cagr": 0.11473426461261016, "ann_vol": 0.13717328111316804, "sharpe": 0.8606657716144811, "sharpe_excess": 0.816050283173403, "max_drawdown": -0.19187247008591002, "total_return": 1.1371011533790818, "turnover": 2.653436047065862, "n_trades": 1011}
double_friction_execution: {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0, "min_cash_weight": 9.252909572242686e-13, "rebalance_count": 84}
IS: {"cagr": 0.11260041696938483, "ann_vol": 0.13754475669757146, "sharpe": 0.8447885237811521, "sharpe_excess": 0.8002811546902971, "max_drawdown": -0.20332103921159328, "total_return": 1.1086609573426904, "turnover": 2.9244875405657322, "n_trades": 1029}
OOS: {"cagr": 0.1359846142608132, "ann_vol": 0.2007882594368919, "sharpe": 0.7356142894256762, "sharpe_excess": 0.6052264563701469, "max_drawdown": -0.28912340524338886, "total_return": 1.1446467479804583, "turnover": 2.7723479062743634, "n_trades": 934}
FULL: {"cagr": 0.12332390738373111, "ann_vol": 0.1696404384009103, "sharpe": 0.7706053309727956, "sharpe_excess": 0.6800199954190548, "max_drawdown": -0.2891234052433884, "total_return": 3.522332864758405, "turnover": 2.8543265104399262, "n_trades": 1963}
SPY: {"cagr": 0.14628659255314247, "ann_vol": 0.169230541690126, "sharpe": 0.8917962114488411, "sharpe_excess": 0.8010161893101332, "max_drawdown": -0.33717252250841034, "total_return": 4.88030730033246, "turnover": 0.07698723295045873, "n_trades": 1}
EXECUTION: {"strategy": {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0, "min_cash_weight": 8.80514897449894e-13, "rebalance_count": 156}, "SPY": {"unavailable_history": 0, "solver_failure": 0, "missing_open": 0, "min_cash_weight": 1.6795284046198075e-13, "rebalance_count": 1}}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "857_ large_scale_portfolio_optimization_with", "data_range": ["2013-01-02", "2025-12-31"], "is": {"cagr": 0.11260041696938483, "ann_vol": 0.13754475669757146, "sharpe": 0.8447885237811521, "sharpe_excess": 0.8002811546902971, "max_drawdown": -0.20332103921159328, "total_return": 1.1086609573426904, "turnover": 2.9244875405657322, "n_trades": 1029}, "oos": {"cagr": 0.1359846142608132, "ann_vol": 0.2007882594368919, "sharpe": 0.7356142894256762, "sharpe_excess": 0.6052264563701469, "max_drawdown": -0.28912340524338886, "total_return": 1.1446467479804583, "turnover": 2.7723479062743634, "n_trades": 934}, "full": {"cagr": 0.12332390738373111, "ann_vol": 0.1696404384009103, "sharpe": 0.7706053309727956, "sharpe_excess": 0.6800199954190548, "max_drawdown": -0.2891234052433884, "total_return": 3.522332864758405, "turnover": 2.8543265104399262, "n_trades": 1963}, "benchmark": {"cagr": 0.14628659255314247, "ann_vol": 0.169230541690126, "sharpe": 0.8917962114488411, "sharpe_excess": 0.8010161893101332, "max_drawdown": -0.33717252250841034, "total_return": 4.88030730033246, "turnover": 0.07698723295045873, "n_trades": 1}}
```
