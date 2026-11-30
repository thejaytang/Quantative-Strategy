# backtest_results — 977_optimal_data_splitting_for_holdout_cross

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C387；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/977_optimal_data_splitting_for_holdout_cross && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:22:20 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/977_optimal_data_splitting_for_holdout_cross/logs/run_20261128_162220.log
- 日志 sha256：8f31ac5ad5b0c574a69879c69b06c9720ae6a7c60573e4610531a543796785bd
- 全样本 n_trades：2144
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:15:17+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with explicit ex-date distributions
ROBUSTNESS IS smaller_k holdout_sessions=168..168 {"cagr": 0.054458799930571455, "ann_vol": 0.04175531340266302, "sharpe": 1.290963622383968, "sharpe_excess": 1.276312212441249, "max_drawdown": -0.07946107792161661, "total_return": 0.5274350857745209, "turnover": 1.6663238890462162, "n_trades": 1010}
ROBUSTNESS IS larger_k holdout_sessions=118..150 {"cagr": 0.05651282709114214, "ann_vol": 0.0415336051055433, "sharpe": 1.3444975245834296, "sharpe_excess": 1.3297673263665692, "max_drawdown": -0.06990010727819851, "total_return": 0.5513649311115696, "turnover": 1.5643880144550633, "n_trades": 1010}
ROBUSTNESS IS fixed_80_20 holdout_sessions=67..67 {"cagr": 0.060093030513734824, "ann_vol": 0.04098754067328465, "sharpe": 1.444414891572119, "sharpe_excess": 1.4292105257131882, "max_drawdown": -0.06876658573452055, "total_return": 0.5938598117145639, "turnover": 1.528407406153778, "n_trades": 997}
ROBUSTNESS IS double_slippage holdout_sessions=142..168 {"cagr": 0.05378184391154939, "ann_vol": 0.04175006112599951, "sharpe": 1.2757354123621854, "sharpe_excess": 1.261069102088458, "max_drawdown": -0.07293713971830407, "total_return": 0.5196194772103011, "turnover": 1.627578978004799, "n_trades": 1009}
OFFICIAL_PARAMETERS: {"estimation_sessions": 336, "calibration_sessions": 252, "split_multiplier": 1.0, "fixed_holdout_fraction": null, "min_holdout_sessions": 20, "relative_variance_floor": 1e-06, "commission_bps": 2.0, "slippage_bps": 5.0}
OFFICIAL_HOLDOUT_SESSIONS: 132..168
STRATEGY IS: {"cagr": 0.05463816804804389, "ann_vol": 0.0417447614303489, "sharpe": 1.2953545986532318, "sharpe_excess": 1.280595764984266, "max_drawdown": -0.07171568256880345, "total_return": 0.5295118144807172, "turnover": 1.6278013931859354, "n_trades": 1009}
BENCHMARK IS: {"cagr": 0.09036452814987417, "ann_vol": 0.1168979816889167, "sharpe": 0.7986880381457648, "sharpe_excess": 0.7935142315043399, "max_drawdown": -0.16381627349472927, "total_return": 0.9958432705245424, "turnover": 0.4190473386292979, "n_trades": 2592}
STRATEGY OOS: {"cagr": 0.03360194781148196, "ann_vol": 0.06276142321162156, "sharpe": 0.5580303280787636, "sharpe_excess": 0.15195108518432957, "max_drawdown": -0.1654412511879857, "total_return": 0.3411308207296586, "turnover": 1.5227566956983902, "n_trades": 1135}
BENCHMARK OOS: {"cagr": 0.08766094792294288, "ann_vol": 0.1378798881305053, "sharpe": 0.6787961124804542, "sharpe_excess": 0.49389599471811574, "max_drawdown": -0.2785599815384505, "total_return": 1.1091008761309404, "turnover": 0.3541519162136052, "n_trades": 2889}
STRATEGY FULL: {"cagr": 0.04351052632888597, "ann_vol": 0.053839025247217356, "sharpe": 0.8180745730512808, "sharpe_excess": 0.5638059483776463, "max_drawdown": -0.16544125118798536, "total_return": 1.05127543507025, "turnover": 1.5724991036123934, "n_trades": 2144}
BENCHMARK FULL: {"cagr": 0.08894035289312319, "ann_vol": 0.1283575519756107, "sharpe": 0.7283146966713977, "sharpe_excess": 0.6216108602347453, "max_drawdown": -0.27855998153845063, "total_return": 3.209434790483396, "turnover": 0.3848822115141908, "n_trades": 5481}
PARAM_COMBOS_TRIED: 5
已回测 | 研究用途 | 待审查
RESULTS_JSON: {"strategy": "977_optimal_data_splitting_for_holdout_cross", "data_range": ["2010-01-04", "2026-11-25"], "is": {"cagr": 0.05463816804804389, "ann_vol": 0.0417447614303489, "sharpe": 1.2953545986532318, "sharpe_excess": 1.280595764984266, "max_drawdown": -0.07171568256880345, "total_return": 0.5295118144807172, "turnover": 1.6278013931859354, "n_trades": 1009}, "oos": {"cagr": 0.03360194781148196, "ann_vol": 0.06276142321162156, "sharpe": 0.5580303280787636, "sharpe_excess": 0.15195108518432957, "max_drawdown": -0.1654412511879857, "total_return": 0.3411308207296586, "turnover": 1.5227566956983902, "n_trades": 1135}, "full": {"cagr": 0.04351052632888597, "ann_vol": 0.053839025247217356, "sharpe": 0.8180745730512808, "sharpe_excess": 0.5638059483776463, "max_drawdown": -0.16544125118798536, "total_return": 1.05127543507025, "turnover": 1.5724991036123934, "n_trades": 2144}, "benchmark": {"name": "Monthly equal weight in the same ETF universe", "is": {"cagr": 0.09036452814987417, "ann_vol": 0.1168979816889167, "sharpe": 0.7986880381457648, "sharpe_excess": 0.7935142315043399, "max_drawdown": -0.16381627349472927, "total_return": 0.9958432705245424, "turnover": 0.4190473386292979, "n_trades": 2592}, "oos": {"cagr": 0.08766094792294288, "ann_vol": 0.1378798881305053, "sharpe": 0.6787961124804542, "sharpe_excess": 0.49389599471811574, "max_drawdown": -0.2785599815384505, "total_return": 1.1091008761309404, "turnover": 0.3541519162136052, "n_trades": 2889}, "full": {"cagr": 0.08894035289312319, "ann_vol": 0.1283575519756107, "sharpe": 0.7283146966713977, "sharpe_excess": 0.6216108602347453, "max_drawdown": -0.27855998153845063, "total_return": 3.209434790483396, "turnover": 0.3848822115141908, "n_trades": 5481}}}
```
