# backtest_results — 642_fr_lux_friction_aware_regime_conditioned

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C224；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/642_fr_lux_friction_aware_regime_conditioned && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:56:42 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/642_fr_lux_friction_aware_regime_conditioned/logs/run_20261127_185642.log
- 日志 sha256：8cf35199c3abe71e60f95dea9c266c0fad684e1c5e6b6d7e3967e82e3a4b825a
- 全样本 n_trades：543
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:55:08+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-adjusted O/C; cash distributions reinvested at ex-date open for total return
ROBUSTNESS: IS only; configurations are fixed before OOS reporting
ROBUSTNESS_DEFAULT: {"cagr": 0.06144463271065104, "ann_vol": 0.08106987826872539, "sharpe": 0.7761985801071543, "sharpe_excess": 0.7460659316282882, "max_drawdown": -0.09056839794796834, "total_return": 0.7086969296623551, "turnover": 1.5284801570118587, "n_trades": 318}
ROBUSTNESS_IS: shorter_features {"cagr": 0.05809001473968256, "ann_vol": 0.07954224689297104, "sharpe": 0.7497535669829972, "sharpe_excess": 0.7189725653393163, "max_drawdown": -0.09041537799607247, "total_return": 0.6607883725536143, "turnover": 1.883534860771874, "n_trades": 332}
ROBUSTNESS_IS: longer_features {"cagr": 0.06166517116808756, "ann_vol": 0.08211959754414556, "sharpe": 0.7698522181862173, "sharpe_excess": 0.7400905636052368, "max_drawdown": -0.09642113254854046, "total_return": 0.711889115405389, "turnover": 1.470166482924844, "n_trades": 289}
ROBUSTNESS_IS: weaker_turnover_penalty {"cagr": 0.061830884749862314, "ann_vol": 0.08144611048655095, "sharpe": 0.7774574842365425, "sharpe_excess": 0.7474689634276769, "max_drawdown": -0.09028260552817224, "total_return": 0.7142912242139126, "turnover": 1.6590832880471065, "n_trades": 343}
ROBUSTNESS_IS: stronger_turnover_penalty {"cagr": 0.060883453712103464, "ann_vol": 0.08068331312637698, "sharpe": 0.7729733989345907, "sharpe_excess": 0.7426942574781928, "max_drawdown": -0.09062917349167998, "total_return": 0.7005979830973688, "turnover": 1.4099433474641303, "n_trades": 304}
ROBUSTNESS_IS: higher_costs {"cagr": 0.058731473322677585, "ann_vol": 0.07971840071991625, "sharpe": 0.7558793463238302, "sharpe_excess": 0.7252471583873641, "max_drawdown": -0.09119247161979949, "total_return": 0.6698558702501538, "turnover": 1.0798609018823941, "n_trades": 255}
ROBUSTNESS_IS: constant_target {"cagr": 0.06396546704650219, "ann_vol": 0.08565708366432419, "sharpe": 0.7667847180133155, "sharpe_excess": 0.7380662791052992, "max_drawdown": -0.10831948129320024, "total_return": 0.7455020777682009, "turnover": 0.17202743160524103, "n_trades": 193}
PARAM_COMBOS_TRIED: 7
LOOKAHEAD_CHECK: strictly earlier signal dates; daily close/volume released before the next open; split-normalized prices and ex-date distributions; exact IS prefix match
EXECUTION: 192 scheduled opens, 56 with no fills; long-only and cash checked daily
STRATEGY_IS: {"cagr": 0.06144463271065104, "ann_vol": 0.08106987826872539, "sharpe": 0.7761985801071543, "sharpe_excess": 0.7460659316282882, "max_drawdown": -0.09056839794796834, "total_return": 0.7086969296623551, "turnover": 1.5284801570118587, "n_trades": 318}
BENCHMARK_IS: {"cagr": 0.055914452967368966, "ann_vol": 0.08440240284639039, "sharpe": 0.6868957846203939, "sharpe_excess": 0.6578489103335384, "max_drawdown": -0.1016740932549699, "total_return": 0.6303601447245708, "turnover": 0.38169086242760336, "n_trades": 648}
STRATEGY_OOS: {"cagr": 0.09099740071455975, "ann_vol": 0.08865132446653796, "sharpe": 1.0269881397768779, "sharpe_excess": 0.7420538099068521, "max_drawdown": -0.17509904258051512, "total_return": 0.837238910951446, "turnover": 1.2177720956039637, "n_trades": 225}
BENCHMARK_OOS: {"cagr": 0.10609054538407237, "ann_vol": 0.10627391800752488, "sharpe": 1.002197944933854, "sharpe_excess": 0.7642417767339337, "max_drawdown": -0.1856632200663586, "total_return": 1.0222724736690973, "turnover": 0.3067713983501364, "n_trades": 504}
STRATEGY_FULL: {"cagr": 0.07427050147086889, "ann_vol": 0.08446341914193611, "sharpe": 0.8906133890489205, "sharpe_excess": 0.7436101277341273, "max_drawdown": -0.17509904258051545, "total_return": 2.1392844861989175, "turnover": 1.3925839870123817, "n_trades": 543}
BENCHMARK_FULL: {"cagr": 0.07757394132361117, "ann_vol": 0.09459246933341398, "sharpe": 0.8373003503063418, "sharpe_excess": 0.705879481513635, "max_drawdown": -0.1856632200663586, "total_return": 2.2970324428436903, "turnover": 0.34892290597224995, "n_trades": 1152}
RESULTS_JSON: {"strategy": "642_fr_lux_friction_aware_regime_conditioned", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.06144463271065104, "ann_vol": 0.08106987826872539, "sharpe": 0.7761985801071543, "sharpe_excess": 0.7460659316282882, "max_drawdown": -0.09056839794796834, "total_return": 0.7086969296623551, "turnover": 1.5284801570118587, "n_trades": 318}, "oos": {"cagr": 0.09099740071455975, "ann_vol": 0.08865132446653796, "sharpe": 1.0269881397768779, "sharpe_excess": 0.7420538099068521, "max_drawdown": -0.17509904258051512, "total_return": 0.837238910951446, "turnover": 1.2177720956039637, "n_trades": 225}, "full": {"cagr": 0.07427050147086889, "ann_vol": 0.08446341914193611, "sharpe": 0.8906133890489205, "sharpe_excess": 0.7436101277341273, "max_drawdown": -0.17509904258051545, "total_return": 2.1392844861989175, "turnover": 1.3925839870123817, "n_trades": 543}, "benchmark": {"name": "Monthly equal-weight: SPY/IWM/EFA/IEF/GLD/BIL", "is": {"cagr": 0.055914452967368966, "ann_vol": 0.08440240284639039, "sharpe": 0.6868957846203939, "sharpe_excess": 0.6578489103335384, "max_drawdown": -0.1016740932549699, "total_return": 0.6303601447245708, "turnover": 0.38169086242760336, "n_trades": 648}, "oos": {"cagr": 0.10609054538407237, "ann_vol": 0.10627391800752488, "sharpe": 1.002197944933854, "sharpe_excess": 0.7642417767339337, "max_drawdown": -0.1856632200663586, "total_return": 1.0222724736690973, "turnover": 0.3067713983501364, "n_trades": 504}, "full": {"cagr": 0.07757394132361117, "ann_vol": 0.09459246933341398, "sharpe": 0.8373003503063418, "sharpe_excess": 0.705879481513635, "max_drawdown": -0.1856632200663586, "total_return": 2.2970324428436903, "turnover": 0.34892290597224995, "n_trades": 1152}}}
```
