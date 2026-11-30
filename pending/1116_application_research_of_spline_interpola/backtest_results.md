# backtest_results — 1116_application_research_of_spline_interpola

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C576；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1116_application_research_of_spline_interpola && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:26:11 CET；耗时：147s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1116_application_research_of_spline_interpola/logs/run_20261129_152611.log
- 日志 sha256：8fc612f56c5cab8b2a304c47552949d5aaa793518974c991019a5ddacb415205
- 全样本 n_trades：354
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:20:11+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-adjusted daily OHLC; forward total return with cash distributions reinvested at the ex-date open
FIT_DIAGNOSTICS IS: {"origins": 678, "open_failures": 0, "close_failures": 0, "both_failed": 0}
ROBUSTNESS (IS ONLY)
spline_lambda=0.5 | {"cagr": 0.00156336569454818, "ann_vol": 0.0991672492554261, "sharpe": 0.0655952891183761, "sharpe_excess": -0.01743394166569715, "max_drawdown": -0.26987728517982235, "total_return": 0.020477535616909126, "turnover": 17.95145675842329, "n_trades": 233} | fits={"origins": 678, "open_failures": 0, "close_failures": 0, "both_failed": 0}
spline_lambda=2 | {"cagr": 0.008747421195721916, "ann_vol": 0.10754058203810601, "sharpe": 0.13504092035735651, "sharpe_excess": 0.05842086249155963, "max_drawdown": -0.2620937542841071, "total_return": 0.11964831085744132, "turnover": 25.19368313444482, "n_trades": 327} | fits={"origins": 678, "open_failures": 0, "close_failures": 0, "both_failed": 0}
spline_lambda=0 | {"cagr": 0.002522775698048152, "ann_vol": 0.0993310428061092, "sharpe": 0.07559600943582773, "sharpe_excess": -0.007308632104256452, "max_drawdown": -0.3463966757851382, "total_return": 0.03323514205320821, "turnover": 16.795801595454176, "n_trades": 218} | fits={"origins": 678, "open_failures": 2, "close_failures": 1, "both_failed": 0}
slippage_bps=8 | {"cagr": 0.013457218357946221, "ann_vol": 0.08952223225403566, "sharpe": 0.19432630506750467, "sharpe_excess": 0.1022502513853688, "max_drawdown": -0.24329936829065957, "total_return": 0.18941179127221486, "turnover": 17.330748593422584, "n_trades": 225}
PARAM_COMBOS_TRIED: 5
FIT_DIAGNOSTICS OOS: {"origins": 105, "open_failures": 0, "close_failures": 0, "both_failed": 0}
IS: {"cagr": 0.029497916870915075, "ann_vol": 0.09917274196453325, "sharpe": 0.342975363434136, "sharpe_excess": 0.2597048895138153, "max_drawdown": -0.2931382626565492, "total_return": 0.4582451206236309, "turnover": 22.420064522351463, "n_trades": 291}
OOS: {"cagr": -0.012328546835852383, "ann_vol": 0.08605712905772232, "sharpe": -0.101035668937214, "sharpe_excess": -0.6340935007387853, "max_drawdown": -0.14219863200941507, "total_return": -0.024409054735486935, "turnover": 31.617720087195984, "n_trades": 63}
FULL: {"cagr": 0.023830822401744722, "ann_vol": 0.0975228133810108, "sharpe": 0.29049498987709693, "sharpe_excess": 0.15465658865846663, "max_drawdown": -0.2931382626565492, "total_return": 0.4226507356565694, "turnover": 23.64414275500045, "n_trades": 354}
BENCHMARK (SPY buy and hold): {"cagr": 0.13915728033692076, "ann_vol": 0.17164127838879617, "sharpe": 0.8453138036487593, "sharpe_excess": 0.767921842477212, "max_drawdown": -0.3372273754869102, "total_return": 6.030060191461992, "turnover": 0.06677466804443936, "n_trades": 1}
RESULTS_JSON: {"strategy": "1116_ application_research_of_spline_interpola", "data_range": ["2011-01-03", "2025-12-31"], "is": {"cagr": 0.029497916870915075, "ann_vol": 0.09917274196453325, "sharpe": 0.342975363434136, "sharpe_excess": 0.2597048895138153, "max_drawdown": -0.2931382626565492, "total_return": 0.4582451206236309, "turnover": 22.420064522351463, "n_trades": 291}, "oos": {"cagr": -0.012328546835852383, "ann_vol": 0.08605712905772232, "sharpe": -0.101035668937214, "sharpe_excess": -0.6340935007387853, "max_drawdown": -0.14219863200941507, "total_return": -0.024409054735486935, "turnover": 31.617720087195984, "n_trades": 63}, "full": {"cagr": 0.023830822401744722, "ann_vol": 0.0975228133810108, "sharpe": 0.29049498987709693, "sharpe_excess": 0.15465658865846663, "max_drawdown": -0.2931382626565492, "total_return": 0.4226507356565694, "turnover": 23.64414275500045, "n_trades": 354}, "benchmark": {"cagr": 0.13915728033692076, "ann_vol": 0.17164127838879617, "sharpe": 0.8453138036487593, "sharpe_excess": 0.767921842477212, "max_drawdown": -0.3372273754869102, "total_return": 6.030060191461992, "turnover": 0.06677466804443936, "n_trades": 1}}
```
