# backtest_results — 1096_numerical_methods_for_lambda_quantiles_r

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C556；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1096_numerical_methods_for_lambda_quantiles_r && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:48:36 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1096_numerical_methods_for_lambda_quantiles_r/logs/run_20261129_144836.log
- 日志 sha256：9389e0e49e0426d4bd081378b416cc2d1803112622b84d0c703ab48a99e06360
- 全样本 n_trades：1157
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:44:48+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date cash distributions
ROBUSTNESS (IS only)
  narrower_lambda_band: {"cagr": 0.07507900944692425, "ann_vol": 0.055593726681844986, "sharpe": 1.3301831729192442, "sharpe_excess": 1.3199611493576031, "max_drawdown": -0.06991589419426059, "total_return": 0.7829894343980739, "turnover": 3.4648121809288557, "n_trades": 561}
  wider_lambda_band: {"cagr": 0.07251377055804697, "ann_vol": 0.05561930771459365, "sharpe": 1.2866319008865428, "sharpe_excess": 1.27659524314556, "max_drawdown": -0.06856339556874536, "total_return": 0.7492870343449798, "turnover": 3.470419066382796, "n_trades": 562}
  fixed_tail_cvar: {"cagr": 0.06959993234112982, "ann_vol": 0.05324253426380156, "sharpe": 1.2905315198330651, "sharpe_excess": 1.279645139136558, "max_drawdown": -0.07103197871242706, "total_return": 0.711681910059001, "turnover": 2.4567478256239137, "n_trades": 476}
  doubled_cost_and_slippage: {"cagr": 0.07091444788834766, "ann_vol": 0.055652433923725264, "sharpe": 1.2590795242540633, "sharpe_excess": 1.2489665593326276, "max_drawdown": -0.07407272607453941, "total_return": 0.7285581671621371, "turnover": 3.379532894622668, "n_trades": 562}
IS: {"cagr": 0.0727234634122329, "ann_vol": 0.05564943622298051, "sharpe": 1.2894816368861186, "sharpe_excess": 1.2793038986763712, "max_drawdown": -0.07400519063770161, "total_return": 0.7520209289222968, "turnover": 3.3801514149379805, "n_trades": 562}
OOS: {"cagr": 0.049086356746892656, "ann_vol": 0.08286166809251898, "sharpe": 0.6198214574082216, "sharpe_excess": 0.32693902387424323, "max_drawdown": -0.23856418149100522, "total_return": 0.46580767553590774, "turnover": 3.665083716064914, "n_trades": 595}
FULL: {"cagr": 0.06084495221763975, "ann_vol": 0.07056695882616433, "sharpe": 0.8724232059224398, "sharpe_excess": 0.6969369437387875, "max_drawdown": -0.23856418149100578, "total_return": 1.5681257253138354, "turnover": 3.522546757275521, "n_trades": 1157}
BENCHMARK (SPY): {"cagr": 0.1398878819449838, "ann_vol": 0.17207675701808883, "sharpe": 0.8473279952882592, "sharpe_excess": 0.775034390672412, "max_drawdown": -0.3369981365621447, "total_return": 7.090754818303676, "turnover": 0.06259295424046354, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1096_ numerical_methods_for_lambda_quantiles_r", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.0727234634122329, "ann_vol": 0.05564943622298051, "sharpe": 1.2894816368861186, "sharpe_excess": 1.2793038986763712, "max_drawdown": -0.07400519063770161, "total_return": 0.7520209289222968, "turnover": 3.3801514149379805, "n_trades": 562}, "oos": {"cagr": 0.049086356746892656, "ann_vol": 0.08286166809251898, "sharpe": 0.6198214574082216, "sharpe_excess": 0.32693902387424323, "max_drawdown": -0.23856418149100522, "total_return": 0.46580767553590774, "turnover": 3.665083716064914, "n_trades": 595}, "full": {"cagr": 0.06084495221763975, "ann_vol": 0.07056695882616433, "sharpe": 0.8724232059224398, "sharpe_excess": 0.6969369437387875, "max_drawdown": -0.23856418149100578, "total_return": 1.5681257253138354, "turnover": 3.522546757275521, "n_trades": 1157}, "benchmark": {"cagr": 0.1398878819449838, "ann_vol": 0.17207675701808883, "sharpe": 0.8473279952882592, "sharpe_excess": 0.775034390672412, "max_drawdown": -0.3369981365621447, "total_return": 7.090754818303676, "turnover": 0.06259295424046354, "n_trades": 1}}
```
