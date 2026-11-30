# backtest_results — 1025_time_limited_metaheuristics_for_cardinal

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C450；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1025_time_limited_metaheuristics_for_cardinal && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 03:13:00 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1025_time_limited_metaheuristics_for_cardinal/logs/run_20261129_031300.log
- 日志 sha256：5efde87cbf13c90b1fdd50759200f735830152d15e9b5e2d257769ab33d7baf2
- 全样本 n_trades：1936
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:44:30+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized Open and Close, explicit ex-date distributions and delayed cash availability
ROBUSTNESS (IS only)
lookback_189: {"cagr": 0.09778471193594851, "ann_vol": 0.091975837235813, "sharpe": 1.060571306948261, "sharpe_excess": 1.054547317785088, "max_drawdown": -0.1248314275353477, "total_return": 1.1069541245545151, "turnover": 4.168359323397384, "n_trades": 1032}
lookback_315: {"cagr": 0.10074316065133626, "ann_vol": 0.08414851058095522, "sharpe": 1.1829861415866534, "sharpe_excess": 1.1759484766456285, "max_drawdown": -0.09195985172120613, "total_return": 1.1527406108196647, "turnover": 3.498460677517166, "n_trades": 1029}
cardinality_9: {"cagr": 0.0928003648204454, "ann_vol": 0.09154292949770554, "sharpe": 1.015430125236965, "sharpe_excess": 1.0094022777267764, "max_drawdown": -0.12546926972678063, "total_return": 1.0317385978228364, "turnover": 3.609518296895152, "n_trades": 939}
cardinality_11: {"cagr": 0.09038490153827272, "ann_vol": 0.09152101016681234, "sharpe": 0.9914671317123448, "sharpe_excess": 0.9854875114792822, "max_drawdown": -0.1273314504985501, "total_return": 0.9961411836047118, "turnover": 3.801472352478848, "n_trades": 1112}
double_cost_and_slippage: {"cagr": 0.08909971786403892, "ann_vol": 0.09131084269148622, "sharpe": 0.9806147288660942, "sharpe_excess": 0.9746284790069282, "max_drawdown": -0.12488269622530512, "total_return": 0.977424372969647, "turnover": 3.6740847698842773, "n_trades": 1031}
STRATEGY IS: {"cagr": 0.0910989919179852, "ann_vol": 0.09130411535963079, "sharpe": 1.000773859969968, "sharpe_excess": 0.9947620306859492, "max_drawdown": -0.12467096431109082, "total_return": 1.0066076907756134, "turnover": 3.6744174331716057, "n_trades": 1031}
BENCHMARK IS: {"cagr": 0.10179313533170475, "ann_vol": 0.077840751059921, "sharpe": 1.2845120708168452, "sharpe_excess": 1.2757997222958604, "max_drawdown": -0.08300359349684905, "total_return": 1.1691985544219987, "turnover": 0.3224309751538239, "n_trades": 192}
STRATEGY OOS: {"cagr": 0.06810725218787228, "ann_vol": 0.11682030448907113, "sharpe": 0.6226445826940149, "sharpe_excess": 0.43494410136495354, "max_drawdown": -0.17562468274830623, "total_return": 0.5847596087225204, "turnover": 3.752743151967897, "n_trades": 905}
BENCHMARK OOS: {"cagr": 0.0858287145497525, "ann_vol": 0.11461363015943776, "sharpe": 0.775968512994221, "sharpe_excess": 0.5847792653454496, "max_drawdown": -0.21176970491040414, "total_return": 0.777884428309702, "turnover": 0.24625609011259592, "n_trades": 168}
STRATEGY FULL: {"cagr": 0.08030978314977211, "ann_vol": 0.10397978607614612, "sharpe": 0.7951389692338999, "sharpe_excess": 0.6939803920306749, "max_drawdown": -0.1756246827483059, "total_return": 2.1799908188931454, "turnover": 3.7109652844700336, "n_trades": 1936}
BENCHMARK FULL: {"cagr": 0.09431491753684385, "ann_vol": 0.09674176535014489, "sharpe": 0.9802480043190579, "sharpe_excess": 0.8712739136397263, "max_drawdown": -0.21176970491040403, "total_return": 2.8565843318187603, "turnover": 0.28688673229277395, "n_trades": 360}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1025_ time_limited_metaheuristics_for_cardinal", "data_range": {"start": "2010-01-04", "end": "2024-12-31", "is_end": "2017-12-29", "oos_start": "2018-01-02"}, "is": {"cagr": 0.0910989919179852, "ann_vol": 0.09130411535963079, "sharpe": 1.000773859969968, "sharpe_excess": 0.9947620306859492, "max_drawdown": -0.12467096431109082, "total_return": 1.0066076907756134, "turnover": 3.6744174331716057, "n_trades": 1031}, "oos": {"cagr": 0.06810725218787228, "ann_vol": 0.11682030448907113, "sharpe": 0.6226445826940149, "sharpe_excess": 0.43494410136495354, "max_drawdown": -0.17562468274830623, "total_return": 0.5847596087225204, "turnover": 3.752743151967897, "n_trades": 905}, "full": {"cagr": 0.08030978314977211, "ann_vol": 0.10397978607614612, "sharpe": 0.7951389692338999, "sharpe_excess": 0.6939803920306749, "max_drawdown": -0.1756246827483059, "total_return": 2.1799908188931454, "turnover": 3.7109652844700336, "n_trades": 1936}, "benchmark": {"cagr": 0.09431491753684385, "ann_vol": 0.09674176535014489, "sharpe": 0.9802480043190579, "sharpe_excess": 0.8712739136397263, "max_drawdown": -0.21176970491040403, "total_return": 2.8565843318187603, "turnover": 0.28688673229277395, "n_trades": 360}}
```
