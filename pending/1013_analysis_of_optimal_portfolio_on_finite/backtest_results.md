# backtest_results — 1013_analysis_of_optimal_portfolio_on_finite

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C433；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1013_analysis_of_optimal_portfolio_on_finite && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:52:53 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1013_analysis_of_optimal_portfolio_on_finite/logs/run_20261129_005253.log
- 日志 sha256：e2c1e1cedbe74828bbce20800cf2e58158f714f321f153d4dc53598449ef3df8
- 全样本 n_trades：353
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:48:46.313902+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (yfinance auto_adjust=False); cash distributions on ex-date for signals and as receivables for simulation
ROBUSTNESS (IS only)
covariance_45: {"cagr": 0.07637363212713044, "ann_vol": 0.15456480695912675, "sharpe": 0.5537710954235641, "sharpe_excess": 0.5488681801520607, "max_drawdown": -0.26184383360818075, "total_return": 0.9377017901004512, "turnover": 7.447515355870545, "n_trades": 187}
covariance_75: {"cagr": 0.09115982335109374, "ann_vol": 0.15275724589152154, "sharpe": 0.6478607571918273, "sharpe_excess": 0.6429085827011897, "max_drawdown": -0.2759614817720405, "total_return": 1.1905050031595548, "turnover": 7.745229730639468, "n_trades": 194}
zero_horizon: {"cagr": 0.08752706033792146, "ann_vol": 0.15424162620487, "sharpe": 0.6214762579519976, "sharpe_excess": 0.6165422522261935, "max_drawdown": -0.2750395241355259, "total_return": 1.1258217113922457, "turnover": 7.693846097424419, "n_trades": 194}
double_cost: {"cagr": 0.08323328590657675, "ann_vol": 0.15430424216659683, "sharpe": 0.5956413012416614, "sharpe_excess": 0.5907105188263689, "max_drawdown": -0.27884293434304885, "total_return": 1.0515618426571551, "turnover": 7.681670690088806, "n_trades": 192}
IS: {"cagr": 0.08824664613798694, "ann_vol": 0.15427475353333717, "sharpe": 0.6256645717476376, "sharpe_excess": 0.6207293509601862, "max_drawdown": -0.2735871580523592, "total_return": 1.1384977922088702, "turnover": 7.6861336629239, "n_trades": 192}
BENCHMARK IS: {"cagr": 0.140560076962577, "ann_vol": 0.2001569294365348, "sharpe": 0.7573535432087652, "sharpe_excess": 0.7530361279256159, "max_drawdown": -0.33685976227093395, "total_return": 2.261245665856632, "turnover": 0.3447980232178599, "n_trades": 432}
OOS: {"cagr": 0.12859509147985815, "ann_vol": 0.23123131424873225, "sharpe": 0.6395026118000113, "sharpe_excess": 0.5342953293412601, "max_drawdown": -0.31149916435900815, "total_return": 1.62580718878296, "turnover": 6.873909642102277, "n_trades": 161}
BENCHMARK OOS: {"cagr": 0.13514667358298738, "ann_vol": 0.22242595928882244, "sharpe": 0.6818699172199234, "sharpe_excess": 0.5725762439241868, "max_drawdown": -0.431388277951416, "total_return": 1.7499420722171863, "turnover": 0.31587364521696387, "n_trades": 384}
FULL: {"cagr": 0.10703959795922002, "ann_vol": 0.19428468290582845, "sharpe": 0.6211171372252281, "sharpe_excess": 0.5601619546954402, "max_drawdown": -0.3114991643590077, "total_return": 4.6152828759785045, "turnover": 7.304145237790064, "n_trades": 353}
BENCHMARK FULL: {"cagr": 0.13801094877919495, "ann_vol": 0.21089811785023233, "sharpe": 0.718950501094918, "sharpe_excess": 0.6626071635659327, "max_drawdown": -0.431388277951416, "total_return": 7.968236664375077, "turnover": 0.33119490718422984, "n_trades": 816}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1013_ analysis_of_optimal_portfolio_on_finite", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.08824664613798694, "ann_vol": 0.15427475353333717, "sharpe": 0.6256645717476376, "sharpe_excess": 0.6207293509601862, "max_drawdown": -0.2735871580523592, "total_return": 1.1384977922088702, "turnover": 7.6861336629239, "n_trades": 192}, "oos": {"cagr": 0.12859509147985815, "ann_vol": 0.23123131424873225, "sharpe": 0.6395026118000113, "sharpe_excess": 0.5342953293412601, "max_drawdown": -0.31149916435900815, "total_return": 1.62580718878296, "turnover": 6.873909642102277, "n_trades": 161}, "full": {"cagr": 0.10703959795922002, "ann_vol": 0.19428468290582845, "sharpe": 0.6211171372252281, "sharpe_excess": 0.5601619546954402, "max_drawdown": -0.3114991643590077, "total_return": 4.6152828759785045, "turnover": 7.304145237790064, "n_trades": 353}, "benchmark": {"name": "Equal-weight sector ETFs, monthly", "is": {"cagr": 0.140560076962577, "ann_vol": 0.2001569294365348, "sharpe": 0.7573535432087652, "sharpe_excess": 0.7530361279256159, "max_drawdown": -0.33685976227093395, "total_return": 2.261245665856632, "turnover": 0.3447980232178599, "n_trades": 432}, "oos": {"cagr": 0.13514667358298738, "ann_vol": 0.22242595928882244, "sharpe": 0.6818699172199234, "sharpe_excess": 0.5725762439241868, "max_drawdown": -0.431388277951416, "total_return": 1.7499420722171863, "turnover": 0.31587364521696387, "n_trades": 384}, "full": {"cagr": 0.13801094877919495, "ann_vol": 0.21089811785023233, "sharpe": 0.718950501094918, "sharpe_excess": 0.6626071635659327, "max_drawdown": -0.431388277951416, "total_return": 7.968236664375077, "turnover": 0.33119490718422984, "n_trades": 816}}}
```
