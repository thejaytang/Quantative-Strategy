# backtest_results — 852_deep_learning_in_long_short_stock_portfo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C501；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/852_deep_learning_in_long_short_stock_portfo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:23:59 CET；耗时：15s；退出码：0
- 日志路径：/workspace/investment-system/strategies/852_deep_learning_in_long_short_stock_portfo/logs/run_20261128_042359.log
- 日志 sha256：06e098cc14e69a33b6f025b3fff52ab1fb5eb8e5c0163b7544bd0911491afe92
- 全样本 n_trades：75
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:19:54+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC (auto_adjust=False); explicit ex-date distributions
ROBUSTNESS (IS ONLY)
default: {"cagr": -0.003990911747372761, "ann_vol": 0.23887824254845927, "sharpe": 0.10050222671039993, "sharpe_excess": -0.07091170194780919, "max_drawdown": -0.1838825676123239, "total_return": -0.003959300631116935, "turnover": 16.11764623651145, "n_trades": 39}
alpha=0.003: {"cagr": 0.007834406678943306, "ann_vol": 0.23648954262311447, "sharpe": 0.149028121354533, "sharpe_excess": -0.024141190330954982, "max_drawdown": -0.1838825676123239, "total_return": 0.007771987851521001, "turnover": 17.116647235512453, "n_trades": 40}
alpha=0.03: {"cagr": -0.03265307513759563, "ann_vol": 0.20204475309186493, "sharpe": -0.06414962353041341, "sharpe_excess": -0.26662309461898137, "max_drawdown": -0.20044284397729506, "total_return": -0.032398168032073626, "turnover": 15.106125168071188, "n_trades": 38}
high_cost_and_slippage: {"cagr": -0.020006099448152126, "ann_vol": 0.23872100081170786, "sharpe": 0.03252662527505136, "sharpe_excess": -0.13896362737633644, "max_drawdown": -0.1863345750299108, "total_return": -0.01984890724437649, "turnover": 16.102496142221696, "n_trades": 39}
PARAM_COMBOS_TRIED: 4
LOOK_AHEAD_CHECK: prior-close features; later-open fills and sizing; split-normalized ratios; ex-date distributions; matured training labels; frozen OOS fit; IS-only alternatives
已回测 | 研究用途 | 待审查 | 基准 SPY | 超额夏普参考 BIL
IS: {"cagr": -0.003990911747372761, "ann_vol": 0.23887824254845927, "sharpe": 0.10050222671039993, "sharpe_excess": -0.07091170194780919, "max_drawdown": -0.1838825676123239, "total_return": -0.003959300631116935, "turnover": 16.11764623651145, "n_trades": 39}
BENCHMARK_IS: {"cagr": 0.169631643108753, "ann_vol": 0.19442730953024412, "sharpe": 0.9019021633427338, "sharpe_excess": 0.6904137138597637, "max_drawdown": -0.1872220042430749, "total_return": 0.16817803717018087, "turnover": 0.9990009990009991, "n_trades": 1}
OOS: {"cagr": -0.1458360202212754, "ann_vol": 0.2664428831385864, "sharpe": -0.45938740972685643, "sharpe_excess": -0.5955543685269565, "max_drawdown": -0.2920329913671793, "total_return": -0.13291607696907304, "turnover": 14.045008703581471, "n_trades": 36}
BENCHMARK_OOS: {"cagr": 0.08369959632863955, "ann_vol": 0.15282399136123734, "sharpe": 0.6021773634497534, "sharpe_excess": 0.3646580075088629, "max_drawdown": -0.1127328571348597, "total_return": 0.07543521513062301, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": -0.07436936052728915, "ann_vol": 0.2521767915284458, "sharpe": -0.18172618642428814, "sharpe_excess": -0.3351954960812114, "max_drawdown": -0.29203299136717875, "total_return": -0.13634912289276002, "turnover": 30.162654940092924, "n_trades": 75}
BENCHMARK_FULL: {"cagr": 0.12782482788113647, "ann_vol": 0.17565452596917358, "sharpe": 0.77201741248128, "sharpe_excess": 0.5510417881781529, "max_drawdown": -0.1872220042430749, "total_return": 0.25629979871497977, "turnover": 0.9990009990009991, "n_trades": 1}
RESULTS_JSON: {"strategy": "852_ deep_learning_in_long_short_stock_portfo", "data_range": {"start": "2025-01-02", "end": "2026-11-27"}, "is": {"cagr": -0.003990911747372761, "ann_vol": 0.23887824254845927, "sharpe": 0.10050222671039993, "sharpe_excess": -0.07091170194780919, "max_drawdown": -0.1838825676123239, "total_return": -0.003959300631116935, "turnover": 16.11764623651145, "n_trades": 39}, "oos": {"cagr": -0.1458360202212754, "ann_vol": 0.2664428831385864, "sharpe": -0.45938740972685643, "sharpe_excess": -0.5955543685269565, "max_drawdown": -0.2920329913671793, "total_return": -0.13291607696907304, "turnover": 14.045008703581471, "n_trades": 36}, "full": {"cagr": -0.07436936052728915, "ann_vol": 0.2521767915284458, "sharpe": -0.18172618642428814, "sharpe_excess": -0.3351954960812114, "max_drawdown": -0.29203299136717875, "total_return": -0.13634912289276002, "turnover": 30.162654940092924, "n_trades": 75}, "benchmark": {"cagr": 0.12782482788113647, "ann_vol": 0.17565452596917358, "sharpe": 0.77201741248128, "sharpe_excess": 0.5510417881781529, "max_drawdown": -0.1872220042430749, "total_return": 0.25629979871497977, "turnover": 0.9990009990009991, "n_trades": 1}}
```
