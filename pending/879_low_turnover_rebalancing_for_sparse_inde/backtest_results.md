# backtest_results — 879_low_turnover_rebalancing_for_sparse_inde

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C167；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/879_low_turnover_rebalancing_for_sparse_inde && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:16:38 CET；耗时：52s；退出码：0
- 日志路径：/workspace/investment-system/strategies/879_low_turnover_rebalancing_for_sparse_inde/logs/run_20261128_051638.log
- 日志 sha256：73c72452f5fc3ecd81e81e9bf29fb4cfe69f73072b0b35fcc7dd65a96312f86c
- 全样本 n_trades：44
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:14:44+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; distributions reinvested at ex-date close
ROBUSTNESS (IS only; specifications fixed in config.yaml)
lower_turnover_budget | daily tracking RMSE 40.20 bp | one-way turnover 56.7216% | repair turnover 6.7466% | fills 39 | repair days 9
higher_turnover_budget | daily tracking RMSE 39.88 bp | one-way turnover 61.2194% | repair turnover 11.2444% | fills 47 | repair days 9
double_friction | daily tracking RMSE 40.08 bp | one-way turnover 58.9411% | repair turnover 8.9910% | fills 41 | repair days 9
initial_tracker_only | daily tracking RMSE 41.21 bp | one-way turnover 49.9750% | repair turnover 0.0000% | fills 15 | repair days 0
default (IS) | daily tracking RMSE 40.07 bp | one-way turnover 58.9705% | repair turnover 8.9955% | fills 41 | repair days 9
default (OOS) | daily tracking RMSE 51.56 bp | one-way turnover 0.9995% | repair turnover 0.9995% | fills 3 | repair days 1
default (full) | daily tracking RMSE 41.91 bp | one-way turnover 59.9700% | repair turnover 9.9950% | fills 44 | repair days 10
Date Range: 2024-02-27 to 2026-11-25
IS strategy: {"cagr": 0.18063999432290068, "ann_vol": 0.15292710269435236, "sharpe": 1.1622193450499774, "sharpe_excess": 0.8794347683345755, "max_drawdown": -0.1813627051516743, "total_return": 0.47713050657567524, "turnover": 0.589705147426287, "n_trades": 41}
IS SPY: {"cagr": 0.19331782843645673, "ann_vol": 0.1612741143233463, "sharpe": 1.176259708885274, "sharpe_excess": 0.9078570197272603, "max_drawdown": -0.18755317719784848, "total_return": 0.514662892716022, "turnover": 0.49975012493753124, "n_trades": 1}
OOS strategy: {"cagr": 0.044058806675520756, "ann_vol": 0.1473995965166178, "sharpe": 0.3654381835904726, "sharpe_excess": 0.1175685229875835, "max_drawdown": -0.07715398566017484, "total_return": 0.017082623684999243, "turnover": 0.009995002498750625, "n_trades": 3}
OOS SPY: {"cagr": -0.08938849305469143, "ann_vol": 0.17164719788357707, "sharpe": -0.46035788228673147, "sharpe_excess": -0.6735429199202764, "max_drawdown": -0.11459526655375529, "total_return": -0.036118308318273784, "turnover": 0.0, "n_trades": 0}
FULL strategy: {"cagr": 0.16002649848549488, "ann_vol": 0.15206746222652195, "sharpe": 1.0520856289582732, "sharpe_excess": 0.774158449001304, "max_drawdown": -0.1813627051516743, "total_return": 0.5023637711531375, "turnover": 0.5997001499250376, "n_trades": 44}
FULL SPY: {"cagr": 0.1479761451244892, "ann_vol": 0.16278007909012623, "sharpe": 0.9288645781871493, "sharpe_excess": 0.6692340818945112, "max_drawdown": -0.18755317719784848, "total_return": 0.4599558313586547, "turnover": 0.49975012493753124, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
已回测 | pending review
RESULTS_JSON: {"strategy": "879_ low_turnover_rebalancing_for_sparse_inde", "data_range": {"start": "2024-02-27", "end": "2026-11-25"}, "is": {"cagr": 0.18063999432290068, "ann_vol": 0.15292710269435236, "sharpe": 1.1622193450499774, "sharpe_excess": 0.8794347683345755, "max_drawdown": -0.1813627051516743, "total_return": 0.47713050657567524, "turnover": 0.589705147426287, "n_trades": 41}, "oos": {"cagr": 0.044058806675520756, "ann_vol": 0.1473995965166178, "sharpe": 0.3654381835904726, "sharpe_excess": 0.1175685229875835, "max_drawdown": -0.07715398566017484, "total_return": 0.017082623684999243, "turnover": 0.009995002498750625, "n_trades": 3}, "full": {"cagr": 0.16002649848549488, "ann_vol": 0.15206746222652195, "sharpe": 1.0520856289582732, "sharpe_excess": 0.774158449001304, "max_drawdown": -0.1813627051516743, "total_return": 0.5023637711531375, "turnover": 0.5997001499250376, "n_trades": 44}, "benchmark": {"symbol": "SPY", "is": {"cagr": 0.19331782843645673, "ann_vol": 0.1612741143233463, "sharpe": 1.176259708885274, "sharpe_excess": 0.9078570197272603, "max_drawdown": -0.18755317719784848, "total_return": 0.514662892716022, "turnover": 0.49975012493753124, "n_trades": 1}, "oos": {"cagr": -0.08938849305469143, "ann_vol": 0.17164719788357707, "sharpe": -0.46035788228673147, "sharpe_excess": -0.6735429199202764, "max_drawdown": -0.11459526655375529, "total_return": -0.036118308318273784, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1479761451244892, "ann_vol": 0.16278007909012623, "sharpe": 0.9288645781871493, "sharpe_excess": 0.6692340818945112, "max_drawdown": -0.18755317719784848, "total_return": 0.4599558313586547, "turnover": 0.49975012493753124, "n_trades": 1}}}
```
