# backtest_results — 765_portfolio_selection_via_topological_data

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C308；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/765_portfolio_selection_via_topological_data && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:49:38 CET；耗时：54s；退出码：0
- 日志路径：/workspace/investment-system/strategies/765_portfolio_selection_via_topological_data/logs/run_20261127_194938.log
- 日志 sha256：9793c64c97a312be823dd5443172f6c355af0fa63484acd036dfa7625d74a410
- 全样本 n_trades：1642
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/765_portfolio_selection_via_topological_data/strategy.py:77: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  raw = pd.read_csv(
DATA_FETCHED_AT: 2026-11-27T18:43:08+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted open/close (auto_adjust=False), forward total return with cash dividends reinvested at ex-date open
LOOKAHEAD_CHECK: trailing close signals; open sized fills; published universe; forward split/dividend basis; exact isolated IS prefix match
ROBUSTNESS (IS only)
lookback=105: {"cagr": 0.023299391629586275, "ann_vol": 0.17137520904435277, "sharpe": 0.2199776749367181, "sharpe_excess": 0.1760862501799554, "max_drawdown": -0.2142387154851273, "total_return": 0.04122466229960575, "turnover": 10.145240545230664, "n_trades": 593}
lookback=147: {"cagr": 0.049864580342567466, "ann_vol": 0.1664980209376616, "sharpe": 0.3754763482509915, "sharpe_excess": 0.3302917102198349, "max_drawdown": -0.1934945772770339, "total_return": 0.0890983730511703, "turnover": 9.043905356850294, "n_trades": 580}
cost_and_slippage_multiplier=2: {"cagr": 0.042203343733501875, "ann_vol": 0.17076939038395272, "sharpe": 0.3274155166783009, "sharpe_excess": 0.28341895022975183, "max_drawdown": -0.2192678125904962, "total_return": 0.07519701193076367, "turnover": 9.8645660548254, "n_trades": 600}
PARAM_COMBOS_TRIED: 4
BENCHMARK: SPY buy and hold, full period
IS: {"cagr": 0.054004500958381385, "ann_vol": 0.17075452789321074, "sharpe": 0.39338267575497565, "sharpe_excess": 0.34938674132552355, "max_drawdown": -0.21269679117498186, "total_return": 0.09664221330846567, "turnover": 9.868700258041722, "n_trades": 600}
OOS: {"cagr": 0.15679602868707643, "ann_vol": 0.1379729103976926, "sharpe": 1.1249460103461097, "sharpe_excess": 0.7857799434876501, "max_drawdown": -0.17977395657494866, "total_return": 0.5444231079903141, "turnover": 17.255326560999485, "n_trades": 1042}
FULL: {"cagr": 0.11762483242823385, "ann_vol": 0.15089361351424022, "sharpe": 0.8126319973144265, "sharpe_excess": 0.5990124882728193, "max_drawdown": -0.21269679117498186, "total_return": 0.6936795754312381, "turnover": 27.12402681904121, "n_trades": 1642}
BENCHMARK: {"cagr": 0.13553313820604784, "ann_vol": 0.1718537164506473, "sharpe": 0.8254474380708035, "sharpe_excess": 0.6377703368665217, "max_drawdown": -0.2449234010504281, "total_return": 0.8261732204250356, "turnover": 0.4995004995004995, "n_trades": 1}
已回测
RESULTS_JSON: {"strategy": "765_ portfolio_selection_via_topological_data", "data_range": {"start": "2021-04-01", "end": "2025-12-31", "is_end": "2022-12-30", "oos_start": "2023-01-03"}, "is": {"cagr": 0.054004500958381385, "ann_vol": 0.17075452789321074, "sharpe": 0.39338267575497565, "sharpe_excess": 0.34938674132552355, "max_drawdown": -0.21269679117498186, "total_return": 0.09664221330846567, "turnover": 9.868700258041722, "n_trades": 600}, "oos": {"cagr": 0.15679602868707643, "ann_vol": 0.1379729103976926, "sharpe": 1.1249460103461097, "sharpe_excess": 0.7857799434876501, "max_drawdown": -0.17977395657494866, "total_return": 0.5444231079903141, "turnover": 17.255326560999485, "n_trades": 1042}, "full": {"cagr": 0.11762483242823385, "ann_vol": 0.15089361351424022, "sharpe": 0.8126319973144265, "sharpe_excess": 0.5990124882728193, "max_drawdown": -0.21269679117498186, "total_return": 0.6936795754312381, "turnover": 27.12402681904121, "n_trades": 1642}, "benchmark": {"cagr": 0.13553313820604784, "ann_vol": 0.1718537164506473, "sharpe": 0.8254474380708035, "sharpe_excess": 0.6377703368665217, "max_drawdown": -0.2449234010504281, "total_return": 0.8261732204250356, "turnover": 0.4995004995004995, "n_trades": 1}}
```
