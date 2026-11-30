# backtest_results — 1141_neat_algorithm_based_stock_trading_strat

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C601；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1141_neat_algorithm_based_stock_trading_strat && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:45:14 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1141_neat_algorithm_based_stock_trading_strat/logs/run_20261129_154514.log
- 日志 sha256：0b427e4f64e80d2a38b0353159f6a77e5641041bd42a3d36b63069842912375e
- 全样本 n_trades：608
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:38:47+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, forward total-return units using ex-date distributions
ROBUSTNESS IS lower_drawdown_penalty: {"cagr": 0.08474793280963544, "ann_vol": 0.18879027083558264, "sharpe": 0.5257219924668899, "sharpe_excess": 0.4783988393390438, "max_drawdown": -0.3903730675130259, "total_return": 0.766124969589872, "turnover": 14.878297903277971, "n_trades": 717}
ROBUSTNESS IS higher_drawdown_penalty: {"cagr": 0.06625915959916595, "ann_vol": 0.1905990448230809, "sharpe": 0.4323422825966144, "sharpe_excess": 0.385457590879353, "max_drawdown": -0.35016159396306235, "total_return": 0.566095679946649, "turnover": 10.711521309701547, "n_trades": 448}
ROBUSTNESS IS double_execution_cost: {"cagr": 0.08638615140850958, "ann_vol": 0.18278444713183345, "sharpe": 0.5451593126493739, "sharpe_excess": 0.496308155550317, "max_drawdown": -0.28014622858540617, "total_return": 0.7848591784106072, "turnover": 9.10218631121428, "n_trades": 461}
OFFICIAL_PARAMETERS: {"model": {"seed": 1141, "training_sessions": 1260, "validation_sessions": 252, "population": 20, "max_hidden": 4, "episodes_per_generation": 4, "episode_sessions": [63, 105, 252], "stage_generations": [8, 5, 3], "relative_return_weight": 1.5, "drawdown_weight": 0.5, "trade_reward": 0.0005, "trade_reward_cap": 0.01, "duration_weight": 0.05}, "execution": {"signal_lag_sessions": 1, "commission_bps": 2.0, "slippage_bps": 5.0, "minimum_trade_fraction": 0.005}}
TRAINING_LAST_SESSIONS: 2015-12-31, 2016-12-30, 2017-12-29, 2018-12-31, 2019-12-31, 2020-12-31, 2021-12-31, 2022-12-30
STRATEGY IS: {"cagr": 0.08262031286639715, "ann_vol": 0.1846719659958921, "sharpe": 0.5227610060219081, "sharpe_excess": 0.4743352661516717, "max_drawdown": -0.36109274371015865, "total_return": 0.7420458413442319, "turnover": 10.55097786537089, "n_trades": 427}
BENCHMARK IS: {"cagr": 0.13098741261945523, "ann_vol": 0.21008929593780765, "sharpe": 0.6915275808735124, "sharpe_excess": 0.6490490756425144, "max_drawdown": -0.3063252962114318, "total_return": 1.3647222195000221, "turnover": 0.1429192384953859, "n_trades": 2}
STRATEGY OOS: {"cagr": 0.2140762779325427, "ann_vol": 0.15445288155987813, "sharpe": 1.3329055972246826, "sharpe_excess": 1.0291275633206622, "max_drawdown": -0.19173571961782188, "total_return": 0.7840239593066334, "turnover": 14.618670500889424, "n_trades": 181}
BENCHMARK OOS: {"cagr": 0.2869476334380199, "ann_vol": 0.17849205627425366, "sharpe": 1.502698287802277, "sharpe_excess": 1.240136836293668, "max_drawdown": -0.21149859803130022, "total_return": 1.1229685733225168, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.12037538445235318, "ann_vol": 0.17617470343970199, "sharpe": 0.7336079827800704, "sharpe_excess": 0.618502330429342, "max_drawdown": -0.3681958873409026, "total_return": 2.107851519168592, "turnover": 11.767726020466327, "n_trades": 608}
BENCHMARK FULL: {"cagr": 0.17554594271308632, "ann_vol": 0.20115483255699937, "sharpe": 0.9050546161747471, "sharpe_excess": 0.8043865028407032, "max_drawdown": -0.3063252962114318, "total_return": 4.020230956636017, "turnover": 0.10016853549278838, "n_trades": 2}
PARAM_COMBOS_TRIED: 4
已回测 | 研究用途 | 待审查
RESULTS_JSON: {"strategy": "1141_neat_algorithm_based_stock_trading_strat", "data_range": ["2016-01-04", "2025-12-31"], "is": {"cagr": 0.08262031286639715, "ann_vol": 0.1846719659958921, "sharpe": 0.5227610060219081, "sharpe_excess": 0.4743352661516717, "max_drawdown": -0.36109274371015865, "total_return": 0.7420458413442319, "turnover": 10.55097786537089, "n_trades": 427}, "oos": {"cagr": 0.2140762779325427, "ann_vol": 0.15445288155987813, "sharpe": 1.3329055972246826, "sharpe_excess": 1.0291275633206622, "max_drawdown": -0.19173571961782188, "total_return": 0.7840239593066334, "turnover": 14.618670500889424, "n_trades": 181}, "full": {"cagr": 0.12037538445235318, "ann_vol": 0.17617470343970199, "sharpe": 0.7336079827800704, "sharpe_excess": 0.618502330429342, "max_drawdown": -0.3681958873409026, "total_return": 2.107851519168592, "turnover": 11.767726020466327, "n_trades": 608}, "benchmark": {"name": "Equal initial weights in SPY and QQQ, buy and hold", "is": {"cagr": 0.13098741261945523, "ann_vol": 0.21008929593780765, "sharpe": 0.6915275808735124, "sharpe_excess": 0.6490490756425144, "max_drawdown": -0.3063252962114318, "total_return": 1.3647222195000221, "turnover": 0.1429192384953859, "n_trades": 2}, "oos": {"cagr": 0.2869476334380199, "ann_vol": 0.17849205627425366, "sharpe": 1.502698287802277, "sharpe_excess": 1.240136836293668, "max_drawdown": -0.21149859803130022, "total_return": 1.1229685733225168, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.17554594271308632, "ann_vol": 0.20115483255699937, "sharpe": 0.9050546161747471, "sharpe_excess": 0.8043865028407032, "max_drawdown": -0.3063252962114318, "total_return": 4.020230956636017, "turnover": 0.10016853549278838, "n_trades": 2}}}
```
