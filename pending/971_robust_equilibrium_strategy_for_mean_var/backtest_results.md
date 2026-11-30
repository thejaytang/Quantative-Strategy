# backtest_results — 971_robust_equilibrium_strategy_for_mean_var

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C368；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/971_robust_equilibrium_strategy_for_mean_var && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:13:05 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/971_robust_equilibrium_strategy_for_mean_var/logs/run_20261128_161305.log
- 日志 sha256：17e383ccd4d7d8841a7a17707322c76d4d53aabe94a6953a1f3d756f08258a8b
- 全样本 n_trades：201
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T14:17:22+00:00
PRICE_ADJUSTMENT: yfinance split-normalized OHLC and ex-date distributions (auto_adjust=False)
ROBUSTNESS (IS only)
  confidence=0.9 {"cagr": 0.02627282945070042, "ann_vol": 0.0558009502370959, "sharpe": 0.4927023975465648, "sharpe_excess": 0.4802399851795953, "max_drawdown": -0.08555829270171189, "total_return": 0.2625000348026798, "turnover": 4.051558310226637, "n_trades": 116}
  confidence=0.975 {"cagr": 0.0037577619181881072, "ann_vol": 0.015251819571614166, "sharpe": 0.25354024719144946, "sharpe_excess": 0.2115608661411593, "max_drawdown": -0.04353911264265076, "total_return": 0.03428650422905832, "turnover": 1.3489629448885196, "n_trades": 63}
  execution_cost_multiplier=2 {"cagr": 0.008992433606478833, "ann_vol": 0.03239407229660868, "sharpe": 0.29256520067746444, "sharpe_excess": 0.2715036607744437, "max_drawdown": -0.06688787918577466, "total_return": 0.08378940427571924, "turnover": 2.721212671021111, "n_trades": 84}
IS: {"cagr": 0.01036662828929602, "ann_vol": 0.032358194483180586, "sharpe": 0.3349158739518646, "sharpe_excess": 0.31409113492764695, "max_drawdown": -0.06670046888933145, "total_return": 0.09712880785211953, "turnover": 2.72186782249035, "n_trades": 84}
BENCHMARK IS (monthly equal weight): {"cagr": 0.14352425529736101, "ann_vol": 0.12210357337820617, "sharpe": 1.1596940164125378, "sharpe_excess": 1.1518430703268905, "max_drawdown": -0.21694030458178648, "total_return": 2.338220581156915, "turnover": 0.38899203879012495, "n_trades": 432}
OOS: {"cagr": 0.035104262292511956, "ann_vol": 0.03686242392976807, "sharpe": 0.9545985161011018, "sharpe_excess": 0.29717565735161544, "max_drawdown": -0.10150243720719343, "total_return": 0.3169687556976948, "turnover": 2.063587728441721, "n_trades": 117}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.10313067108336793, "ann_vol": 0.1594395541580444, "sharpe": 0.6955930651586527, "sharpe_excess": 0.5431403768442734, "max_drawdown": -0.29730778001483193, "total_return": 1.1886176885233968, "turnover": 0.288631107545663, "n_trades": 384}
FULL: {"cagr": 0.02192620703508652, "ann_vol": 0.03455413267424499, "sharpe": 0.6450686389690674, "sharpe_excess": 0.30495440655239375, "max_drawdown": -0.10150243720719321, "total_return": 0.4448843609170978, "turnover": 2.4122791253126623, "n_trades": 201}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.12434617723401842, "ann_vol": 0.14088670896355507, "sharpe": 0.9026093346952772, "sharpe_excess": 0.8180968021073339, "max_drawdown": -0.2973077800148325, "total_return": 6.3060886121128625, "turnover": 0.3417923585439573, "n_trades": 816}
RISKY_ETF_TRADES: 76
PARAM_COMBOS_TRIED: 4
LOOK_AHEAD_CHECK: prior-close inputs; open sizing; cash distributions after fills; split-consistent relatives; IS-only variants
已回测 · 待审
RESULTS_JSON: {"strategy": "971_robust_equilibrium_strategy_for_mean_var", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.01036662828929602, "ann_vol": 0.032358194483180586, "sharpe": 0.3349158739518646, "sharpe_excess": 0.31409113492764695, "max_drawdown": -0.06670046888933145, "total_return": 0.09712880785211953, "turnover": 2.72186782249035, "n_trades": 84}, "oos": {"cagr": 0.035104262292511956, "ann_vol": 0.03686242392976807, "sharpe": 0.9545985161011018, "sharpe_excess": 0.29717565735161544, "max_drawdown": -0.10150243720719343, "total_return": 0.3169687556976948, "turnover": 2.063587728441721, "n_trades": 117}, "full": {"cagr": 0.02192620703508652, "ann_vol": 0.03455413267424499, "sharpe": 0.6450686389690674, "sharpe_excess": 0.30495440655239375, "max_drawdown": -0.10150243720719321, "total_return": 0.4448843609170978, "turnover": 2.4122791253126623, "n_trades": 201}, "benchmark": {"cagr": 0.12434617723401842, "ann_vol": 0.14088670896355507, "sharpe": 0.9026093346952772, "sharpe_excess": 0.8180968021073339, "max_drawdown": -0.2973077800148325, "total_return": 6.3060886121128625, "turnover": 0.3417923585439573, "n_trades": 816}}
```
