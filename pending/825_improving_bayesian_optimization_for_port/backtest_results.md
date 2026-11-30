# backtest_results — 825_improving_bayesian_optimization_for_port

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C397；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/825_improving_bayesian_optimization_for_port && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 03:57:22 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/825_improving_bayesian_optimization_for_port/logs/run_20261128_035722.log
- 日志 sha256：4ee91e7c4172af2281fdbada11e113947a62b92006b2dca4cb8d3980544a4b71
- 全样本 n_trades：808
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T02:53:27+00:00
RAW_SNAPSHOT_TIMESTAMPS: {"SPY": "2026-11-28T02:53:25+00:00", "EFA": "2026-11-28T02:53:25+00:00", "EEM": "2026-11-28T02:53:26+00:00", "IEF": "2026-11-28T02:53:26+00:00", "TLT": "2026-11-28T02:53:26+00:00", "GLD": "2026-11-28T02:53:26+00:00", "VNQ": "2026-11-28T02:53:26+00:00", "BIL": "2026-11-28T02:53:27+00:00"}
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC and explicit distributions
IS_SELECTED_PARAMETERS: {"fast_days": 105, "slow_days": 168, "covariance_shrinkage": 0.25, "risk_aversion": 4.0}
ROBUSTNESS (IS only)
{"changes": {"fast_days": 105}, "cagr": 0.06852387272046578, "ann_vol": 0.10838446375356992, "sharpe": 0.6658008603347875, "sharpe_excess": 0.6588024147446796, "max_drawdown": -0.18090937771401516, "total_return": 0.8143263009641362, "turnover": 5.438115976923288, "n_trades": 464}
{"changes": {"fast_days": 147}, "cagr": 0.05855852826386543, "ann_vol": 0.10695613696549662, "sharpe": 0.5856504904813183, "sharpe_excess": 0.5785396591244908, "max_drawdown": -0.19227182953993094, "total_return": 0.6677834267907892, "turnover": 4.853738817929502, "n_trades": 449}
{"changes": {"risk_aversion": 3.0}, "cagr": 0.07100736783928374, "ann_vol": 0.11040034447627435, "sharpe": 0.6767010428013503, "sharpe_excess": 0.6696388215494568, "max_drawdown": -0.17912405387504726, "total_return": 0.8525820613748316, "turnover": 4.879051390710527, "n_trades": 438}
{"changes": {"risk_aversion": 5.0}, "cagr": 0.07212158920687739, "ann_vol": 0.10409366854483128, "sharpe": 0.7211908811512046, "sharpe_excess": 0.7137444537416325, "max_drawdown": -0.17951567281976888, "total_return": 0.8699772582756298, "turnover": 4.566620444076666, "n_trades": 459}
{"cost_bps": 4.0, "slippage_bps": 6.0, "cagr": 0.06878042321030686, "ann_vol": 0.1072823271601683, "sharpe": 0.673796898546787, "sharpe_excess": 0.6665678441792557, "max_drawdown": -0.18711068795185293, "total_return": 0.8182454175773022, "turnover": 4.716509694749216, "n_trades": 450}
PARAM_COMBOS_TRIED: 41
IS: {"cagr": 0.07131111789313116, "ann_vol": 0.10725029090529094, "sharpe": 0.6960223452176145, "sharpe_excess": 0.6887723430887769, "max_drawdown": -0.1816476097566473, "total_return": 0.8573098823382657, "turnover": 4.718839517252182, "n_trades": 450}
BENCHMARK SPY IS: {"cagr": 0.15085075149604532, "ann_vol": 0.1636334099597501, "sharpe": 0.9407503890272237, "sharpe_excess": 0.9350319520717604, "max_drawdown": -0.27131700309354956, "total_return": 2.5354494660842857, "turnover": 0.1307622005761818, "n_trades": 36}
OOS: {"cagr": 0.09182928590312933, "ann_vol": 0.10219098598330027, "sharpe": 0.911008868005842, "sharpe_excess": 0.6737046009472738, "max_drawdown": -0.15246956500162856, "total_return": 1.015955189603254, "turnover": 4.56619251682752, "n_trades": 358}
BENCHMARK SPY OOS: {"cagr": 0.1420271659070409, "ann_vol": 0.19418491629701196, "sharpe": 0.7814316304771642, "sharpe_excess": 0.6562509955438474, "max_drawdown": -0.3368918857462413, "total_return": 1.8858058176831816, "turnover": 0.015475922500425817, "n_trades": 32}
FULL: {"cagr": 0.08091232301043427, "ann_vol": 0.10489070516526523, "sharpe": 0.7943966068718565, "sharpe_excess": 0.681743084036471, "max_drawdown": -0.1816476097566473, "total_return": 2.7442534960012743, "turnover": 4.647049732908404, "n_trades": 808}
BENCHMARK SPY FULL: {"cagr": 0.14669256539027375, "ann_vol": 0.17863241558290946, "sharpe": 0.855978103514455, "sharpe_excess": 0.7893137295487852, "max_drawdown": -0.33689188574624174, "total_return": 9.202620637350872, "turnover": 0.07654313948863611, "n_trades": 68}
RESULTS_JSON: {"strategy": "825_ improving_bayesian_optimization_for_port", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.07131111789313116, "ann_vol": 0.10725029090529094, "sharpe": 0.6960223452176145, "sharpe_excess": 0.6887723430887769, "max_drawdown": -0.1816476097566473, "total_return": 0.8573098823382657, "turnover": 4.718839517252182, "n_trades": 450}, "oos": {"cagr": 0.09182928590312933, "ann_vol": 0.10219098598330027, "sharpe": 0.911008868005842, "sharpe_excess": 0.6737046009472738, "max_drawdown": -0.15246956500162856, "total_return": 1.015955189603254, "turnover": 4.56619251682752, "n_trades": 358}, "full": {"cagr": 0.08091232301043427, "ann_vol": 0.10489070516526523, "sharpe": 0.7943966068718565, "sharpe_excess": 0.681743084036471, "max_drawdown": -0.1816476097566473, "total_return": 2.7442534960012743, "turnover": 4.647049732908404, "n_trades": 808}, "benchmark": {"ticker": "SPY", "cagr": 0.14669256539027375, "ann_vol": 0.17863241558290946, "sharpe": 0.855978103514455, "sharpe_excess": 0.7893137295487852, "max_drawdown": -0.33689188574624174, "total_return": 9.202620637350872, "turnover": 0.07654313948863611, "n_trades": 68}}
```
