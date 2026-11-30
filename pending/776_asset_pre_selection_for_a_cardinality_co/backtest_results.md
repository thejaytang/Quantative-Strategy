# backtest_results — 776_asset_pre_selection_for_a_cardinality_co

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C316；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/776_asset_pre_selection_for_a_cardinality_co && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:47:38 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/776_asset_pre_selection_for_a_cardinality_co/logs/run_20261127_194738.log
- 日志 sha256：b21c974c62d92f0bcd4f0eb1f8a3b67ddb4597ef18a7417f8bbfdeae5f8c3676
- 全样本 n_trades：143
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:43:54+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized prices and explicit ex-date distributions
ROBUSTNESS (IS only)
cardinality_4: {"cagr": 0.14646771412888748, "ann_vol": 0.15780504215771116, "sharpe": 0.9454129065743704, "sharpe_excess": 0.9472864125363142, "max_drawdown": -0.19170739862256236, "total_return": 1.431374673190743, "turnover": 0.46765206173403184, "n_trades": 54, "active_return_annualized": -0.0017633190247966246, "tracking_rmse_annualized": 0.024287971109612973}
cardinality_6: {"cagr": 0.1481077113469913, "ann_vol": 0.15191958010346088, "sharpe": 0.9854448746539562, "sharpe_excess": 0.9873261542355449, "max_drawdown": -0.1901413969947301, "total_return": 1.4540709837966608, "turnover": 0.30380861803715054, "n_trades": 79, "active_return_annualized": -0.0012458710306726749, "tracking_rmse_annualized": 0.013007688714081209}
plain_tracking: {"cagr": 0.14826615516959052, "ann_vol": 0.15611876371415218, "sharpe": 0.9639783528203221, "sharpe_excess": 0.9658263492271136, "max_drawdown": -0.20388444159697017, "total_return": 1.4562731899793384, "turnover": 0.5360183094228022, "n_trades": 68, "active_return_annualized": -0.0004591339136958972, "tracking_rmse_annualized": 0.018209512104570905}
double_friction: {"cagr": 0.1478360840370634, "ann_vol": 0.15607808031225276, "sharpe": 0.9617878090572817, "sharpe_excess": 0.9636348201579992, "max_drawdown": -0.20383837419151307, "total_return": 1.450299530569437, "turnover": 0.5286847015913265, "n_trades": 68, "active_return_annualized": -0.0008402476978213339, "tracking_rmse_annualized": 0.01808712857066809}
IS: {"cagr": 0.14825962401670778, "ann_vol": 0.1560842270576365, "sharpe": 0.964120633487255, "sharpe_excess": 0.9659649814315102, "max_drawdown": -0.20379103893294181, "total_return": 1.456182380639763, "turnover": 0.5289330291768076, "n_trades": 68, "active_return_annualized": -0.00047021873503231366, "tracking_rmse_annualized": 0.018085139499306156}
OOS: {"cagr": 0.1374899104037619, "ann_vol": 0.1863995095503446, "sharpe": 0.784854414211029, "sharpe_excess": 0.7007744988572651, "max_drawdown": -0.3191055928199801, "total_return": 1.4589223561922355, "turnover": 0.43394320837212635, "n_trades": 75, "active_return_annualized": 0.0027862237081758886, "tracking_rmse_annualized": 0.023757665873369496}
FULL: {"cagr": 0.14266876329505207, "ann_vol": 0.1724276301752061, "sharpe": 0.8601584154501618, "sharpe_excess": 0.8139680892840818, "max_drawdown": -0.3191055928199801, "total_return": 5.039561766640565, "turnover": 0.4797328865587267, "n_trades": 143, "active_return_annualized": 0.0012164612826387976, "tracking_rmse_annualized": 0.021213448638494743}
BENCHMARK (SPY): {"cagr": 0.14128061146492654, "ann_vol": 0.17208143076996002, "sharpe": 0.8545194411540026, "sharpe_excess": 0.808232038886917, "max_drawdown": -0.3369981365621447, "total_return": 4.941374668496268, "turnover": 0.07410938735399351, "n_trades": 1}
EXECUTION_CHECK: 27 scheduled fills, minimum available cash 0
LOOK_AHEAD_CHECK: signal lag enforced, ex-date recognition and delayed cash, independent IS replay matched
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "776_ asset_pre_selection_for_a_cardinality_co", "data_range": {"start": "2010-07-01", "end": "2023-12-29"}, "is": {"cagr": 0.14825962401670778, "ann_vol": 0.1560842270576365, "sharpe": 0.964120633487255, "sharpe_excess": 0.9659649814315102, "max_drawdown": -0.20379103893294181, "total_return": 1.456182380639763, "turnover": 0.5289330291768076, "n_trades": 68}, "oos": {"cagr": 0.1374899104037619, "ann_vol": 0.1863995095503446, "sharpe": 0.784854414211029, "sharpe_excess": 0.7007744988572651, "max_drawdown": -0.3191055928199801, "total_return": 1.4589223561922355, "turnover": 0.43394320837212635, "n_trades": 75}, "full": {"cagr": 0.14266876329505207, "ann_vol": 0.1724276301752061, "sharpe": 0.8601584154501618, "sharpe_excess": 0.8139680892840818, "max_drawdown": -0.3191055928199801, "total_return": 5.039561766640565, "turnover": 0.4797328865587267, "n_trades": 143}, "benchmark": {"cagr": 0.14128061146492654, "ann_vol": 0.17208143076996002, "sharpe": 0.8545194411540026, "sharpe_excess": 0.808232038886917, "max_drawdown": -0.3369981365621447, "total_return": 4.941374668496268, "turnover": 0.07410938735399351, "n_trades": 1}}
```
