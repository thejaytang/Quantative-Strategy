# backtest_results — 1075_econometric_model_using_arbitrage_pricin

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C517；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1075_econometric_model_using_arbitrage_pricin && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 13:51:09 CET；耗时：1188s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1075_econometric_model_using_arbitrage_pricin/logs/run_20261129_135109.log
- 日志 sha256：a878b6c80bb1af2787cc79db0506cffc86b41c4f0d601f42b231858b602aefbd
- 全样本 n_trades：59
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T12:08:38.910145+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC
ROBUSTNESS (IS only)
  Default {"cagr": -0.09498328002327372, "ann_vol": 0.2236988694881324, "sharpe": -0.33435123245899107, "sharpe_excess": -0.3666770946479574, "max_drawdown": -0.6178145928419255, "total_return": -0.45010013654992764, "turnover": 4.670513009428545, "n_trades": 28}
  Lookback=18, quantile=0.5 {"cagr": -0.10828336082171697, "ann_vol": 0.22948673597238245, "sharpe": -0.38473928117511375, "sharpe_excess": -0.4161137271493837, "max_drawdown": -0.6113292913606572, "total_return": -0.4967819065232153, "turnover": 6.004945297836701, "n_trades": 36}
  Lookback=30, quantile=0.5 {"cagr": -0.16979158606198974, "ann_vol": 0.21048000558086552, "sharpe": -0.7784603609188562, "sharpe_excess": -0.8127459483387576, "max_drawdown": -0.7452333695987985, "total_return": -0.672082831624722, "turnover": 3.6696887931224285, "n_trades": 22}
  Lookback=24, quantile=0.45 {"cagr": -0.05104994083165215, "ann_vol": 0.2121127598199807, "sharpe": -0.14130512624094488, "sharpe_excess": -0.17540176613687455, "max_drawdown": -0.5627090621597783, "total_return": -0.26946546477526756, "turnover": 4.003296865224467, "n_trades": 24}
  Lookback=24, quantile=0.55 {"cagr": -0.13030018931773957, "ann_vol": 0.22368923840767066, "sharpe": -0.5120524307231156, "sharpe_excess": -0.544201951358577, "max_drawdown": -0.7037962832405766, "total_return": -0.5667910218907655, "turnover": 4.670513009428545, "n_trades": 28}
  Costs x2 {"cagr": -0.09920242238459875, "ann_vol": 0.22377707485097514, "sharpe": -0.35502805560243433, "sharpe_excess": -0.387341552321509, "max_drawdown": -0.6253823753169923, "total_return": -0.4652837786092542, "turnover": 4.6681818343745825, "n_trades": 28}
PARAM_COMBOS_TRIED: 6
LOOKAHEAD_CHECK: later open fills; delayed FRED and VIX; adjusted splits; IS prefix replay
IS: {"cagr": -0.09498328002327372, "ann_vol": 0.2236988694881324, "sharpe": -0.33435123245899107, "sharpe_excess": -0.3666770946479574, "max_drawdown": -0.6178145928419255, "total_return": -0.45010013654992764, "turnover": 4.670513009428545, "n_trades": 28}
OOS: {"cagr": -0.13498951596005848, "ann_vol": 0.34562135827846574, "sharpe": -0.23907389044444338, "sharpe_excess": -0.3146636839620394, "max_drawdown": -0.7872128289237772, "total_return": -0.5801173901294177, "turnover": 5.1776996167011005, "n_trades": 31}
FULL: {"cagr": -0.11519922771652547, "ann_vol": 0.2910268327188756, "sharpe": -0.270452455832518, "sharpe_excess": -0.32772975849783403, "max_drawdown": -0.8902985364844264, "total_return": -0.7691066101671071, "turnover": 4.923938259185673, "n_trades": 59}
BENCHMARK: {"cagr": -0.10961636874178782, "ann_vol": 0.3768125861531319, "sharpe": -0.11604437012791045, "sharpe_excess": -0.1603057787296969, "max_drawdown": -0.9458290912774011, "total_return": -0.751041733103813, "turnover": 0.08341556954078155, "n_trades": 1}
RESULTS_JSON: {"strategy": "1075_econometric_model_using_arbitrage_pricin", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": -0.09498328002327372, "ann_vol": 0.2236988694881324, "sharpe": -0.33435123245899107, "sharpe_excess": -0.3666770946479574, "max_drawdown": -0.6178145928419255, "total_return": -0.45010013654992764, "turnover": 4.670513009428545, "n_trades": 28}, "oos": {"cagr": -0.13498951596005848, "ann_vol": 0.34562135827846574, "sharpe": -0.23907389044444338, "sharpe_excess": -0.3146636839620394, "max_drawdown": -0.7872128289237772, "total_return": -0.5801173901294177, "turnover": 5.1776996167011005, "n_trades": 31}, "full": {"cagr": -0.11519922771652547, "ann_vol": 0.2910268327188756, "sharpe": -0.270452455832518, "sharpe_excess": -0.32772975849783403, "max_drawdown": -0.8902985364844264, "total_return": -0.7691066101671071, "turnover": 4.923938259185673, "n_trades": 59}, "benchmark": {"cagr": -0.10961636874178782, "ann_vol": 0.3768125861531319, "sharpe": -0.11604437012791045, "sharpe_excess": -0.1603057787296969, "max_drawdown": -0.9458290912774011, "total_return": -0.751041733103813, "turnover": 0.08341556954078155, "n_trades": 1}}
```
