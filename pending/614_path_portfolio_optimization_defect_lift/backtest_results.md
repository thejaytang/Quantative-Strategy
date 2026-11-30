# backtest_results — 614_path_portfolio_optimization_defect_lift

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C208；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/614_path_portfolio_optimization_defect_lift && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:28:30 CET；耗时：61s；退出码：0
- 日志路径：/workspace/investment-system/strategies/614_path_portfolio_optimization_defect_lift/logs/run_20261127_182830.log
- 日志 sha256：f716ac408a5f6b52cd0bc975a96f5e7137279c2ffb4e1bc23aefdd7392ad1a1a
- 全样本 n_trades：1088
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/614_path_portfolio_optimization_defect_lift/strategy.py:88: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
DATA_FETCHED_AT: 2026-11-27T17:21:42+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; forward total-return reinvestment at ex-date open
ROBUSTNESS (IS only)
lookback_sessions=60: {"cagr": 0.06150802756492224, "ann_vol": 0.15953837292554737, "sharpe": 0.4550081367474886, "sharpe_excess": 0.4044156570602384, "max_drawdown": -0.35832088667320805, "total_return": 0.42999314848742, "turnover": 91.97758018013356, "n_trades": 598}
lookback_sessions=120: {"cagr": 0.0726236331440242, "ann_vol": 0.18291764898347973, "sharpe": 0.4759922916551334, "sharpe_excess": 0.4319418658736432, "max_drawdown": -0.4010734132119578, "total_return": 0.522097678584718, "turnover": 85.68253055368814, "n_trades": 585}
signature_order=1: {"cagr": 0.05770253863808894, "ann_vol": 0.16627971312976075, "sharpe": 0.4217949862967566, "sharpe_excess": 0.3734095734450453, "max_drawdown": -0.40507329162267824, "total_return": 0.3995483896007672, "turnover": 69.60697550631586, "n_trades": 541}
cost_bps=10, slippage_bps=10: {"cagr": 0.02094410521611878, "ann_vol": 0.17435866828749758, "sharpe": 0.20697273789739526, "sharpe_excess": 0.16080311263961306, "max_drawdown": -0.41474864157943925, "total_return": 0.13224484322820773, "turnover": 91.05404461591752, "n_trades": 614}
OFFICIAL 614_path_portfolio_optimization_defect_lift | 2015-01-05 to 2025-12-31 | OOS starts 2021-01-01
IS strategy: {"cagr": 0.03660032395968682, "ann_vol": 0.17433239665774142, "sharpe": 0.29428194332655094, "sharpe_excess": 0.24808856340024332, "max_drawdown": -0.41450706261075787, "total_return": 0.24034968831750025, "turnover": 91.12037818913166, "n_trades": 614}
IS SPY buy and hold: {"cagr": 0.12783156953603192, "ann_vol": 0.18334057794353664, "sharpe": 0.7484857713249317, "sharpe_excess": 0.7045138458455239, "max_drawdown": -0.3372273754869082, "total_return": 1.0561313014739233, "turnover": 0.999000999000989, "n_trades": 1}
IS equal weight: {"cagr": 0.07940566924732595, "ann_vol": 0.1230336499103719, "sharpe": 0.6830583947070678, "sharpe_excess": 0.6175839547251328, "max_drawdown": -0.2659816412705819, "total_return": 0.5806830555474616, "turnover": 2.905136606087673, "n_trades": 1440}
OOS strategy: {"cagr": 0.0951484504964728, "ann_vol": 0.14710284254309772, "sharpe": 0.6914485210513343, "sharpe_excess": 0.48315438312318454, "max_drawdown": -0.19302152108849113, "total_return": 0.5724678355010955, "turnover": 64.98915597710916, "n_trades": 474}
OOS SPY buy and hold: {"cagr": 0.1440071482391181, "ann_vol": 0.17115851724596481, "sharpe": 0.8715827010666332, "sharpe_excess": 0.692501224020116, "max_drawdown": -0.24492340105042676, "total_return": 0.9542692126189187, "turnover": 0.0, "n_trades": 0}
OOS equal weight: {"cagr": 0.0832068130463639, "ann_vol": 0.11094010944408966, "sharpe": 0.7759638078396583, "sharpe_excess": 0.49976999151869217, "max_drawdown": -0.16994031161287848, "total_return": 0.4889091427614518, "turnover": 1.5793750334367305, "n_trades": 1200}
FULL strategy: {"cagr": 0.06277628602160279, "ann_vol": 0.16251876134169488, "sharpe": 0.45646357098874646, "sharpe_excess": 0.3438495892211599, "max_drawdown": -0.41450706261075787, "total_return": 0.9504099896530891, "turnover": 156.10953416624082, "n_trades": 1088}
FULL SPY buy and hold: {"cagr": 0.13514492682192225, "ann_vol": 0.17788330957054801, "sharpe": 0.801942707816758, "sharpe_excess": 0.698984039101911, "max_drawdown": -0.3372273754869082, "total_return": 3.0182340995725214, "turnover": 0.999000999000989, "n_trades": 1}
FULL equal weight: {"cagr": 0.08112930637614557, "ann_vol": 0.11767777004158271, "sharpe": 0.7220393229633081, "sharpe_excess": 0.566459517926689, "max_drawdown": -0.2659816412705819, "total_return": 1.3534934532127036, "turnover": 4.484511639524403, "n_trades": 2640}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "614_path_portfolio_optimization_defect_lift", "data_range": "2015-01-05 to 2025-12-31", "is": {"cagr": 0.03660032395968682, "ann_vol": 0.17433239665774142, "sharpe": 0.29428194332655094, "sharpe_excess": 0.24808856340024332, "max_drawdown": -0.41450706261075787, "total_return": 0.24034968831750025, "turnover": 91.12037818913166, "n_trades": 614}, "oos": {"cagr": 0.0951484504964728, "ann_vol": 0.14710284254309772, "sharpe": 0.6914485210513343, "sharpe_excess": 0.48315438312318454, "max_drawdown": -0.19302152108849113, "total_return": 0.5724678355010955, "turnover": 64.98915597710916, "n_trades": 474}, "full": {"cagr": 0.06277628602160279, "ann_vol": 0.16251876134169488, "sharpe": 0.45646357098874646, "sharpe_excess": 0.3438495892211599, "max_drawdown": -0.41450706261075787, "total_return": 0.9504099896530891, "turnover": 156.10953416624082, "n_trades": 1088}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.12783156953603192, "ann_vol": 0.18334057794353664, "sharpe": 0.7484857713249317, "sharpe_excess": 0.7045138458455239, "max_drawdown": -0.3372273754869082, "total_return": 1.0561313014739233, "turnover": 0.999000999000989, "n_trades": 1}, "oos": {"cagr": 0.1440071482391181, "ann_vol": 0.17115851724596481, "sharpe": 0.8715827010666332, "sharpe_excess": 0.692501224020116, "max_drawdown": -0.24492340105042676, "total_return": 0.9542692126189187, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13514492682192225, "ann_vol": 0.17788330957054801, "sharpe": 0.801942707816758, "sharpe_excess": 0.698984039101911, "max_drawdown": -0.3372273754869082, "total_return": 3.0182340995725214, "turnover": 0.999000999000989, "n_trades": 1}}}
```
