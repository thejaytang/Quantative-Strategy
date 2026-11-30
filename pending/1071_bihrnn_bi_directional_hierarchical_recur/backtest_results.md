# backtest_results — 1071_bihrnn_bi_directional_hierarchical_recur

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C513；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1071_bihrnn_bi_directional_hierarchical_recur && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:17:44 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1071_bihrnn_bi_directional_hierarchical_recur/logs/run_20261129_141744.log
- 日志 sha256：0787ef9e317e153507f527956f98efecddcbef37861a2eb9a56c01566388e02a
- 全样本 n_trades：33
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T11:14:23+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close (auto_adjust=False) and ex-date dividend/capital gain cash flows, reinvested at the open
LOOK_AHEAD_CHECK: Month-end close signal, later open sizing and fill, 5 calendar-month lag on unadjusted CPI, ex-date ETF payouts, training fixed during OOS. The lag covers the published October 2016 correction. FRED provides current values.
IS {"cagr": 0.014576588310492022, "ann_vol": 0.16893044360645054, "sharpe": 0.1699100367980086, "sharpe_excess": 0.14756230641741405, "max_drawdown": -0.5244018174862812, "total_return": 0.17235295707199683, "turnover": 1.909132690896246, "n_trades": 21}
BENCHMARK SPY IS {"cagr": 0.07166980152520508, "ann_vol": 0.20063108062661802, "sharpe": 0.4452618420273472, "sharpe_excess": 0.42513620966563553, "max_drawdown": -0.5244018174862812, "total_return": 1.1395037569024833, "turnover": 0.09096209745887517, "n_trades": 1}
OOS {"cagr": 0.12963072589696334, "ann_vol": 0.1447839856489877, "sharpe": 0.914547805021594, "sharpe_excess": 0.7579793865138889, "max_drawdown": -0.24492340105042765, "total_return": 1.0758637689169337, "turnover": 2.000492972880532, "n_trades": 12}
BENCHMARK SPY OOS {"cagr": 0.17117016009039765, "ann_vol": 0.19829767681316143, "sharpe": 0.8966522579780091, "sharpe_excess": 0.7822463369554288, "max_drawdown": -0.3372273754869102, "total_return": 1.577361805830657, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.05377420425136181, "ann_vol": 0.1608371013407231, "sharpe": 0.406003435752736, "sharpe_excess": 0.34012888209882786, "max_drawdown": -0.5244018174862812, "total_return": 1.4336450279683928, "turnover": 1.9413724725733372, "n_trades": 33}
BENCHMARK SPY FULL {"cagr": 0.10577797018153423, "ann_vol": 0.19980532562142445, "sharpe": 0.6033545429380902, "sharpe_excess": 0.549812733557493, "max_drawdown": -0.5244018174862812, "total_return": 4.5142752664716825, "turnover": 0.05886282960122115, "n_trades": 1}
ROBUSTNESS (IS only)
lookback_months=9 {"cagr": -0.004501364202330493, "ann_vol": 0.16570953662615892, "sharpe": 0.05540521112390006, "sharpe_excess": 0.03339298680459335, "max_drawdown": -0.5244018174862812, "total_return": -0.048364385828803313, "turnover": 2.2724309086973573, "n_trades": 25}
lookback_months=15 {"cagr": 0.027099670892585248, "ann_vol": 0.16408850626516802, "sharpe": 0.2446732774234879, "sharpe_excess": 0.22194937596704883, "max_drawdown": -0.4818612111048802, "total_return": 0.3415295567721841, "turnover": 2.636073785222974, "n_trades": 29}
hierarchy_penalty=0.1 {"cagr": 0.014576588310492022, "ann_vol": 0.16893044360645054, "sharpe": 0.1699100367980086, "sharpe_excess": 0.14756230641741405, "max_drawdown": -0.5244018174862812, "total_return": 0.17235295707199683, "turnover": 1.909132690896246, "n_trades": 21}
hierarchy_penalty=0.4 {"cagr": 0.00894627982022933, "ann_vol": 0.16747622998364461, "sharpe": 0.13669911353042516, "sharpe_excess": 0.11438251762419531, "max_drawdown": -0.5244018174862812, "total_return": 0.1028144009648817, "turnover": 2.272876672608886, "n_trades": 25}
headline_only {"cagr": 0.016757728573893127, "ann_vol": 0.15920052888190347, "sharpe": 0.1836340654932498, "sharpe_excess": 0.16037354251488325, "max_drawdown": -0.480704662842095, "total_return": 0.2003458140652532, "turnover": 2.817618410095826, "n_trades": 31}
cost_and_slippage_x2 {"cagr": 0.013608104404197352, "ann_vol": 0.16894959911196594, "sharpe": 0.16425691992045272, "sharpe_excess": 0.14194841797879956, "max_drawdown": -0.5246394644811825, "total_return": 0.16011471600821303, "turnover": 1.908179062006057, "n_trades": 21}
PARAM_COMBOS_THIS_RUN: 7
DISCARDED_DEVELOPMENT_COMBOS: 7 (2016 CPI correction timing)
PARAM_COMBOS_TRIED: 14
RESULTS_JSON: {"strategy": "1071_bihrnn_bi_directional_hierarchical_recur", "data_range": {"start": "2008-01-02", "end": "2024-12-31"}, "is": {"cagr": 0.014576588310492022, "ann_vol": 0.16893044360645054, "sharpe": 0.1699100367980086, "sharpe_excess": 0.14756230641741405, "max_drawdown": -0.5244018174862812, "total_return": 0.17235295707199683, "turnover": 1.909132690896246, "n_trades": 21}, "oos": {"cagr": 0.12963072589696334, "ann_vol": 0.1447839856489877, "sharpe": 0.914547805021594, "sharpe_excess": 0.7579793865138889, "max_drawdown": -0.24492340105042765, "total_return": 1.0758637689169337, "turnover": 2.000492972880532, "n_trades": 12}, "full": {"cagr": 0.05377420425136181, "ann_vol": 0.1608371013407231, "sharpe": 0.406003435752736, "sharpe_excess": 0.34012888209882786, "max_drawdown": -0.5244018174862812, "total_return": 1.4336450279683928, "turnover": 1.9413724725733372, "n_trades": 33}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.07166980152520508, "ann_vol": 0.20063108062661802, "sharpe": 0.4452618420273472, "sharpe_excess": 0.42513620966563553, "max_drawdown": -0.5244018174862812, "total_return": 1.1395037569024833, "turnover": 0.09096209745887517, "n_trades": 1}, "oos": {"cagr": 0.17117016009039765, "ann_vol": 0.19829767681316143, "sharpe": 0.8966522579780091, "sharpe_excess": 0.7822463369554288, "max_drawdown": -0.3372273754869102, "total_return": 1.577361805830657, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.10577797018153423, "ann_vol": 0.19980532562142445, "sharpe": 0.6033545429380902, "sharpe_excess": 0.549812733557493, "max_drawdown": -0.5244018174862812, "total_return": 4.5142752664716825, "turnover": 0.05886282960122115, "n_trades": 1}}}
```
