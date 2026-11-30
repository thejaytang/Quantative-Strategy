# backtest_results — 1115_hedging_forecast_combinations_with_an_ap

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C575；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1115_hedging_forecast_combinations_with_an_ap && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:22:05 CET；耗时：45s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1115_hedging_forecast_combinations_with_an_ap/logs/run_20261129_152205.log
- 日志 sha256：035cfb58800a5130d6e3f08cdd75218504345487c7d8cea39bc01490525f42f3
- 全样本 n_trades：649
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:17:56+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, explicit ex-date opening reinvestment
ROBUSTNESS (IS only)
  gross_exposure_limit=1.5: {"cagr": 0.07399969779230808, "ann_vol": 0.14095299499936922, "sharpe": 0.5771011295114806, "sharpe_excess": 0.5255616131921806, "max_drawdown": -0.2570621047147177, "total_return": 0.5338358711281683, "turnover": 12.06401257369698, "n_trades": 322}
  gross_exposure_limit=2.5: {"cagr": 0.07399969779230808, "ann_vol": 0.14095299499936922, "sharpe": 0.5771011295114806, "sharpe_excess": 0.5255616131921806, "max_drawdown": -0.2570621047147177, "total_return": 0.5338358711281683, "turnover": 12.06401257369698, "n_trades": 322}
  equal_forecast_weights: {"cagr": 0.07582161042626923, "ann_vol": 0.13942990443026348, "sharpe": 0.5940090419306354, "sharpe_excess": 0.5419644342575356, "max_drawdown": -0.25587586212031, "total_return": 0.5494932060037405, "turnover": 11.737998081795878, "n_trades": 319}
  higher_fee_and_slippage: {"cagr": 0.06497035780957727, "ann_vol": 0.1410044035138432, "sharpe": 0.5170523323445265, "sharpe_excess": 0.46556086685815123, "max_drawdown": -0.2577762384474589, "total_return": 0.45816998603983605, "turnover": 12.054950751581194, "n_trades": 322}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: IS predictions, mature errors and fills match with OOS bars removed
IS: {"cagr": 0.07399969779230808, "ann_vol": 0.14095299499936922, "sharpe": 0.5771011295114806, "sharpe_excess": 0.5255616131921806, "max_drawdown": -0.2570621047147177, "total_return": 0.5338358711281683, "turnover": 12.06401257369698, "n_trades": 322}
OOS: {"cagr": 0.06358813449218093, "ann_vol": 0.22838868888942343, "sharpe": 0.38484855028429427, "sharpe_excess": 0.2703022157109585, "max_drawdown": -0.45181706966682955, "total_return": 0.44615860459629486, "turnover": 12.525243922626366, "n_trades": 327}
FULL: {"cagr": 0.06878468796345727, "ann_vol": 0.189715501444092, "sharpe": 0.4460227180163663, "sharpe_excess": 0.3579747365572471, "max_drawdown": -0.4807917363152643, "total_return": 1.218169943070441, "turnover": 12.294475421339628, "n_trades": 649}
BENCHMARK SPY: {"cagr": 0.1348083259347439, "ann_vol": 0.17335014914225733, "sharpe": 0.8165974841833641, "sharpe_excess": 0.7201837899453197, "max_drawdown": -0.3372273754869102, "total_return": 3.547392938516566, "turnover": 0.08344059754593257, "n_trades": 1}
RESULTS_JSON: {"strategy": "1115_hedging_forecast_combinations_with_an_ap", "data_range": ["2014-01-02", "2025-12-31"], "is": {"cagr": 0.07399969779230808, "ann_vol": 0.14095299499936922, "sharpe": 0.5771011295114806, "sharpe_excess": 0.5255616131921806, "max_drawdown": -0.2570621047147177, "total_return": 0.5338358711281683, "turnover": 12.06401257369698, "n_trades": 322}, "oos": {"cagr": 0.06358813449218093, "ann_vol": 0.22838868888942343, "sharpe": 0.38484855028429427, "sharpe_excess": 0.2703022157109585, "max_drawdown": -0.45181706966682955, "total_return": 0.44615860459629486, "turnover": 12.525243922626366, "n_trades": 327}, "full": {"cagr": 0.06878468796345727, "ann_vol": 0.189715501444092, "sharpe": 0.4460227180163663, "sharpe_excess": 0.3579747365572471, "max_drawdown": -0.4807917363152643, "total_return": 1.218169943070441, "turnover": 12.294475421339628, "n_trades": 649}, "benchmark": {"cagr": 0.1348083259347439, "ann_vol": 0.17335014914225733, "sharpe": 0.8165974841833641, "sharpe_excess": 0.7201837899453197, "max_drawdown": -0.3372273754869102, "total_return": 3.547392938516566, "turnover": 0.08344059754593257, "n_trades": 1}}
```
