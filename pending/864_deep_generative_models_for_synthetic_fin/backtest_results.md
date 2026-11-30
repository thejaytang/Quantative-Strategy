# backtest_results — 864_deep_generative_models_for_synthetic_fin

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C532；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/864_deep_generative_models_for_synthetic_fin && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:39:11 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/864_deep_generative_models_for_synthetic_fin/logs/run_20261128_043911.log
- 日志 sha256：046778c93244c2389509ad2b3b8df27ec5577e61222dade5977fe40fd591fe29
- 全样本 n_trades：1051
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:29:01+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with explicit ex-date cash distributions
ROBUSTNESS (IS ONLY)
official: {"cagr": 0.06791370329491819, "ann_vol": 0.163353286962092, "sharpe": 0.4840978122612871, "sharpe_excess": 0.45946732578586247, "max_drawdown": -0.44291780352432086, "total_return": 1.058533962688045, "turnover": 4.544407325020137, "n_trades": 698}
block_8: {"cagr": 0.06448215554142678, "ann_vol": 0.16332148280594527, "sharpe": 0.4644493208078377, "sharpe_excess": 0.4399069182221969, "max_drawdown": -0.4418709102654994, "total_return": 0.9870059375505433, "turnover": 4.707232786178299, "n_trades": 710}
block_12: {"cagr": 0.06952391579921491, "ann_vol": 0.1638808769144255, "sharpe": 0.4922860241610436, "sharpe_excess": 0.4677141580897286, "max_drawdown": -0.44768461253648206, "total_return": 1.092897686182999, "turnover": 4.504809910841778, "n_trades": 693}
risk_aversion_4: {"cagr": 0.06711585042888868, "ann_vol": 0.1654384176824228, "sharpe": 0.4755606364210192, "sharpe_excess": 0.4512945184041658, "max_drawdown": -0.4483605352097454, "total_return": 1.0416976376661924, "turnover": 4.4967498297912325, "n_trades": 685}
risk_aversion_6: {"cagr": 0.06960132609102199, "ann_vol": 0.1612855257019038, "sharpe": 0.4980020227952165, "sharpe_excess": 0.47295700097809285, "max_drawdown": -0.43715702158410885, "total_return": 1.0945627680949799, "turnover": 4.463993902465914, "n_trades": 712}
double_cost_and_slippage: {"cagr": 0.06306932087315031, "ann_vol": 0.16335181672778162, "sharpe": 0.4562624177781047, "sharpe_excess": 0.4317841433507793, "max_drawdown": -0.44478925411259373, "total_return": 0.9582188459204661, "turnover": 4.54361771741456, "n_trades": 698}
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.06791370329491819, "ann_vol": 0.163353286962092, "sharpe": 0.4840978122612871, "sharpe_excess": 0.45946732578586247, "max_drawdown": -0.44291780352432086, "total_return": 1.058533962688045, "turnover": 4.544407325020137, "n_trades": 698}
BENCHMARK SPY IS: {"cagr": 0.07153955332210549, "ann_vol": 0.1998328115989052, "sharpe": 0.44563870163164426, "sharpe_excess": 0.42541920082693363, "max_drawdown": -0.523076078276645, "total_return": 1.1366482538383837, "turnover": 0.11093987044648244, "n_trades": 44}
OOS: {"cagr": 0.15435686747520228, "ann_vol": 0.18562279873096937, "sharpe": 0.8665103530508214, "sharpe_excess": 0.7575207810018245, "max_drawdown": -0.30395175718157164, "total_return": 1.1972575991977372, "turnover": 4.244488937584251, "n_trades": 353}
BENCHMARK SPY OOS: {"cagr": 0.17012536863537964, "ann_vol": 0.20229732435803469, "sharpe": 0.8784986674576077, "sharpe_excess": 0.7785162780976301, "max_drawdown": -0.33689188574623763, "total_return": 1.3669828922043665, "turnover": 0.015632400166410623, "n_trades": 22}
FULL: {"cagr": 0.09594955323334498, "ann_vol": 0.17108447997806342, "sharpe": 0.6213373380321462, "sharpe_excess": 0.5660149337907842, "max_drawdown": -0.44291780352432086, "total_return": 3.523129392722942, "turnover": 4.444554949342855, "n_trades": 1051}
BENCHMARK SPY FULL: {"cagr": 0.10340324130518419, "ann_vol": 0.20064958138028233, "sharpe": 0.5909433378683422, "sharpe_excess": 0.543571966114131, "max_drawdown": -0.523076078276645, "total_return": 4.0574098634937625, "turnover": 0.07920898055800757, "n_trades": 66}
RESULTS_JSON: {"strategy": "864_deep_generative_models_for_synthetic_fin", "data_range": ["2008-01-02", "2024-06-28"], "is": {"cagr": 0.06791370329491819, "ann_vol": 0.163353286962092, "sharpe": 0.4840978122612871, "sharpe_excess": 0.45946732578586247, "max_drawdown": -0.44291780352432086, "total_return": 1.058533962688045, "turnover": 4.544407325020137, "n_trades": 698}, "oos": {"cagr": 0.15435686747520228, "ann_vol": 0.18562279873096937, "sharpe": 0.8665103530508214, "sharpe_excess": 0.7575207810018245, "max_drawdown": -0.30395175718157164, "total_return": 1.1972575991977372, "turnover": 4.244488937584251, "n_trades": 353}, "full": {"cagr": 0.09594955323334498, "ann_vol": 0.17108447997806342, "sharpe": 0.6213373380321462, "sharpe_excess": 0.5660149337907842, "max_drawdown": -0.44291780352432086, "total_return": 3.523129392722942, "turnover": 4.444554949342855, "n_trades": 1051}, "benchmark": {"cagr": 0.10340324130518419, "ann_vol": 0.20064958138028233, "sharpe": 0.5909433378683422, "sharpe_excess": 0.543571966114131, "max_drawdown": -0.523076078276645, "total_return": 4.0574098634937625, "turnover": 0.07920898055800757, "n_trades": 66}}
```
