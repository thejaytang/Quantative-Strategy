# backtest_results — 1147_estimation_of_market_efficiency_process

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C608；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1147_estimation_of_market_efficiency_process && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:50:45 CET；耗时：0s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1147_estimation_of_market_efficiency_process/logs/run_20261129_155045.log
- 日志 sha256：76d93a15778910c7e502532c1520af3e6811485c4d8f28464c6090021e071d17
- 全样本 n_trades：225
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:47:06+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC, cash distributions modeled separately; BIL Adj Close
IS: {"cagr": 0.09743984327478739, "ann_vol": 0.20346472845241265, "sharpe": 0.5588321871005391, "sharpe_excess": 0.5327132015836088, "max_drawdown": -0.4972717172196147, "total_return": 2.346793551083771, "turnover": 0.10019869811345453, "n_trades": 202}
OOS: {"cagr": 0.030711383000330716, "ann_vol": 0.0736863383587215, "sharpe": 0.4473757393108563, "sharpe_excess": 0.03173513142523674, "max_drawdown": -0.1223826799567419, "total_return": 0.16258497394989835, "turnover": 0.39886978153647146, "n_trades": 23}
FULL: {"cagr": 0.07852799628653684, "ann_vol": 0.1772929006750823, "sharpe": 0.5151369327724715, "sharpe_excess": 0.4456217841564614, "max_drawdown": -0.4972717172196147, "total_return": 2.890931893402402, "turnover": 0.18296138517370758, "n_trades": 225}
BENCHMARK (SPY/DIA initially equal, buy and hold with monthly reinvestment): {"cagr": 0.10393392815809577, "ann_vol": 0.1922027865975959, "sharpe": 0.6106675878288615, "sharpe_excess": 0.5463772000628788, "max_drawdown": -0.5049780710892359, "total_return": 4.912655782484557, "turnover": 0.07539638629547694, "n_trades": 284}
ROBUSTNESS (IS only)
  beta_process_variance=5e-05 IS: {"cagr": 0.09743984327478739, "ann_vol": 0.20346472845241265, "sharpe": 0.5588321871005391, "sharpe_excess": 0.5327132015836088, "max_drawdown": -0.4972717172196147, "total_return": 2.346793551083771, "turnover": 0.10019869811345453, "n_trades": 202}
  beta_process_variance=0.0002 IS: {"cagr": 0.09772556470721083, "ann_vol": 0.18758992354476975, "sharpe": 0.5907202025444713, "sharpe_excess": 0.5620869777276719, "max_drawdown": -0.4972717172196147, "total_return": 2.3581318327171275, "turnover": 0.45551118739398594, "n_trades": 193}
  friction_multiplier=2 IS: {"cagr": 0.09738591642901451, "ann_vol": 0.20346539483735648, "sharpe": 0.5585894195789405, "sharpe_excess": 0.5324711176291351, "max_drawdown": -0.4972784745772163, "total_return": 2.3446575405123684, "turnover": 0.10015823358981492, "n_trades": 202}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1147_estimation_of_market_efficiency_process", "data_range": {"start": "2008-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.09743984327478739, "ann_vol": 0.20346472845241265, "sharpe": 0.5588321871005391, "sharpe_excess": 0.5327132015836088, "max_drawdown": -0.4972717172196147, "total_return": 2.346793551083771, "turnover": 0.10019869811345453, "n_trades": 202}, "oos": {"cagr": 0.030711383000330716, "ann_vol": 0.0736863383587215, "sharpe": 0.4473757393108563, "sharpe_excess": 0.03173513142523674, "max_drawdown": -0.1223826799567419, "total_return": 0.16258497394989835, "turnover": 0.39886978153647146, "n_trades": 23}, "full": {"cagr": 0.07852799628653684, "ann_vol": 0.1772929006750823, "sharpe": 0.5151369327724715, "sharpe_excess": 0.4456217841564614, "max_drawdown": -0.4972717172196147, "total_return": 2.890931893402402, "turnover": 0.18296138517370758, "n_trades": 225}, "benchmark": {"cagr": 0.10393392815809577, "ann_vol": 0.1922027865975959, "sharpe": 0.6106675878288615, "sharpe_excess": 0.5463772000628788, "max_drawdown": -0.5049780710892359, "total_return": 4.912655782484557, "turnover": 0.07539638629547694, "n_trades": 284}}
```
