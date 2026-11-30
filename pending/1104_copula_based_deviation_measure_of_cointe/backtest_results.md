# backtest_results — 1104_copula_based_deviation_measure_of_cointe

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C564；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1104_copula_based_deviation_measure_of_cointe && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:56:53 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1104_copula_based_deviation_measure_of_cointe/logs/run_20261129_145653.log
- 日志 sha256：a860c18822b117bd4f0fe586da2d31c6e23f159001367b10932ad309f9a21ee1
- 全样本 n_trades：373
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:54:42.434494+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (auto_adjust=False); cash distributions at ex-date close; causal total-return signals
ROBUSTNESS (IS ONLY)
IS default entry_tail=0.1: {"cagr": -0.0012341528038076754, "ann_vol": 0.022655134032140638, "sharpe": -0.043182222513872305, "sharpe_excess": -0.40572145547294325, "max_drawdown": -0.09701762509466871, "total_return": -0.015896783122362756, "turnover": 7.965659957132973, "n_trades": 315}
IS entry_tail=0.075: {"cagr": 0.0010304031420271809, "ann_vol": 0.021286252054178435, "sharpe": 0.05902507777005035, "sharpe_excess": -0.3268708025655847, "max_drawdown": -0.08586666418380973, "total_return": 0.013453518557832833, "turnover": 6.116765511397005, "n_trades": 242}
IS entry_tail=0.125: {"cagr": 0.0019333906587790661, "ann_vol": 0.025096143371552384, "sharpe": 0.08951285064863634, "sharpe_excess": -0.23795933819672002, "max_drawdown": -0.09802213011123595, "total_return": 0.025380562500668447, "turnover": 9.663551523928723, "n_trades": 383}
IS cost_and_slippage_multiplier=2.0: {"cagr": -0.005205294313540443, "ann_vol": 0.022707439734747883, "sharpe": -0.21847370791470253, "sharpe_excess": -0.5798560224113065, "max_drawdown": -0.12209677588768675, "total_return": -0.06547911029397269, "turnover": 7.966354177040692, "n_trades": 315}
LOOK_AHEAD_CHECK: IS targets and daily results equal their independently truncated runs
IS: {"cagr": -0.0012341528038076754, "ann_vol": 0.022655134032140638, "sharpe": -0.043182222513872305, "sharpe_excess": -0.40572145547294325, "max_drawdown": -0.09701762509466871, "total_return": -0.015896783122362756, "turnover": 7.965659957132973, "n_trades": 315}
BENCHMARK SPY IS: {"cagr": 0.1176421839483901, "ann_vol": 0.1579193047326708, "sharpe": 0.7836907113759624, "sharpe_excess": 0.7312399903225997, "max_drawdown": -0.30357442612750096, "total_return": 3.234344049955771, "turnover": 0.07702570732982132, "n_trades": 1}
OOS: {"cagr": -0.003022282073478655, "ann_vol": 0.03210786174543992, "sharpe": -0.07829593059239626, "sharpe_excess": -1.5012894256272706, "max_drawdown": -0.05286170026713477, "total_return": -0.006011551972814777, "turnover": 9.707116980409314, "n_trades": 58}
BENCHMARK SPY OOS: {"cagr": 0.18893120569718747, "ann_vol": 0.145485630552761, "sharpe": 1.2620648633344738, "sharpe_excess": 0.9464221009140771, "max_drawdown": -0.16838738601818248, "total_return": 0.41161729344616194, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": -0.0014723124727418213, "ann_vol": 0.024122484757487146, "sharpe": -0.049027613266698154, "sharpe_excess": -0.5959190340515601, "max_drawdown": -0.09701762509466871, "total_return": -0.021812770757236866, "turnover": 8.197423325554162, "n_trades": 373}
BENCHMARK SPY FULL: {"cagr": 0.12687739233706452, "ann_vol": 0.15630848680806447, "sharpe": 0.8427271391100483, "sharpe_excess": 0.7577237794815478, "max_drawdown": -0.30357442612750096, "total_return": 4.97727328731841, "turnover": 0.06677467204891721, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1104_copula_based_deviation_measure_of_cointe", "data_range": {"start": "2011-01-03", "end": "2025-12-31"}, "is": {"cagr": -0.0012341528038076754, "ann_vol": 0.022655134032140638, "sharpe": -0.043182222513872305, "sharpe_excess": -0.40572145547294325, "max_drawdown": -0.09701762509466871, "total_return": -0.015896783122362756, "turnover": 7.965659957132973, "n_trades": 315}, "oos": {"cagr": -0.003022282073478655, "ann_vol": 0.03210786174543992, "sharpe": -0.07829593059239626, "sharpe_excess": -1.5012894256272706, "max_drawdown": -0.05286170026713477, "total_return": -0.006011551972814777, "turnover": 9.707116980409314, "n_trades": 58}, "full": {"cagr": -0.0014723124727418213, "ann_vol": 0.024122484757487146, "sharpe": -0.049027613266698154, "sharpe_excess": -0.5959190340515601, "max_drawdown": -0.09701762509466871, "total_return": -0.021812770757236866, "turnover": 8.197423325554162, "n_trades": 373}, "benchmark": {"cagr": 0.12687739233706452, "ann_vol": 0.15630848680806447, "sharpe": 0.8427271391100483, "sharpe_excess": 0.7577237794815478, "max_drawdown": -0.30357442612750096, "total_return": 4.97727328731841, "turnover": 0.06677467204891721, "n_trades": 1}}
```
