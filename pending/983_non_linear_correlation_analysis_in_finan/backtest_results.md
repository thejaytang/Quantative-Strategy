# backtest_results — 983_non_linear_correlation_analysis_in_finan

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C395；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/983_non_linear_correlation_analysis_in_finan && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 17:12:15 CET；耗时：275s；退出码：0
- 日志路径：/workspace/investment-system/strategies/983_non_linear_correlation_analysis_in_finan/logs/run_20261128_171215.log
- 日志 sha256：f87c2b57f493183eab88789758d8e70bc2c9a67fa6b1b28aa0342d8110e8c27a
- 全样本 n_trades：560
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T16:08:03+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split/dividend-adjusted open and close
ROBUSTNESS (IS only, fixed specification)
ROBUSTNESS_IS lookback=189: {"cagr": -0.003994024103098681, "ann_vol": 0.017183112230751446, "sharpe": -0.22431366440562048, "sharpe_excess": -0.532349717408673, "max_drawdown": -0.1100196133518686, "total_return": -0.043006531530732195, "turnover": 5.320134030932104, "n_trades": 584}
ROBUSTNESS_IS lookback=315: {"cagr": -0.00038351856213059143, "ann_vol": 0.015736067773226694, "sharpe": -0.0165143200173419, "sharpe_excess": -0.3530768488052681, "max_drawdown": -0.04249246522671746, "total_return": -0.0042045605823630705, "turnover": 3.4622073753147524, "n_trades": 380}
ROBUSTNESS_IS entry_z=1.75: {"cagr": -0.006330103123678543, "ann_vol": 0.01690669362462751, "sharpe": -0.3671432192312333, "sharpe_excess": -0.6772453681617376, "max_drawdown": -0.09352781284068945, "total_return": -0.06737459858860273, "turnover": 5.0879114343267915, "n_trades": 558}
ROBUSTNESS_IS entry_z=2.25: {"cagr": -0.010509204701231623, "ann_vol": 0.013842928420074755, "sharpe": -0.7562544084246237, "sharpe_excess": -1.125545038603197, "max_drawdown": -0.12107348560187059, "total_return": -0.10956510047099122, "turnover": 3.576597345464171, "n_trades": 392}
ROBUSTNESS_IS correlation=absolute_pearson: {"cagr": -0.0033156700467925626, "ann_vol": 0.016690485708508257, "sharpe": -0.19063528110312877, "sharpe_excess": -0.5054012972113169, "max_drawdown": -0.08413793459043761, "total_return": -0.03582286625026976, "turnover": 4.999976061144585, "n_trades": 548}
ROBUSTNESS_IS cost_and_slippage_multiple=2.0: {"cagr": -0.010531618717371516, "ann_vol": 0.01503874112865997, "sharpe": -0.6964779689469835, "sharpe_excess": -1.0396752005039338, "max_drawdown": -0.1294066896180025, "total_return": -0.10978662740172584, "turnover": 4.414622628976924, "n_trades": 484}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": -0.007028853066239571, "ann_vol": 0.014927041651151086, "sharpe": -0.4650726352275877, "sharpe_excess": -0.8137436093146067, "max_drawdown": -0.097827864588373, "total_return": -0.07455301113381463, "turnover": 4.414076146166549, "n_trades": 484}
OOS: {"cagr": -0.016274865126593596, "ann_vol": 0.012217434533792575, "sharpe": -1.33691224663313, "sharpe_excess": -4.9598889340401975, "max_drawdown": -0.055086101009567234, "total_return": -0.04778631453161608, "turnover": 2.5577714769619826, "n_trades": 76}
FULL: {"cagr": -0.009011409527517777, "ann_vol": 0.014391503250321186, "sharpe": -0.6217918947142683, "sharpe_excess": -1.574939412208268, "max_drawdown": -0.13155905872939677, "total_return": -0.11877671202611129, "turnover": 4.017501966836481, "n_trades": 560}
SPY benchmark (full): {"cagr": 0.1474382232488336, "ann_vol": 0.1666716334009305, "sharpe": 0.9089188256670779, "sharpe_excess": 0.8233672559948333, "max_drawdown": -0.337172555955769, "total_return": 5.828325451624288, "turnover": 0.07155513152514652, "n_trades": 1}
RESULTS_JSON: {"strategy": "983_ non_linear_correlation_analysis_in_finan", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": -0.007028853066239571, "ann_vol": 0.014927041651151086, "sharpe": -0.4650726352275877, "sharpe_excess": -0.8137436093146067, "max_drawdown": -0.097827864588373, "total_return": -0.07455301113381463, "turnover": 4.414076146166549, "n_trades": 484}, "oos": {"cagr": -0.016274865126593596, "ann_vol": 0.012217434533792575, "sharpe": -1.33691224663313, "sharpe_excess": -4.9598889340401975, "max_drawdown": -0.055086101009567234, "total_return": -0.04778631453161608, "turnover": 2.5577714769619826, "n_trades": 76}, "full": {"cagr": -0.009011409527517777, "ann_vol": 0.014391503250321186, "sharpe": -0.6217918947142683, "sharpe_excess": -1.574939412208268, "max_drawdown": -0.13155905872939677, "total_return": -0.11877671202611129, "turnover": 4.017501966836481, "n_trades": 560}, "benchmark": {"cagr": 0.1474382232488336, "ann_vol": 0.1666716334009305, "sharpe": 0.9089188256670779, "sharpe_excess": 0.8233672559948333, "max_drawdown": -0.337172555955769, "total_return": 5.828325451624288, "turnover": 0.07155513152514652, "n_trades": 1}}
```
