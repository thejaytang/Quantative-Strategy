# backtest_results — 777_bayesian_optimization_for_cvar_based_por

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C317；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/777_bayesian_optimization_for_cvar_based_por && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:50:02 CET；耗时：45s；退出码：0
- 日志路径：/workspace/investment-system/strategies/777_bayesian_optimization_for_cvar_based_por/logs/run_20261127_195002.log
- 日志 sha256：f4a2faaa7d7727bdf41983c7e8d69eda6380bb13ac13192441e06fd9e73c1162
- 全样本 n_trades：1273
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:44:42+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; distributions reinvested at ex-date open; auto_adjust=False
ROBUSTNESS (IS only)
default: {"cagr": 0.011950453569355979, "ann_vol": 0.036036160438100324, "sharpe": 0.34769404285037425, "sharpe_excess": 0.3279461784670675, "max_drawdown": -0.10295978179259047, "total_return": 0.1126839533902475, "turnover": 42.05109313223758, "n_trades": 782}
alpha=0.925: {"cagr": 0.008418522134815642, "ann_vol": 0.03659239709722624, "sharpe": 0.2474039031148031, "sharpe_excess": 0.22751097536663026, "max_drawdown": -0.12106750652064402, "total_return": 0.07826121226768801, "turnover": 39.97001683611387, "n_trades": 742}
alpha=0.975: {"cagr": 0.012271134204770329, "ann_vol": 0.03621031298468594, "sharpe": 0.3549510130000189, "sharpe_excess": 0.3350988790432002, "max_drawdown": -0.10874054827775947, "total_return": 0.11585719189736787, "turnover": 42.34980267404251, "n_trades": 771}
return_band_fraction=0.05: {"cagr": 0.012899066139312687, "ann_vol": 0.03593546919933775, "sharpe": 0.37464227132402317, "sharpe_excess": 0.3548973238006783, "max_drawdown": -0.10220745076995308, "total_return": 0.12209408390398324, "turnover": 41.440218793866556, "n_trades": 782}
return_band_fraction=0.15: {"cagr": 0.011248911614004875, "ann_vol": 0.03601852775373148, "sharpe": 0.3285912270021462, "sharpe_excess": 0.30879159577406917, "max_drawdown": -0.1027641279411926, "total_return": 0.10576991720215312, "turnover": 39.915578444989556, "n_trades": 748}
exact_cvar_no_upper_band: {"cagr": 0.014647852232344327, "ann_vol": 0.0286010191382452, "sharpe": 0.5227481939431565, "sharpe_excess": 0.4977761345341876, "max_drawdown": -0.05762051015877123, "total_return": 0.13962739642983268, "turnover": 28.412367150249196, "n_trades": 526}
OPTIMIZER_COUNTS: {"rebalances": 204, "reserve_only": 4, "return_screens": 8756, "cvar_evaluations": 4346}
LOOK_AHEAD_CHECK: close-only trailing windows; lagged open sizing; ex-date actions at open; split-adjusted ratios; truncated default IS re-run matches; variants end at IS cutoff
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.011950453569355979, "ann_vol": 0.036036160438100324, "sharpe": 0.34769404285037425, "sharpe_excess": 0.3279461784670675, "max_drawdown": -0.10295978179259047, "total_return": 0.1126839533902475, "turnover": 42.05109313223758, "n_trades": 782}
OOS: {"cagr": 0.031239890479566323, "ann_vol": 0.035631189299658916, "sharpe": 0.8812089403396416, "sharpe_excess": 0.20018190139432843, "max_drawdown": -0.07925137577958818, "total_return": 0.2782404570381656, "turnover": 28.12733345793805, "n_trades": 491}
FULL: {"cagr": 0.020976904098330307, "ann_vol": 0.03584699625328603, "sharpe": 0.5970826591256542, "sharpe_excess": 0.26826434623287004, "max_drawdown": -0.10295978179259047, "total_return": 0.422277645120553, "turnover": 70.17842659017563, "n_trades": 1273}
BENCHMARK (SPY buy and hold): {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648338, "sharpe": 0.8568882489056618, "sharpe_excess": 0.7903588282505031, "max_drawdown": -0.33722737548691084, "total_return": 9.27366851276752, "turnover": 0.9995002498750623, "n_trades": 1}
RESULTS_JSON: {"strategy": "777_ bayesian_optimization_for_cvar_based_por", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.011950453569355979, "ann_vol": 0.036036160438100324, "sharpe": 0.34769404285037425, "sharpe_excess": 0.3279461784670675, "max_drawdown": -0.10295978179259047, "total_return": 0.1126839533902475, "turnover": 42.05109313223758, "n_trades": 782}, "oos": {"cagr": 0.031239890479566323, "ann_vol": 0.035631189299658916, "sharpe": 0.8812089403396416, "sharpe_excess": 0.20018190139432843, "max_drawdown": -0.07925137577958818, "total_return": 0.2782404570381656, "turnover": 28.12733345793805, "n_trades": 491}, "full": {"cagr": 0.020976904098330307, "ann_vol": 0.03584699625328603, "sharpe": 0.5970826591256542, "sharpe_excess": 0.26826434623287004, "max_drawdown": -0.10295978179259047, "total_return": 0.422277645120553, "turnover": 70.17842659017563, "n_trades": 1273}, "benchmark": {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648338, "sharpe": 0.8568882489056618, "sharpe_excess": 0.7903588282505031, "max_drawdown": -0.33722737548691084, "total_return": 9.27366851276752, "turnover": 0.9995002498750623, "n_trades": 1}}
```
