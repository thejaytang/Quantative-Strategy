# backtest_results — 914_a_cholesky_decomposition_based_asset_sel

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C337；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/914_a_cholesky_decomposition_based_asset_sel && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:05:20 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/914_a_cholesky_decomposition_based_asset_sel/logs/run_20261128_060520.log
- 日志 sha256：4173b81e182b08925137b5b2107584a61c915dd86c68e765309e1180a9522e14
- 全样本 n_trades：436
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:04:14+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, distributions reinvested at the ex-date open
IS: {"cagr": 0.02577945053374786, "ann_vol": 0.10288919994116688, "sharpe": 0.29893308555731757, "sharpe_excess": 0.22860571990992756, "max_drawdown": -0.2747370072647233, "total_return": 0.16475943581252217, "turnover": 10.293210238429511, "n_trades": 218}
OOS: {"cagr": 0.10204111374600022, "ann_vol": 0.16651639089717343, "sharpe": 0.6670951650838908, "sharpe_excess": 0.5099650671899904, "max_drawdown": -0.2819168358903188, "total_return": 0.7886154411760093, "turnover": 6.651934835498598, "n_trades": 218}
FULL: {"cagr": 0.06320148969258077, "ann_vol": 0.13838829322873406, "sharpe": 0.5122761151431493, "sharpe_excess": 0.3916756072968275, "max_drawdown": -0.2819168358903177, "total_return": 1.083306712149743, "turnover": 8.473779056315587, "n_trades": 436}
BENCHMARK: {"ticker": "SPY", "is": {"cagr": 0.11943815221475407, "ann_vol": 0.13077312032365204, "sharpe": 0.9284551390386331, "sharpe_excess": 0.8728947310747561, "max_drawdown": -0.19351847234803565, "total_return": 0.9661277634691094, "turnover": 0.16672069652202104, "n_trades": 1}, "oos": {"cagr": 0.15035271956882235, "ann_vol": 0.20744531436948363, "sharpe": 0.779359940527101, "sharpe_excess": 0.6531625108342723, "max_drawdown": -0.3372273754869105, "total_return": 1.31217429912527, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13477992382190496, "ann_vol": 0.17335117749754425, "sharpe": 0.8164492137971203, "sharpe_excess": 0.720036166944315, "max_drawdown": -0.33722737548691073, "total_return": 3.5460300834898932, "turnover": 0.08341559037384089, "n_trades": 1}}
ROBUSTNESS: IS only, one change at a time
{"change": {"lookback_sessions": 189}, "is": {"cagr": 0.027532025334958243, "ann_vol": 0.09921212196438745, "sharpe": 0.3235022724087733, "sharpe_excess": 0.25040400234759425, "max_drawdown": -0.19805580072878415, "total_return": 0.1767347672162336, "turnover": 9.951799100421638, "n_trades": 236}}
{"change": {"lookback_sessions": 315}, "is": {"cagr": 0.012682267132254621, "ann_vol": 0.1014019728336783, "sharpe": 0.17501964219086658, "sharpe_excess": 0.10363665823117624, "max_drawdown": -0.2240265219485874, "total_return": 0.07843951667280602, "turnover": 9.98888416209692, "n_trades": 218}}
{"change": {"selection_size": 3}, "is": {"cagr": 0.023912499262527476, "ann_vol": 0.11720252566466456, "sharpe": 0.26042780645098235, "sharpe_excess": 0.1987015717212654, "max_drawdown": -0.27352743331294527, "total_return": 0.15211443118373835, "turnover": 10.579349309070057, "n_trades": 164}}
{"change": {"selection_size": 5}, "is": {"cagr": 0.025382250397927075, "ann_vol": 0.09782559533532592, "sharpe": 0.305216732749571, "sharpe_excess": 0.23125124736167538, "max_drawdown": -0.2685728947968682, "total_return": 0.16205953193896638, "turnover": 8.63279118091854, "n_trades": 255}}
{"change": {"cost_bps": 10, "slippage_bps": 10}, "is": {"cagr": 0.015288987938233856, "ann_vol": 0.10307504074759281, "sharpe": 0.1988503871025919, "sharpe_excess": 0.12865736545977968, "max_drawdown": -0.2826318056368615, "total_return": 0.09518063372589158, "turnover": 10.283072733006735, "n_trades": 218}}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "914_a_cholesky_decomposition_based_asset_sel", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.02577945053374786, "ann_vol": 0.10288919994116688, "sharpe": 0.29893308555731757, "sharpe_excess": 0.22860571990992756, "max_drawdown": -0.2747370072647233, "total_return": 0.16475943581252217, "turnover": 10.293210238429511, "n_trades": 218}, "oos": {"cagr": 0.10204111374600022, "ann_vol": 0.16651639089717343, "sharpe": 0.6670951650838908, "sharpe_excess": 0.5099650671899904, "max_drawdown": -0.2819168358903188, "total_return": 0.7886154411760093, "turnover": 6.651934835498598, "n_trades": 218}, "full": {"cagr": 0.06320148969258077, "ann_vol": 0.13838829322873406, "sharpe": 0.5122761151431493, "sharpe_excess": 0.3916756072968275, "max_drawdown": -0.2819168358903177, "total_return": 1.083306712149743, "turnover": 8.473779056315587, "n_trades": 436}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.11943815221475407, "ann_vol": 0.13077312032365204, "sharpe": 0.9284551390386331, "sharpe_excess": 0.8728947310747561, "max_drawdown": -0.19351847234803565, "total_return": 0.9661277634691094, "turnover": 0.16672069652202104, "n_trades": 1}, "oos": {"cagr": 0.15035271956882235, "ann_vol": 0.20744531436948363, "sharpe": 0.779359940527101, "sharpe_excess": 0.6531625108342723, "max_drawdown": -0.3372273754869105, "total_return": 1.31217429912527, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13477992382190496, "ann_vol": 0.17335117749754425, "sharpe": 0.8164492137971203, "sharpe_excess": 0.720036166944315, "max_drawdown": -0.33722737548691073, "total_return": 3.5460300834898932, "turnover": 0.08341559037384089, "n_trades": 1}}}
```
