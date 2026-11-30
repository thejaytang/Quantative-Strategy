# backtest_results — 1029_counter_monotonic_risk_allocations_and_d

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C455；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1029_counter_monotonic_risk_allocations_and_d && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 04:44:31 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1029_counter_monotonic_risk_allocations_and_d/logs/run_20261129_044431.log
- 日志 sha256：43bc035683b9e843f684da238e85e3160edc37bb2532c286a5db7ac532bb27fd
- 全样本 n_trades：395
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T02:13:17+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; forward total return with ex-date open reinvestment
ROBUSTNESS: in-sample only
  distortion_power=1.0 {"cagr": 0.07654416842870737, "ann_vol": 0.10506523120856345, "sharpe": 0.7547680272283599, "sharpe_excess": 0.7323832508510983, "max_drawdown": -0.15305144133424697, "total_return": 1.0883826927333748, "turnover": 1.3844158491020613, "n_trades": 227}
  distortion_power=1.03 {"cagr": 0.06171707140737226, "ann_vol": 0.09363720798925732, "sharpe": 0.6865727005154064, "sharpe_excess": 0.6615238752878977, "max_drawdown": -0.13630401421006622, "total_return": 0.8183403098203448, "turnover": 1.7054538136844206, "n_trades": 223}
  daily_es_limit=0.015 {"cagr": 0.06769991533144015, "ann_vol": 0.09076423488271379, "sharpe": 0.7673077852995795, "sharpe_excess": 0.7414286281729171, "max_drawdown": -0.13380068285793434, "total_return": 0.923271110500838, "turnover": 1.216847971313978, "n_trades": 227}
  daily_es_limit=0.025 {"cagr": 0.06847661255012216, "ann_vol": 0.10378397848387856, "sharpe": 0.6902880757613375, "sharpe_excess": 0.6676518902325503, "max_drawdown": -0.14768724109435072, "total_return": 0.9372854533724129, "turnover": 1.7352669394289064, "n_trades": 227}
  cost_and_slippage_x2 {"cagr": 0.06752806137149925, "ann_vol": 0.09997944745649066, "sharpe": 0.703785931905174, "sharpe_excess": 0.6803089315432691, "max_drawdown": -0.14662741964271242, "total_return": 0.920182615144133, "turnover": 1.5520543870874395, "n_trades": 227}
BENCHMARK: 50% SPY / 50% SHV monthly
IS: {"cagr": 0.06918329278418023, "ann_vol": 0.09995771269969836, "sharpe": 0.7194202628391553, "sharpe_excess": 0.6959055442249783, "max_drawdown": -0.1462804509525948, "total_return": 0.9501162104791063, "turnover": 1.553519321315678, "n_trades": 227}
BENCHMARK IS: {"cagr": 0.06730971061462543, "ann_vol": 0.08179247076639252, "sharpe": 0.8374285611563428, "sharpe_excess": 0.8072508009690764, "max_drawdown": -0.14368943093605158, "total_return": 0.9162649344626119, "turnover": 0.29084817238075583, "n_trades": 240}
OOS: {"cagr": 0.0811477585467042, "ann_vol": 0.11125987852245836, "sharpe": 0.7571561336243692, "sharpe_excess": 0.529963655564503, "max_drawdown": -0.22554289057177357, "total_return": 0.7244774030244578, "turnover": 2.0299904171385372, "n_trades": 168}
BENCHMARK OOS: {"cagr": 0.10086928332455836, "ann_vol": 0.09700479366539469, "sharpe": 1.039413142306672, "sharpe_excess": 0.7785893731965516, "max_drawdown": -0.17457302388069595, "total_return": 0.9565358346013229, "turnover": 0.24967445107895264, "n_trades": 168}
FULL: {"cagr": 0.07409174519377904, "ann_vol": 0.10474541515390609, "sharpe": 0.7349860570703685, "sharpe_excess": 0.6225369103373439, "max_drawdown": -0.22554289057177324, "total_return": 2.362931338242955, "turnover": 1.7496346460697079, "n_trades": 395}
BENCHMARK FULL: {"cagr": 0.08099712389671687, "ann_vol": 0.08836624175801089, "sharpe": 0.9257322626004479, "sharpe_excess": 0.7916126832696558, "max_drawdown": -0.1745730238806953, "total_return": 2.7492410128660114, "turnover": 0.2739010840993775, "n_trades": 408}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1029_ counter_monotonic_risk_allocations_and_d", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.06918329278418023, "ann_vol": 0.09995771269969836, "sharpe": 0.7194202628391553, "sharpe_excess": 0.6959055442249783, "max_drawdown": -0.1462804509525948, "total_return": 0.9501162104791063, "turnover": 1.553519321315678, "n_trades": 227}, "oos": {"cagr": 0.0811477585467042, "ann_vol": 0.11125987852245836, "sharpe": 0.7571561336243692, "sharpe_excess": 0.529963655564503, "max_drawdown": -0.22554289057177357, "total_return": 0.7244774030244578, "turnover": 2.0299904171385372, "n_trades": 168}, "full": {"cagr": 0.07409174519377904, "ann_vol": 0.10474541515390609, "sharpe": 0.7349860570703685, "sharpe_excess": 0.6225369103373439, "max_drawdown": -0.22554289057177324, "total_return": 2.362931338242955, "turnover": 1.7496346460697079, "n_trades": 395}, "benchmark": {"name": "50% SPY / 50% SHV monthly", "is": {"cagr": 0.06730971061462543, "ann_vol": 0.08179247076639252, "sharpe": 0.8374285611563428, "sharpe_excess": 0.8072508009690764, "max_drawdown": -0.14368943093605158, "total_return": 0.9162649344626119, "turnover": 0.29084817238075583, "n_trades": 240}, "oos": {"cagr": 0.10086928332455836, "ann_vol": 0.09700479366539469, "sharpe": 1.039413142306672, "sharpe_excess": 0.7785893731965516, "max_drawdown": -0.17457302388069595, "total_return": 0.9565358346013229, "turnover": 0.24967445107895264, "n_trades": 168}, "full": {"cagr": 0.08099712389671687, "ann_vol": 0.08836624175801089, "sharpe": 0.9257322626004479, "sharpe_excess": 0.7916126832696558, "max_drawdown": -0.1745730238806953, "total_return": 2.7492410128660114, "turnover": 0.2739010840993775, "n_trades": 408}}}
```
