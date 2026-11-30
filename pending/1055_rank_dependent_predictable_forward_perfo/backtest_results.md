# backtest_results — 1055_rank_dependent_predictable_forward_perfo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C495；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1055_rank_dependent_predictable_forward_perfo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:51:02 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1055_rank_dependent_predictable_forward_perfo/logs/run_20261129_105102.log
- 日志 sha256：4019e8d2bde97f1255543bcfb819b3640b0d6d52767ca15c47e412f836184002
- 全样本 n_trades：57
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:48:14.031992+00:00
DATA_SNAPSHOTS: Yahoo=2026-11-29T09:48:11.408433+00:00 FRED=2026-11-29T09:48:14.031992+00:00
PRICE_ADJUSTMENT: Yahoo auto_adjust=False; dividend-exclusive opens; ex-date distributions; Yahoo split basis
IS: {"cagr": 0.06863351791910688, "ann_vol": 0.10812549175607973, "sharpe": 0.6682191663567016, "sharpe_excess": 0.6623530120273946, "max_drawdown": -0.2030256640127196, "total_return": 0.816000343350691, "turnover": 1.2277437122888408, "n_trades": 31}
BENCHMARK_SPY_IS: {"cagr": 0.15075390105113384, "ann_vol": 0.16347566756536966, "sharpe": 0.9409842496727875, "sharpe_excess": 0.9360106244287152, "max_drawdown": -0.2713170030935488, "total_return": 2.5327761584254906, "turnover": 0.13067853742739366, "n_trades": 36}
OOS: {"cagr": 0.05768812517862387, "ann_vol": 0.13662087224907055, "sharpe": 0.47942523241788004, "sharpe_excess": 0.30155988563842967, "max_drawdown": -0.3364796797254488, "total_return": 0.5645078322560224, "turnover": 1.0976913386123277, "n_trades": 26}
BENCHMARK_SPY_OOS: {"cagr": 0.1417939659931915, "ann_vol": 0.19407416678675682, "sharpe": 0.7807138822039212, "sharpe_excess": 0.6554615286305115, "max_drawdown": -0.3368918857462413, "total_return": 1.8811066483692631, "turnover": 0.015272454107804607, "n_trades": 32}
FULL: {"cagr": 0.06347186950986972, "ann_vol": 0.12234174256959592, "sharpe": 0.5646155435901654, "sharpe_excess": 0.4684740170685114, "max_drawdown": -0.3364796797254489, "total_return": 1.841146760551772, "turnover": 1.166580166109358, "n_trades": 57}
BENCHMARK_SPY_FULL: {"cagr": 0.14653132514299494, "ann_vol": 0.17849929067361353, "sharpe": 0.8556945447748574, "sharpe_excess": 0.7893600251811222, "max_drawdown": -0.3368918857462415, "total_return": 9.178304877240114, "turnover": 0.07640313201212388, "n_trades": 68}
LOOKAHEAD_CHECK: lagged closes and open sizing; FRED publication buffer and prior rate; SPY split check and BIL reference continuity; independent IS prefix
ROBUSTNESS (IS ONLY)
lookback_189: {"cagr": 0.06641841142983096, "ann_vol": 0.11149471753279706, "sharpe": 0.6327480422878553, "sharpe_excess": 0.6271195528868172, "max_drawdown": -0.2363693215200141, "total_return": 0.782445411558653, "turnover": 1.2585646029157458, "n_trades": 32}
lookback_315: {"cagr": 0.07837343722219581, "ann_vol": 0.11142580324071731, "sharpe": 0.7331244421245896, "sharpe_excess": 0.7274033662535959, "max_drawdown": -0.16844841650964892, "total_return": 0.9703007638020735, "turnover": 1.0111186962421095, "n_trades": 31}
distortion_0.64: {"cagr": 0.05448254101836869, "ann_vol": 0.10419543419363779, "sharpe": 0.5614514465119224, "sharpe_excess": 0.5554017931361269, "max_drawdown": -0.2282683215176532, "total_return": 0.610943331861405, "turnover": 1.2766062888149592, "n_trades": 32}
distortion_0.74: {"cagr": 0.08462844279077886, "ann_vol": 0.113505526294948, "sharpe": 0.7727263587662635, "sharpe_excess": 0.7669065653096743, "max_drawdown": -0.1725112621864412, "total_return": 1.0754338182659176, "turnover": 0.8193021047439889, "n_trades": 32}
identity_distortion: {"cagr": 0.11909517718665463, "ann_vol": 0.1375695094270649, "sharpe": 0.8870005825282753, "sharpe_excess": 0.8816336772655802, "max_drawdown": -0.18545299788576086, "total_return": 1.7492957886662048, "turnover": 0.5425521723218167, "n_trades": 37}
friction_x2: {"cagr": 0.06797760651771512, "ann_vol": 0.10813207730127347, "sharpe": 0.66250595486192, "sharpe_excess": 0.6566426601463072, "max_drawdown": -0.2046113264597642, "total_return": 0.8060064311393993, "turnover": 1.2274314721794646, "n_trades": 31}
PARAM_COMBOS_TRIED: 7
RUN_STATUS: 已回测 · 待审
RESULTS_JSON: {"strategy": "1055_rank_dependent_predictable_forward_perfo", "data_range": {"start": "2009-01-02", "end": "2025-12-31", "oos_start": "2018-01-02"}, "is": {"cagr": 0.06863351791910688, "ann_vol": 0.10812549175607973, "sharpe": 0.6682191663567016, "sharpe_excess": 0.6623530120273946, "max_drawdown": -0.2030256640127196, "total_return": 0.816000343350691, "turnover": 1.2277437122888408, "n_trades": 31}, "oos": {"cagr": 0.05768812517862387, "ann_vol": 0.13662087224907055, "sharpe": 0.47942523241788004, "sharpe_excess": 0.30155988563842967, "max_drawdown": -0.3364796797254488, "total_return": 0.5645078322560224, "turnover": 1.0976913386123277, "n_trades": 26}, "full": {"cagr": 0.06347186950986972, "ann_vol": 0.12234174256959592, "sharpe": 0.5646155435901654, "sharpe_excess": 0.4684740170685114, "max_drawdown": -0.3364796797254489, "total_return": 1.841146760551772, "turnover": 1.166580166109358, "n_trades": 57}, "benchmark": {"cagr": 0.14653132514299494, "ann_vol": 0.17849929067361353, "sharpe": 0.8556945447748574, "sharpe_excess": 0.7893600251811222, "max_drawdown": -0.3368918857462415, "total_return": 9.178304877240114, "turnover": 0.07640313201212388, "n_trades": 68}}
```
