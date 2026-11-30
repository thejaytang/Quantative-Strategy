# backtest_results — 635_ex_ante_and_scenario_conditional_value_o

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C220；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/635_ex_ante_and_scenario_conditional_value_o && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:56:36 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/635_ex_ante_and_scenario_conditional_value_o/logs/run_20261127_185636.log
- 日志 sha256：970cecbab9457335cf6ff1828266408dbbab5dbc5f16cf828cd7608b15464baf
- 全样本 n_trades：596
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:53:28+00:00
PRICE_ADJUSTMENT: yfinance split-normalized OHLC, prior-close ex-date total-return adjustment
ROBUSTNESS (IS only)
official_default: {"cagr": 0.022219572513546337, "ann_vol": 0.09019612439728916, "sharpe": 0.2888385399519148, "sharpe_excess": 0.20860501775781032, "max_drawdown": -0.21135164762295022, "total_return": 0.14074718421487908, "turnover": 8.126198765418696, "n_trades": 302}
price_window_45: {"cagr": 0.02602466525323388, "ann_vol": 0.0896623517375621, "sharpe": 0.3314723361972779, "sharpe_excess": 0.25079675728196976, "max_drawdown": -0.14214895909046155, "total_return": 0.16642885086847192, "turnover": 9.462237298422219, "n_trades": 298}
price_window_75: {"cagr": 0.015084340387081063, "ann_vol": 0.0900050879624381, "sharpe": 0.21142523081781778, "sharpe_excess": 0.1309619061738205, "max_drawdown": -0.18929136331786944, "total_return": 0.09385854518162517, "turnover": 8.267195554380054, "n_trades": 302}
macro_precision_0.25: {"cagr": 0.01568755812188738, "ann_vol": 0.08973625294072057, "sharpe": 0.21841893259620832, "sharpe_excess": 0.13779154251286851, "max_drawdown": -0.2182651507814951, "total_return": 0.09775934581215862, "turnover": 8.853540490634277, "n_trades": 302}
macro_precision_0.75: {"cagr": 0.025708992388829177, "ann_vol": 0.09067663195250406, "sharpe": 0.3253699530483875, "sharpe_excess": 0.24555798846249793, "max_drawdown": -0.20275845901487888, "total_return": 0.1642801270195764, "turnover": 7.6515379095733, "n_trades": 293}
price_only: {"cagr": 0.012276362679502384, "ann_vol": 0.08745706106792946, "sharpe": 0.18331778277405847, "sharpe_excess": 0.10058641685540334, "max_drawdown": -0.22184718049167673, "total_return": 0.07585196918375536, "turnover": 9.266055491647371, "n_trades": 302}
fixed_drift_belief: {"cagr": 0.03963566671688712, "ann_vol": 0.05435296614789388, "sharpe": 0.7423728460719904, "sharpe_excess": 0.609508102822655, "max_drawdown": -0.11736725935305126, "total_return": 0.26227227944351217, "turnover": 1.747061289700574, "n_trades": 432}
higher_cost: {"cagr": 0.013940294516775698, "ann_vol": 0.09030835546675434, "sharpe": 0.19853638949449928, "sharpe_excess": 0.11840896475156873, "max_drawdown": -0.2190466824276941, "total_return": 0.0864921118457549, "turnover": 8.12357484000562, "n_trades": 302}
REGIME_IS easing: {"sessions": 83, "mean_annualized_return_difference": {"price_only": 0.0015707014328215413, "fixed_drift_belief": -0.055650180207803615}}
REGIME_IS tightening: {"sessions": 561, "mean_annualized_return_difference": {"price_only": 0.0055752305150456195, "fixed_drift_belief": -0.02175268225370144}}
REGIME_IS unchanged: {"sessions": 865, "mean_annualized_return_difference": {"price_only": 0.013724448348783252, "fixed_drift_belief": -0.005511947662992461}}
PARAM_COMBOS_TRIED: 8
LOOKAHEAD_CHECK: earlier targets identical with truncated history; positive fill lag, delayed policy observations, open sizing and ex-date adjustment
IS: {"cagr": 0.022219572513546337, "ann_vol": 0.09019612439728916, "sharpe": 0.2888385399519148, "sharpe_excess": 0.20860501775781032, "max_drawdown": -0.21135164762295022, "total_return": 0.14074718421487908, "turnover": 8.126198765418696, "n_trades": 302}
OOS: {"cagr": 0.10931590440109962, "ann_vol": 0.11410564431146161, "sharpe": 0.9665571238340184, "sharpe_excess": 0.7377939700072589, "max_drawdown": -0.18027052498481144, "total_return": 0.8604425980446535, "turnover": 7.936063376302024, "n_trades": 294}
FULL: {"cagr": 0.06484880891417633, "ann_vol": 0.10285735906613938, "sharpe": 0.6624995921498988, "sharpe_excess": 0.5004908420631419, "max_drawdown": -0.21135164762295022, "total_return": 1.122294655112861, "turnover": 8.031194071320638, "n_trades": 596}
BENCHMARK: {"ticker": "SPY", "cagr": 0.13516966235686256, "ann_vol": 0.17334086624764145, "sharpe": 0.8184694850515122, "sharpe_excess": 0.7220282026211369, "max_drawdown": -0.33717263923504437, "total_return": 3.564764124223643, "turnover": 0.08341559037384087, "n_trades": 1}
RESULTS_JSON: {"strategy": "635_ex_ante_and_scenario_conditional_value_o", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.022219572513546337, "ann_vol": 0.09019612439728916, "sharpe": 0.2888385399519148, "sharpe_excess": 0.20860501775781032, "max_drawdown": -0.21135164762295022, "total_return": 0.14074718421487908, "turnover": 8.126198765418696, "n_trades": 302}, "oos": {"cagr": 0.10931590440109962, "ann_vol": 0.11410564431146161, "sharpe": 0.9665571238340184, "sharpe_excess": 0.7377939700072589, "max_drawdown": -0.18027052498481144, "total_return": 0.8604425980446535, "turnover": 7.936063376302024, "n_trades": 294}, "full": {"cagr": 0.06484880891417633, "ann_vol": 0.10285735906613938, "sharpe": 0.6624995921498988, "sharpe_excess": 0.5004908420631419, "max_drawdown": -0.21135164762295022, "total_return": 1.122294655112861, "turnover": 8.031194071320638, "n_trades": 596}, "benchmark": {"ticker": "SPY", "cagr": 0.13516966235686256, "ann_vol": 0.17334086624764145, "sharpe": 0.8184694850515122, "sharpe_excess": 0.7220282026211369, "max_drawdown": -0.33717263923504437, "total_return": 3.564764124223643, "turnover": 0.08341559037384087, "n_trades": 1}}
```
