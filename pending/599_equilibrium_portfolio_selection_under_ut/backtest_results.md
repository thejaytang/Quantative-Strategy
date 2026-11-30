# backtest_results — 599_equilibrium_portfolio_selection_under_ut

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C196；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/599_equilibrium_portfolio_selection_under_ut && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:28:53 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/599_equilibrium_portfolio_selection_under_ut/logs/run_20261127_182853.log
- 日志 sha256：8447f1972a02d25c40c1a22cf608d0fc502804c913195a319d1058bc9dbf80ed
- 全样本 n_trades：697
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:26:44+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust split- and dividend-adjusted OHLC total-return basis
ROBUSTNESS_IS_gamma_0.05: {"cagr": 0.05543895466906834, "ann_vol": 0.09778963982471935, "sharpe": 0.6007848568732609, "sharpe_excess": 0.5953829437339861, "max_drawdown": -0.18198313687019874, "total_return": 0.5388135033305237, "turnover": 6.659828177445722, "n_trades": 357}
ROBUSTNESS_IS_gamma_0.20: {"cagr": 0.055244116750424954, "ann_vol": 0.09768397767973266, "sharpe": 0.5994386741301613, "sharpe_excess": 0.5940293683111812, "max_drawdown": -0.1817398381494555, "total_return": 0.5365457831134921, "turnover": 6.660027286303359, "n_trades": 357}
ROBUSTNESS_IS_history_100: {"cagr": 0.04534415150291826, "ann_vol": 0.10229476646990156, "sharpe": 0.4847266840141291, "sharpe_excess": 0.4796131828017066, "max_drawdown": -0.17834029763860448, "total_return": 0.4250991236205648, "turnover": 7.412255048301438, "n_trades": 366}
ROBUSTNESS_IS_history_140: {"cagr": 0.04689690047579931, "ann_vol": 0.09425172623226587, "sharpe": 0.5334896254770704, "sharpe_excess": 0.5280622028357919, "max_drawdown": -0.15216841941729686, "total_return": 0.442096625650066, "turnover": 5.976056504849549, "n_trades": 355}
ROBUSTNESS_IS_double_friction: {"cagr": 0.0518624155652363, "ann_vol": 0.0977351194670002, "sharpe": 0.5663281198497812, "sharpe_excess": 0.5609453509104375, "max_drawdown": -0.18494264393979332, "total_return": 0.49764914827635187, "turnover": 6.6588250805753715, "n_trades": 357}
IS: {"cagr": 0.05537217371500103, "ann_vol": 0.09775200136301948, "sharpe": 0.6003311166828735, "sharpe_excess": 0.5949265513045398, "max_drawdown": -0.18189864862802907, "total_return": 0.538035909670969, "turnover": 6.659994620123811, "n_trades": 357}
BENCHMARK_IS: {"cagr": 0.1360505577797897, "ann_vol": 0.14625005330218732, "sharpe": 0.945659613787284, "sharpe_excess": 0.9414727492644955, "max_drawdown": -0.18605474761493346, "total_return": 1.7702679535193586, "turnover": 0.12512372725708681, "n_trades": 1}
OOS: {"cagr": 0.0848699850854564, "ann_vol": 0.12386400689270513, "sharpe": 0.7202016585699771, "sharpe_excess": 0.5239793444929924, "max_drawdown": -0.2934529178357229, "total_return": 0.9156652098045999, "turnover": 6.092994783630057, "n_trades": 340}
BENCHMARK_OOS: {"cagr": 0.14249977026641525, "ann_vol": 0.19456064929091607, "sharpe": 0.7824200691344192, "sharpe_excess": 0.6574567203854412, "max_drawdown": -0.33717280281106543, "total_return": 1.8953497475152306, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.07001210622645093, "ann_vol": 0.11155834635770953, "sharpe": 0.6627718384249961, "sharpe_excess": 0.5515673804798051, "max_drawdown": -0.2934529178357226, "total_return": 1.9463618835868282, "turnover": 6.376635606408866, "n_trades": 697}
BENCHMARK_FULL: {"cagr": 0.1392689978649002, "ann_vol": 0.17207614276678035, "sharpe": 0.8441728171988238, "sharpe_excess": 0.7718728170821396, "max_drawdown": -0.33717280281106543, "total_return": 7.020894619771768, "turnover": 0.06259295799416395, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "599_equilibrium_portfolio_selection_under_ut", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.05537217371500103, "ann_vol": 0.09775200136301948, "sharpe": 0.6003311166828735, "sharpe_excess": 0.5949265513045398, "max_drawdown": -0.18189864862802907, "total_return": 0.538035909670969, "turnover": 6.659994620123811, "n_trades": 357}, "oos": {"cagr": 0.0848699850854564, "ann_vol": 0.12386400689270513, "sharpe": 0.7202016585699771, "sharpe_excess": 0.5239793444929924, "max_drawdown": -0.2934529178357229, "total_return": 0.9156652098045999, "turnover": 6.092994783630057, "n_trades": 340}, "full": {"cagr": 0.07001210622645093, "ann_vol": 0.11155834635770953, "sharpe": 0.6627718384249961, "sharpe_excess": 0.5515673804798051, "max_drawdown": -0.2934529178357226, "total_return": 1.9463618835868282, "turnover": 6.376635606408866, "n_trades": 697}, "benchmark": {"name": "SPY_buy_and_hold", "is": {"cagr": 0.1360505577797897, "ann_vol": 0.14625005330218732, "sharpe": 0.945659613787284, "sharpe_excess": 0.9414727492644955, "max_drawdown": -0.18605474761493346, "total_return": 1.7702679535193586, "turnover": 0.12512372725708681, "n_trades": 1}, "oos": {"cagr": 0.14249977026641525, "ann_vol": 0.19456064929091607, "sharpe": 0.7824200691344192, "sharpe_excess": 0.6574567203854412, "max_drawdown": -0.33717280281106543, "total_return": 1.8953497475152306, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1392689978649002, "ann_vol": 0.17207614276678035, "sharpe": 0.8441728171988238, "sharpe_excess": 0.7718728170821396, "max_drawdown": -0.33717280281106543, "total_return": 7.020894619771768, "turnover": 0.06259295799416395, "n_trades": 1}}}
```
