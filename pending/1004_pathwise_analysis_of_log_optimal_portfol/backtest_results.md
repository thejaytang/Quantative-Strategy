# backtest_results — 1004_pathwise_analysis_of_log_optimal_portfol

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C423；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1004_pathwise_analysis_of_log_optimal_portfol && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:07:11 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1004_pathwise_analysis_of_log_optimal_portfol/logs/run_20261129_000711.log
- 日志 sha256：de74391dcf591092254d63ca1a6bc3dd52e130e22fb76c12d3505199ade9d2ba
- 全样本 n_trades：191
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T21:14:12+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; ex-date distributions reinvested at the open
ROBUSTNESS (IS only)
  lookback_189: {"cagr": 0.009606623417288018, "ann_vol": 0.16312256614926188, "sharpe": 0.14030355280986662, "sharpe_excess": 0.13732743389393354, "max_drawdown": -0.3456107128119499, "total_return": 0.07936441906335312, "turnover": 9.750543832774456, "n_trades": 108}
  lookback_315: {"cagr": 0.04753936090473165, "ann_vol": 0.16370383477713696, "sharpe": 0.3657303008633083, "sharpe_excess": 0.36248509634714704, "max_drawdown": -0.33359659277781795, "total_return": 0.4491811620060411, "turnover": 7.265508062048052, "n_trades": 99}
  higher_friction: {"cagr": 0.051791922526611245, "ann_vol": 0.1627245472084192, "sharpe": 0.3918999892108392, "sharpe_excess": 0.38871612593927946, "max_drawdown": -0.3385645799279351, "total_return": 0.496847582957584, "turnover": 8.122014912348451, "n_trades": 105}
PARAM_COMBOS_TRIED: 4
IS (2010-01-04 through 2017-12-29): {'cagr': 0.06470636220889592, 'ann_vol': 0.1625209141040008, 'sharpe': 0.46728507471175523, 'sharpe_excess': 0.46404606085436345, 'max_drawdown': -0.31759025636619687, 'total_return': 0.6501165834782463, 'turnover': 8.132761307388515, 'n_trades': 105}
OOS (2018-01-02 through 2025-12-31): {'cagr': 0.12697458461814426, 'ann_vol': 0.19562489032139582, 'sharpe': 0.709165997647658, 'sharpe_excess': 0.5852359906624268, 'max_drawdown': -0.34844647846962895, 'total_return': 1.5958699673296088, 'turnover': 5.941676909317895, 'n_trades': 86}
FULL: {'cagr': 0.09538263382748124, 'ann_vol': 0.1798165687256126, 'sharpe': 0.5968385263266867, 'sharpe_excess': 0.5280092726955294, 'max_drawdown': -0.3484464784696304, 'total_return': 3.2834880816436867, 'turnover': 7.0377636124282725, 'n_trades': 191}
BENCHMARK (SPY buy and hold): {'cagr': 0.13981686585861897, 'ann_vol': 0.17208569615860667, 'sharpe': 0.8469309352610594, 'sharpe_excess': 0.7746426401475756, 'max_drawdown': -0.33722737548691073, 'total_return': 7.08270958608864, 'turnover': 0.06259295799416394, 'n_trades': 1}
确有交易 | 已回测 | pending review | 192 scheduled rebalances
RESULTS_JSON: {"strategy": "1004_ pathwise_analysis_of_log_optimal_portfol", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.06470636220889592, "ann_vol": 0.1625209141040008, "sharpe": 0.46728507471175523, "sharpe_excess": 0.46404606085436345, "max_drawdown": -0.31759025636619687, "total_return": 0.6501165834782463, "turnover": 8.132761307388515, "n_trades": 105}, "oos": {"cagr": 0.12697458461814426, "ann_vol": 0.19562489032139582, "sharpe": 0.709165997647658, "sharpe_excess": 0.5852359906624268, "max_drawdown": -0.34844647846962895, "total_return": 1.5958699673296088, "turnover": 5.941676909317895, "n_trades": 86}, "full": {"cagr": 0.09538263382748124, "ann_vol": 0.1798165687256126, "sharpe": 0.5968385263266867, "sharpe_excess": 0.5280092726955294, "max_drawdown": -0.3484464784696304, "total_return": 3.2834880816436867, "turnover": 7.0377636124282725, "n_trades": 191}, "benchmark": {"cagr": 0.13981686585861897, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610594, "sharpe_excess": 0.7746426401475756, "max_drawdown": -0.33722737548691073, "total_return": 7.08270958608864, "turnover": 0.06259295799416394, "n_trades": 1}}
```
