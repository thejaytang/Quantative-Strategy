# backtest_results — 962_mean_variance_dynamic_portfolio_allocati

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C378；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/962_mean_variance_dynamic_portfolio_allocati && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 15:15:54 CET；耗时：14s；退出码：0
- 日志路径：/workspace/investment-system/strategies/962_mean_variance_dynamic_portfolio_allocati/logs/run_20261128_151554.log
- 日志 sha256：cc21b9716f2b7f218bae323122962d4f46767fc5eb1a0d9203595c764ef8f380
- 全样本 n_trades：646
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T12:48:49+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; ex-date cash distributions; auto_adjust=False
ROBUSTNESS (IS only)
  horizon_months=3 {"cagr": 0.04165921167798703, "ann_vol": 0.11047695173176662, "sharpe": 0.42477973017475656, "sharpe_excess": 0.4180182715307846, "max_drawdown": -0.1935582526766687, "total_return": 0.44317803191870486, "turnover": 7.329174160964306, "n_trades": 366}
  horizon_months=5 {"cagr": 0.041905059796157884, "ann_vol": 0.11062911826134383, "sharpe": 0.4264816866422423, "sharpe_excess": 0.41972909310601625, "max_drawdown": -0.19511350259242477, "total_return": 0.4462423809352307, "turnover": 7.245598352406706, "n_trades": 366}
  risk_aversion=4.0 {"cagr": 0.042522554810818125, "ann_vol": 0.11827735686733792, "sharpe": 0.4113293479633423, "sharpe_excess": 0.40502280230798965, "max_drawdown": -0.21361991332795494, "total_return": 0.45396460295095564, "turnover": 7.688597956810431, "n_trades": 344}
  risk_aversion=6.0 {"cagr": 0.04011402229722538, "ann_vol": 0.1039803914551658, "sharpe": 0.4303270870449636, "sharpe_excess": 0.42312738944112016, "max_drawdown": -0.17765831072656946, "total_return": 0.4240499324961189, "turnover": 6.946053452588165, "n_trades": 385}
  execution_cost_multiplier=2.0 {"cagr": 0.04603830963427802, "ann_vol": 0.10890173666117765, "sharpe": 0.4678570381641509, "sharpe_excess": 0.46093749550353835, "max_drawdown": -0.19711328857487465, "total_return": 0.49863407344428, "turnover": 6.093688062543939, "n_trades": 370}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.04197860604120174, "ann_vol": 0.11055294449662906, "sharpe": 0.42733777858478156, "sharpe_excess": 0.420580030225498, "max_drawdown": -0.19487311525655182, "total_return": 0.44716021368852577, "turnover": 7.261808208146877, "n_trades": 366}
BENCHMARK IS: {"cagr": 0.04099234668823426, "ann_vol": 0.11239360032852858, "sharpe": 0.4137345812739453, "sharpe_excess": 0.4071028867833198, "max_drawdown": -0.17283852787422105, "total_return": 0.43489499508297347, "turnover": 7.661350767295323, "n_trades": 352}
OOS: {"cagr": 0.08069841151778423, "ann_vol": 0.1235172559373212, "sharpe": 0.6902581916157006, "sharpe_excess": 0.49395224157671797, "max_drawdown": -0.15429284866109028, "total_return": 0.8576648540262277, "turnover": 7.626509007443464, "n_trades": 280}
BENCHMARK OOS: {"cagr": 0.07131127440677232, "ann_vol": 0.12554111420057573, "sharpe": 0.6116427758134798, "sharpe_excess": 0.41844754827846337, "max_drawdown": -0.15976409925088364, "total_return": 0.7327337650368544, "turnover": 8.088861852638969, "n_trades": 275}
FULL: {"cagr": 0.06001260490639804, "ann_vol": 0.11682165326254583, "sharpe": 0.5574483939364839, "sharpe_excess": 0.45646227178865684, "max_drawdown": -0.19487311525655182, "total_return": 1.6883386671142748, "turnover": 7.433326755243566, "n_trades": 646}
BENCHMARK FULL: {"cagr": 0.055142932049389026, "ann_vol": 0.11874805125992165, "sharpe": 0.5115387289329032, "sharpe_excess": 0.4121762095002231, "max_drawdown": -0.17283852787422105, "total_return": 1.486291007262674, "turnover": 7.862408950790662, "n_trades": 627}
已回测
RESULTS_JSON: {"strategy": "962_mean_variance_dynamic_portfolio_allocati", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.04197860604120174, "ann_vol": 0.11055294449662906, "sharpe": 0.42733777858478156, "sharpe_excess": 0.420580030225498, "max_drawdown": -0.19487311525655182, "total_return": 0.44716021368852577, "turnover": 7.261808208146877, "n_trades": 366}, "oos": {"cagr": 0.08069841151778423, "ann_vol": 0.1235172559373212, "sharpe": 0.6902581916157006, "sharpe_excess": 0.49395224157671797, "max_drawdown": -0.15429284866109028, "total_return": 0.8576648540262277, "turnover": 7.626509007443464, "n_trades": 280}, "full": {"cagr": 0.06001260490639804, "ann_vol": 0.11682165326254583, "sharpe": 0.5574483939364839, "sharpe_excess": 0.45646227178865684, "max_drawdown": -0.19487311525655182, "total_return": 1.6883386671142748, "turnover": 7.433326755243566, "n_trades": 646}, "benchmark": {"name": "sequential_single_period_mean_variance", "is": {"cagr": 0.04099234668823426, "ann_vol": 0.11239360032852858, "sharpe": 0.4137345812739453, "sharpe_excess": 0.4071028867833198, "max_drawdown": -0.17283852787422105, "total_return": 0.43489499508297347, "turnover": 7.661350767295323, "n_trades": 352}, "oos": {"cagr": 0.07131127440677232, "ann_vol": 0.12554111420057573, "sharpe": 0.6116427758134798, "sharpe_excess": 0.41844754827846337, "max_drawdown": -0.15976409925088364, "total_return": 0.7327337650368544, "turnover": 8.088861852638969, "n_trades": 275}, "full": {"cagr": 0.055142932049389026, "ann_vol": 0.11874805125992165, "sharpe": 0.5115387289329032, "sharpe_excess": 0.4121762095002231, "max_drawdown": -0.17283852787422105, "total_return": 1.486291007262674, "turnover": 7.862408950790662, "n_trades": 627}}}
```
