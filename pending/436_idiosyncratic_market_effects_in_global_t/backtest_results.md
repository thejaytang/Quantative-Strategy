# backtest_results — 436_idiosyncratic_market_effects_in_global_t

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=high, channel=codex-cli）；来源候选 C097；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/436_idiosyncratic_market_effects_in_global_t && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 07:30:33 CET；耗时：21s；退出码：0
- 日志路径：/workspace/investment-system/strategies/436_idiosyncratic_market_effects_in_global_t/logs/run_20261127_073033.log
- 日志 sha256：573bbac81e55010a19a5d1dfc2d6371edbdfc2be9cc5533f9ceecb4820375713
- 全样本 n_trades：51002
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T06:21:07+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return close
PARAM_COMBOS_TRIED: 1
PRICE_HISTORY: 2007-06-01 through 2026-06-30
IS: {"cagr": -0.05656823709269487, "ann_vol": 0.05557295958188049, "sharpe": -1.0199378941966162, "sharpe_excess": -1.0756355084520937, "max_drawdown": -0.350610278142627, "total_return": -0.33415234154299545, "turnover": 26.369401500344967, "n_trades": 24640}
OOS: {"cagr": 0.04143223965722598, "ann_vol": 0.07484370971892877, "sharpe": 0.5799646299283016, "sharpe_excess": 0.2333621779101585, "max_drawdown": -0.19868205935659644, "total_return": 0.35438733701360015, "turnover": 27.701804646888284, "n_trades": 26362}
FULL: {"cagr": -0.007123282299260292, "ann_vol": 0.06630341582307754, "sharpe": -0.07461881532941465, "sharpe_excess": -0.299904357251326, "max_drawdown": -0.4723158777587665, "total_return": -0.09818436300567668, "turnover": 27.058096291709518, "n_trades": 51002}
BENCHMARK IS: {"cagr": -0.003804089237083197, "ann_vol": 0.06861887530301754, "sharpe": -0.02123246352717901, "sharpe_excess": -0.06713084515285805, "max_drawdown": -0.12537980582813335, "total_return": -0.026267744484353206, "turnover": 21.74376764502848, "n_trades": 24640}
BENCHMARK OOS: {"cagr": 0.046768778550579704, "ann_vol": 0.08313424892605412, "sharpe": 0.5914945328435932, "sharpe_excess": 0.27937030064886725, "max_drawdown": -0.17250720719267643, "total_return": 0.40711403566067084, "turnover": 17.522491066794792, "n_trades": 26362}
BENCHMARK FULL: {"cagr": 0.02202334355180291, "ann_vol": 0.07647266662619862, "sharpe": 0.32316095229286873, "sharpe_excess": 0.1280628636720267, "max_drawdown": -0.17250720719267598, "total_return": 0.37015232371159024, "turnover": 19.561867069455044, "n_trades": 51002}
RESULTS_JSON: {"strategy": "436_idiosyncratic_market_effects_in_global_t", "data_range": ["2012-01-03", "2026-06-30"], "is": {"cagr": -0.05656823709269487, "ann_vol": 0.05557295958188049, "sharpe": -1.0199378941966162, "sharpe_excess": -1.0756355084520937, "max_drawdown": -0.350610278142627, "total_return": -0.33415234154299545, "turnover": 26.369401500344967, "n_trades": 24640}, "oos": {"cagr": 0.04143223965722598, "ann_vol": 0.07484370971892877, "sharpe": 0.5799646299283016, "sharpe_excess": 0.2333621779101585, "max_drawdown": -0.19868205935659644, "total_return": 0.35438733701360015, "turnover": 27.701804646888284, "n_trades": 26362}, "full": {"cagr": -0.007123282299260292, "ann_vol": 0.06630341582307754, "sharpe": -0.07461881532941465, "sharpe_excess": -0.299904357251326, "max_drawdown": -0.4723158777587665, "total_return": -0.09818436300567668, "turnover": 27.058096291709518, "n_trades": 51002}, "benchmark": {"name": "Pooled-market nonlinear momentum", "is": {"cagr": -0.003804089237083197, "ann_vol": 0.06861887530301754, "sharpe": -0.02123246352717901, "sharpe_excess": -0.06713084515285805, "max_drawdown": -0.12537980582813335, "total_return": -0.026267744484353206, "turnover": 21.74376764502848, "n_trades": 24640}, "oos": {"cagr": 0.046768778550579704, "ann_vol": 0.08313424892605412, "sharpe": 0.5914945328435932, "sharpe_excess": 0.27937030064886725, "max_drawdown": -0.17250720719267643, "total_return": 0.40711403566067084, "turnover": 17.522491066794792, "n_trades": 26362}, "full": {"cagr": 0.02202334355180291, "ann_vol": 0.07647266662619862, "sharpe": 0.32316095229286873, "sharpe_excess": 0.1280628636720267, "max_drawdown": -0.17250720719267598, "total_return": 0.37015232371159024, "turnover": 19.561867069455044, "n_trades": 51002}}}
```
