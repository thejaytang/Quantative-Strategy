# backtest_results — 870_physics_informed_singular_value_learning

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C541；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/870_physics_informed_singular_value_learning && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:41:09 CET；耗时：19s；退出码：0
- 日志路径：/workspace/investment-system/strategies/870_physics_informed_singular_value_learning/logs/run_20261128_044109.log
- 日志 sha256：cbd112603cbbc47d5924af72b15517c7620d5375a2df22accbc5f7bbd1b264e7
- 全样本 n_trades：2354
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:38:45+00:00
PRICE_ADJUSTMENT: Yahoo Adj Close total-return signals; split-adjusted open/close and separate cash distributions in the simulator
ROBUSTNESS: IS only, with fixed official parameters
ROBUSTNESS_IS shorter_lookback: {"cagr": 0.08778116230784283, "ann_vol": 0.21652481436994997, "sharpe": 0.4970910467540748, "sharpe_excess": 0.48734099487268884, "max_drawdown": -0.51325812716241, "total_return": 1.1317133087879414, "turnover": 0.8910148642733147, "n_trades": 1268, "tracking_error": 0.022505090788380866}
ROBUSTNESS_IS longer_lookback: {"cagr": 0.08732814850072601, "ann_vol": 0.21634334836438782, "sharpe": 0.49539364056021773, "sharpe_excess": 0.485642189890212, "max_drawdown": -0.5134536476638564, "total_return": 1.1237402185231384, "turnover": 0.7625965373651404, "n_trades": 1273, "tracking_error": 0.022485815574724472}
ROBUSTNESS_IS weaker_shrinkage: {"cagr": 0.08707852819281969, "ann_vol": 0.21697972439367974, "sharpe": 0.4935190226587503, "sharpe_excess": 0.48380416630461176, "max_drawdown": -0.5149914064334788, "total_return": 1.1193582114424423, "turnover": 0.7501944059246931, "n_trades": 1259, "tracking_error": 0.02225319704283527}
ROBUSTNESS_IS stronger_shrinkage: {"cagr": 0.08774568522781756, "ann_vol": 0.21549275055229286, "sharpe": 0.49827242337359295, "sharpe_excess": 0.48847685661987666, "max_drawdown": -0.5115485328937021, "total_return": 1.1310879496762647, "turnover": 0.8916720429813407, "n_trades": 1278, "tracking_error": 0.022804699314258346}
ROBUSTNESS_IS empirical_cross_block: {"cagr": 0.08676018475490332, "ann_vol": 0.2172395499483554, "sharpe": 0.4918398538696999, "sharpe_excess": 0.4821450892771895, "max_drawdown": -0.5153276835971414, "total_return": 1.113781451991252, "turnover": 0.7206882755247415, "n_trades": 1255, "tracking_error": 0.02222314179541268}
ROBUSTNESS_IS double_friction: {"cagr": 0.08652869365388516, "ann_vol": 0.21636464664011223, "sharpe": 0.49196448951526606, "sharpe_excess": 0.48223118503413887, "max_drawdown": -0.5148319363783792, "total_return": 1.1097343717363173, "turnover": 0.811504248289927, "n_trades": 1271, "tracking_error": 0.02246058320040554}
IS: {"cagr": 0.08741087564240413, "ann_vol": 0.21635478042793022, "sharpe": 0.49572866395515314, "sharpe_excess": 0.48597913771324214, "max_drawdown": -0.5137242624119256, "total_return": 1.1251942434989912, "turnover": 0.8116528136501513, "n_trades": 1271}
BENCHMARK IS: {"cagr": 0.08508492575637061, "ann_vol": 0.21737696531524064, "sharpe": 0.4844788085890881, "sharpe_excess": 0.47461672766839347, "max_drawdown": -0.5042258097831916, "total_return": 1.0846485250886313, "turnover": 0.255953230139781, "n_trades": 540}
TRACKING_ERROR IS: 0.02245322
OOS: {"cagr": 0.12320350248859868, "ann_vol": 0.19211528835954797, "sharpe": 0.7014947508236281, "sharpe_excess": 0.5970638288363262, "max_drawdown": -0.3604408292979907, "total_return": 1.5285215806159105, "turnover": 0.9084510363386349, "n_trades": 1083}
BENCHMARK OOS: {"cagr": 0.13336334980025866, "ann_vol": 0.1947239879568621, "sharpe": 0.7409558567858137, "sharpe_excess": 0.6379363628165836, "max_drawdown": -0.35179607949500735, "total_return": 1.7170042232458327, "turnover": 0.16927536071961757, "n_trades": 480}
TRACKING_ERROR OOS: 0.02000967
FULL: {"cagr": 0.10409635714872678, "ann_vol": 0.20529220757057084, "sharpe": 0.5854616886685907, "sharpe_excess": 0.5338919384263545, "max_drawdown": -0.5137242624119256, "total_return": 4.3735995076879135, "turnover": 0.8571676591863112, "n_trades": 2354}
BENCHMARK FULL: {"cagr": 0.10752395413253257, "ann_vol": 0.20701415801608067, "sharpe": 0.5972398691742168, "sharpe_excess": 0.5459429887236408, "max_drawdown": -0.5042258097831916, "total_return": 4.663998846648998, "turnover": 0.21519700829510494, "n_trades": 1020}
TRACKING_ERROR FULL: 0.02133972
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "870_ physics_informed_singular_value_learning", "data_range": {"start": "2008-01-02", "end": "2024-12-31"}, "is": {"cagr": 0.08741087564240413, "ann_vol": 0.21635478042793022, "sharpe": 0.49572866395515314, "sharpe_excess": 0.48597913771324214, "max_drawdown": -0.5137242624119256, "total_return": 1.1251942434989912, "turnover": 0.8116528136501513, "n_trades": 1271}, "oos": {"cagr": 0.12320350248859868, "ann_vol": 0.19211528835954797, "sharpe": 0.7014947508236281, "sharpe_excess": 0.5970638288363262, "max_drawdown": -0.3604408292979907, "total_return": 1.5285215806159105, "turnover": 0.9084510363386349, "n_trades": 1083}, "full": {"cagr": 0.10409635714872678, "ann_vol": 0.20529220757057084, "sharpe": 0.5854616886685907, "sharpe_excess": 0.5338919384263545, "max_drawdown": -0.5137242624119256, "total_return": 4.3735995076879135, "turnover": 0.8571676591863112, "n_trades": 2354}, "benchmark": {"tickers": ["SPY", "QQQ", "IWM", "MDY", "VIG"], "is": {"cagr": 0.08508492575637061, "ann_vol": 0.21737696531524064, "sharpe": 0.4844788085890881, "sharpe_excess": 0.47461672766839347, "max_drawdown": -0.5042258097831916, "total_return": 1.0846485250886313, "turnover": 0.255953230139781, "n_trades": 540}, "oos": {"cagr": 0.13336334980025866, "ann_vol": 0.1947239879568621, "sharpe": 0.7409558567858137, "sharpe_excess": 0.6379363628165836, "max_drawdown": -0.35179607949500735, "total_return": 1.7170042232458327, "turnover": 0.16927536071961757, "n_trades": 480}, "full": {"cagr": 0.10752395413253257, "ann_vol": 0.20701415801608067, "sharpe": 0.5972398691742168, "sharpe_excess": 0.5459429887236408, "max_drawdown": -0.5042258097831916, "total_return": 4.663998846648998, "turnover": 0.21519700829510494, "n_trades": 1020}}}
```
