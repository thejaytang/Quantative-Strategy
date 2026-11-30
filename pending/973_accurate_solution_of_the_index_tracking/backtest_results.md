# backtest_results — 973_accurate_solution_of_the_index_tracking

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C370；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/973_accurate_solution_of_the_index_tracking && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:19:00 CET；耗时：234s；退出码：0
- 日志路径：/workspace/investment-system/strategies/973_accurate_solution_of_the_index_tracking/logs/run_20261128_161900.log
- 日志 sha256：6dc357532c375a3b26c8213df5e0912ae5514d4a6945e9147359490b8f8a0c50
- 全样本 n_trades：614
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:14:52+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close; ex-date cash distributions reinvested at the open
ROBUSTNESS (IS only)
  smaller_basket {"cagr": 0.015887475444080756, "ann_vol": 0.19451121965797719, "sharpe": 0.1781536678365401, "sharpe_excess": 0.017283178024755465, "max_drawdown": -0.2433851710705175, "total_return": 0.031833721115140046, "turnover": 6.331215654631294, "n_trades": 286, "tracking_error": 0.011297096972635626}
  larger_basket {"cagr": 0.019098545074788476, "ann_vol": 0.19511263904606088, "sharpe": 0.19437473668630853, "sharpe_excess": 0.03400040697645767, "max_drawdown": -0.24495921120351594, "total_return": 0.038327966294868565, "turnover": 3.9073926124359892, "n_trades": 322, "tracking_error": 0.010216672790461054}
  shorter_half_life {"cagr": 0.019681602654243457, "ann_vol": 0.19496319974186263, "sharpe": 0.19731266083984877, "sharpe_excess": 0.036815208463549326, "max_drawdown": -0.24352819567752848, "total_return": 0.03950934663765748, "turnover": 4.863309865542167, "n_trades": 309, "tracking_error": 0.010622271916364676}
  longer_half_life {"cagr": 0.01470622810149158, "ann_vol": 0.1949901964466479, "sharpe": 0.17223501352554504, "sharpe_excess": 0.011759702022978935, "max_drawdown": -0.24650562145139332, "total_return": 0.029449796157979158, "turnover": 5.659731016331345, "n_trades": 311, "tracking_error": 0.010552106898740981}
  higher_execution_drag {"cagr": 0.014527532555943301, "ann_vol": 0.19490089121983628, "sharpe": 0.17130964837457213, "sharpe_excess": 0.010760775609448537, "max_drawdown": -0.2444423999734774, "total_return": 0.02908940181075903, "turnover": 5.347320677230727, "n_trades": 314, "tracking_error": 0.010788674427697296}
IS {"cagr": 0.018878407704732814, "ann_vol": 0.19494846218316939, "sharpe": 0.1932683474673029, "sharpe_excess": 0.032758573449440095, "max_drawdown": -0.24259072630108658, "total_return": 0.03788210170937756, "turnover": 5.348363599306055, "n_trades": 314} tracking_error=0.01064357
SPY IS {"cagr": 0.014793973227066992, "ann_vol": 0.19508615099139764, "sharpe": 0.17269794866670052, "sharpe_excess": 0.012301682894212709, "max_drawdown": -0.24492340105042965, "total_return": 0.029626784061281386, "turnover": 0.5029940119760479, "n_trades": 1}
OOS {"cagr": 0.18923866305269965, "ann_vol": 0.15789666665239482, "sharpe": 1.1764919316816473, "sharpe_excess": 0.8856776257900283, "max_drawdown": -0.1895922854902986, "total_return": 0.41234457741184616, "turnover": 5.096359569806948, "n_trades": 300} tracking_error=0.01980794
SPY OOS {"cagr": 0.21345296804548664, "ann_vol": 0.1636758763547288, "sharpe": 1.2635703913663932, "sharpe_excess": 0.9829929345690178, "max_drawdown": -0.1875327072333971, "total_return": 0.4702089010005721, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.100852574084769, "ann_vol": 0.17734705642006765, "sharpe": 0.630371797120405, "sharpe_excess": 0.4128617326016648, "max_drawdown": -0.24259072630108658, "total_return": 0.4658471583420467, "turnover": 5.222235959417171, "n_trades": 614} tracking_error=0.01591633
SPY FULL {"cagr": 0.10978568911876163, "ann_vol": 0.1800443856497066, "sharpe": 0.6683895628159781, "sharpe_excess": 0.45414156740866557, "max_drawdown": -0.24492340105042965, "total_return": 0.5137664626354876, "turnover": 0.2512462612163509, "n_trades": 1}
LOOK_AHEAD_CHECK: prior close signals, lagged opening fills, open-only sizing, ex-date distributions, price-only observations, and IS-only sensitivity
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "973_accurate_solution_of_the_index_tracking", "data_range": {"start": "2022-01-03", "end": "2025-12-31"}, "benchmark": {"name": "SPY", "is": {"cagr": 0.014793973227066992, "ann_vol": 0.19508615099139764, "sharpe": 0.17269794866670052, "sharpe_excess": 0.012301682894212709, "max_drawdown": -0.24492340105042965, "total_return": 0.029626784061281386, "turnover": 0.5029940119760479, "n_trades": 1}, "oos": {"cagr": 0.21345296804548664, "ann_vol": 0.1636758763547288, "sharpe": 1.2635703913663932, "sharpe_excess": 0.9829929345690178, "max_drawdown": -0.1875327072333971, "total_return": 0.4702089010005721, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.10978568911876163, "ann_vol": 0.1800443856497066, "sharpe": 0.6683895628159781, "sharpe_excess": 0.45414156740866557, "max_drawdown": -0.24492340105042965, "total_return": 0.5137664626354876, "turnover": 0.2512462612163509, "n_trades": 1}}, "is": {"cagr": 0.018878407704732814, "ann_vol": 0.19494846218316939, "sharpe": 0.1932683474673029, "sharpe_excess": 0.032758573449440095, "max_drawdown": -0.24259072630108658, "total_return": 0.03788210170937756, "turnover": 5.348363599306055, "n_trades": 314}, "oos": {"cagr": 0.18923866305269965, "ann_vol": 0.15789666665239482, "sharpe": 1.1764919316816473, "sharpe_excess": 0.8856776257900283, "max_drawdown": -0.1895922854902986, "total_return": 0.41234457741184616, "turnover": 5.096359569806948, "n_trades": 300}, "full": {"cagr": 0.100852574084769, "ann_vol": 0.17734705642006765, "sharpe": 0.630371797120405, "sharpe_excess": 0.4128617326016648, "max_drawdown": -0.24259072630108658, "total_return": 0.4658471583420467, "turnover": 5.222235959417171, "n_trades": 614}}
```
