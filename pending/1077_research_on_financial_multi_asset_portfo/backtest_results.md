# backtest_results — 1077_research_on_financial_multi_asset_portfo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C526；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1077_research_on_financial_multi_asset_portfo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:21:09 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1077_research_on_financial_multi_asset_portfo/logs/run_20261129_142109.log
- 日志 sha256：849dc464d537b3b190a40e7abe93b9d4fe7bf8a1f3d27cc14754933933390869
- 全样本 n_trades：768
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:19:33.983472+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with ex-date distributions reinvested at the open
ROBUSTNESS (IS only)
rolling window 45: {"cagr": 0.05887094431010165, "ann_vol": 0.04250626574575829, "sharpe": 1.367162941062211, "sharpe_excess": 1.3076393684834269, "max_drawdown": -0.06583084830687025, "total_return": 0.671833210117325, "turnover": 1.5192211420119857, "n_trades": 432}
rolling window 75: {"cagr": 0.05648131869374273, "ann_vol": 0.04277637194953062, "sharpe": 1.3059707563515541, "sharpe_excess": 1.2469376531342056, "max_drawdown": -0.06416069751187548, "total_return": 0.6382404277054428, "turnover": 1.0457965012977422, "n_trades": 432}
trailing covariance without AR: {"cagr": 0.0593505512321828, "ann_vol": 0.04261941993999184, "sharpe": 1.3742748652790344, "sharpe_excess": 1.3146858112605015, "max_drawdown": -0.06077065951364358, "total_return": 0.6786486931090727, "turnover": 1.242505135773324, "n_trades": 432}
2x cost and slippage: {"cagr": 0.05768340571303043, "ann_vol": 0.0425639337988942, "sharpe": 1.3389994807475927, "sharpe_excess": 1.279488630329421, "max_drawdown": -0.060863502592291896, "total_return": 0.6550633340247363, "turnover": 1.1988799018276972, "n_trades": 432}
STRATEGY IS: {"cagr": 0.05895912847749529, "ann_vol": 0.04257363711039333, "sharpe": 1.3670240626258625, "sharpe_excess": 1.3073763370902922, "max_drawdown": -0.06042048686951207, "total_return": 0.6730845082850816, "turnover": 1.199934409331479, "n_trades": 432}
BENCHMARK equal-weight IS: {"cagr": 0.056885779339008735, "ann_vol": 0.05452236954839296, "sharpe": 1.0421359374755677, "sharpe_excess": 0.9968835958350802, "max_drawdown": -0.08079178637921891, "total_return": 0.6438837101968311, "turnover": 0.4112096014753718, "n_trades": 432}
STRATEGY OOS: {"cagr": 0.0704450542408459, "ann_vol": 0.047744028200328005, "sharpe": 1.4498788522784947, "sharpe_excess": 0.920403498734337, "max_drawdown": -0.07119634969491284, "total_return": 0.6087234175751035, "turnover": 0.9109450072317536, "n_trades": 336}
BENCHMARK equal-weight OOS: {"cagr": 0.09674565041034633, "ann_vol": 0.07308233277501429, "sharpe": 1.3003661082885984, "sharpe_excess": 0.9545245227760728, "max_drawdown": -0.1405243617548565, "total_return": 0.9059207708497872, "turnover": 0.33036869622556664, "n_trades": 336}
STRATEGY FULL: {"cagr": 0.06396755145424327, "ann_vol": 0.044903921089152546, "sharpe": 1.4034578359774594, "sharpe_excess": 1.125850820619292, "max_drawdown": -0.07119634969491306, "total_return": 1.6915302280603104, "turnover": 1.0735374541387563, "n_trades": 768}
BENCHMARK equal-weight FULL: {"cagr": 0.07413810433164558, "ann_vol": 0.06331586568607182, "sharpe": 1.161377584690573, "sharpe_excess": 0.96518411282742, "max_drawdown": -0.14052436175485372, "total_return": 2.1331121081258044, "turnover": 0.3758517502726737, "n_trades": 768}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: trailing close inputs, later open sizing, announced ex-date distributions, split-adjusted units, fixed defaults and IS-only variants
RESULTS_JSON: {"strategy": "1077_research_on_financial_multi_asset_portfo", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.05895912847749529, "ann_vol": 0.04257363711039333, "sharpe": 1.3670240626258625, "sharpe_excess": 1.3073763370902922, "max_drawdown": -0.06042048686951207, "total_return": 0.6730845082850816, "turnover": 1.199934409331479, "n_trades": 432}, "oos": {"cagr": 0.0704450542408459, "ann_vol": 0.047744028200328005, "sharpe": 1.4498788522784947, "sharpe_excess": 0.920403498734337, "max_drawdown": -0.07119634969491284, "total_return": 0.6087234175751035, "turnover": 0.9109450072317536, "n_trades": 336}, "full": {"cagr": 0.06396755145424327, "ann_vol": 0.044903921089152546, "sharpe": 1.4034578359774594, "sharpe_excess": 1.125850820619292, "max_drawdown": -0.07119634969491306, "total_return": 1.6915302280603104, "turnover": 1.0735374541387563, "n_trades": 768}, "benchmark": {"cagr": 0.07413810433164558, "ann_vol": 0.06331586568607182, "sharpe": 1.161377584690573, "sharpe_excess": 0.96518411282742, "max_drawdown": -0.14052436175485372, "total_return": 2.1331121081258044, "turnover": 0.3758517502726737, "n_trades": 768}}
```
