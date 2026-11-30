# backtest_results — 601_principal_component_error_in_high_dimens

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C198；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/601_principal_component_error_in_high_dimens && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:31:52 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/601_principal_component_error_in_high_dimens/logs/run_20261127_183152.log
- 日志 sha256：8f6fdc1c79ef215fc1d00f294999c6d98d4d2de23edd9c3e629b37b51abad1de
- 全样本 n_trades：2639
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:27:00+00:00
DATA_SHA256: b77f8e93f431f5d80f4e5bcc9d1fbc17c1941c305c40cf72ed959c537a0f352b
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC, forward-chained total return using yfinance ex-date cash distributions
ROBUSTNESS (IS only, predeclared settings)
  lookback_18: {"cagr": 0.10608630630664817, "ann_vol": 0.21829679706605656, "sharpe": 0.5722459111884046, "sharpe_excess": 0.5288613027998026, "max_drawdown": -0.428190049510878, "total_return": 0.6548983096195042, "turnover": 8.614654290108305, "n_trades": 1515}
  lookback_25: {"cagr": 0.09738096809836172, "ann_vol": 0.21893434141109683, "sharpe": 0.5350595811529559, "sharpe_excess": 0.49180339710452475, "max_drawdown": -0.43384133426197524, "total_return": 0.5908417175916518, "turnover": 7.3520749274328026, "n_trades": 1467}
  two_factors: {"cagr": 0.09554307157534891, "ann_vol": 0.21748852225127172, "sharpe": 0.5294927187090276, "sharpe_excess": 0.4859596688641624, "max_drawdown": -0.4388205808165133, "total_return": 0.5775750294385609, "turnover": 8.058877010165462, "n_trades": 1519}
  four_factors: {"cagr": 0.09954309356859437, "ann_vol": 0.21788494736526334, "sharpe": 0.5456489871841078, "sharpe_excess": 0.502179790959605, "max_drawdown": -0.43942180873354564, "total_return": 0.6065629024829264, "turnover": 8.277039289194953, "n_trades": 1511}
  without_error_floor: {"cagr": 0.10043902444079156, "ann_vol": 0.21922583260981085, "sharpe": 0.547396478248928, "sharpe_excess": 0.5041884471243827, "max_drawdown": -0.4409420380490876, "total_return": 0.6131136703903057, "turnover": 8.463643642119337, "n_trades": 1455}
  double_execution_bps: {"cagr": 0.09170628680202375, "ann_vol": 0.2183842982905638, "sharpe": 0.5121578826916887, "sharpe_excess": 0.4687919545637593, "max_drawdown": -0.44701425262324646, "total_return": 0.5501646995116412, "turnover": 8.091909162856023, "n_trades": 1503}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.10058207176487421, "ann_vol": 0.21841503649816987, "sharpe": 0.5491999810499117, "sharpe_excess": 0.5058342967815875, "max_drawdown": -0.4400871334186919, "total_return": 0.6141615628436945, "turnover": 8.094998681902688, "n_trades": 1503}
IS BENCHMARK: {"cagr": 0.1325777531725869, "ann_vol": 0.21745140259318882, "sharpe": 0.6823173404502747, "sharpe_excess": 0.6387749190989472, "max_drawdown": -0.40993793031220305, "total_return": 0.8626256433985982, "turnover": 0.5924525851207575, "n_trades": 1680}
OOS: {"cagr": 0.08404475862028304, "ann_vol": 0.18576015205659066, "sharpe": 0.5274274418625575, "sharpe_excess": 0.3196354285125956, "max_drawdown": -0.23062110001500014, "total_return": 0.3787752362953827, "turnover": 7.906948611368558, "n_trades": 1136}
OOS BENCHMARK: {"cagr": 0.08509583193606285, "ann_vol": 0.19311157479735902, "sharpe": 0.5194147934049665, "sharpe_excess": 0.31955751654982223, "max_drawdown": -0.21894444673598445, "total_return": 0.38410376196414786, "turnover": 0.42123840234752824, "n_trades": 1344}
FULL: {"cagr": 0.0932183089502483, "ann_vol": 0.20453717845283376, "sharpe": 0.5388163163491615, "sharpe_excess": 0.42934163687304466, "max_drawdown": -0.4400871334186919, "total_return": 1.2255659902287412, "turnover": 8.011614853102628, "n_trades": 2639}
FULL BENCHMARK: {"cagr": 0.11127252491390305, "ann_vol": 0.20697314625050314, "sharpe": 0.6138856410532975, "sharpe_excess": 0.5056973673673764, "max_drawdown": -0.40993793031220305, "total_return": 1.5780671601588732, "turnover": 0.5165340062871815, "n_trades": 3024}
RESULTS_JSON: {"strategy": "601_principal_component_error_in_high_dimens", "data_range": {"warmup_start": "2016-08-01", "start": "2017-01-03", "is_end": "2021-12-31", "oos_start": "2022-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.10058207176487421, "ann_vol": 0.21841503649816987, "sharpe": 0.5491999810499117, "sharpe_excess": 0.5058342967815875, "max_drawdown": -0.4400871334186919, "total_return": 0.6141615628436945, "turnover": 8.094998681902688, "n_trades": 1503}, "oos": {"cagr": 0.08404475862028304, "ann_vol": 0.18576015205659066, "sharpe": 0.5274274418625575, "sharpe_excess": 0.3196354285125956, "max_drawdown": -0.23062110001500014, "total_return": 0.3787752362953827, "turnover": 7.906948611368558, "n_trades": 1136}, "full": {"cagr": 0.0932183089502483, "ann_vol": 0.20453717845283376, "sharpe": 0.5388163163491615, "sharpe_excess": 0.42934163687304466, "max_drawdown": -0.4400871334186919, "total_return": 1.2255659902287412, "turnover": 8.011614853102628, "n_trades": 2639}, "benchmark": {"name": "Monthly equal-weight historical SPDR sector ETF universe", "is": {"cagr": 0.1325777531725869, "ann_vol": 0.21745140259318882, "sharpe": 0.6823173404502747, "sharpe_excess": 0.6387749190989472, "max_drawdown": -0.40993793031220305, "total_return": 0.8626256433985982, "turnover": 0.5924525851207575, "n_trades": 1680}, "oos": {"cagr": 0.08509583193606285, "ann_vol": 0.19311157479735902, "sharpe": 0.5194147934049665, "sharpe_excess": 0.31955751654982223, "max_drawdown": -0.21894444673598445, "total_return": 0.38410376196414786, "turnover": 0.42123840234752824, "n_trades": 1344}, "full": {"cagr": 0.11127252491390305, "ann_vol": 0.20697314625050314, "sharpe": 0.6138856410532975, "sharpe_excess": 0.5056973673673764, "max_drawdown": -0.40993793031220305, "total_return": 1.5780671601588732, "turnover": 0.5165340062871815, "n_trades": 3024}}}
```
