# backtest_results — 1083_a_nonlinear_target_factor_model_with_att

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C543；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1083_a_nonlinear_target_factor_model_with_att && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:27:47 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1083_a_nonlinear_target_factor_model_with_att/logs/run_20261129_142747.log
- 日志 sha256：268070b2cc9c9adcb54be34154bd0cfe45bc3f870286e0b1717b8186a833eb77
- 全样本 n_trades：229
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:25:59.567352+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, forward total return with ex-date open reinvestment
ROBUSTNESS (IS only)
fixed_recency_only: {"cagr": 0.05364956864169956, "ann_vol": 0.13674684612509735, "sharpe": 0.4509808934019593, "sharpe_excess": 0.39211179275970115, "max_drawdown": -0.26942329332448567, "total_return": 0.3680031515689164, "turnover": 4.858871777176048, "n_trades": 117}
temperature_0.75: {"cagr": 0.04600820484949453, "ann_vol": 0.14548265441062258, "sharpe": 0.38235775138985933, "sharpe_excess": 0.3269815112819483, "max_drawdown": -0.2730539202647271, "total_return": 0.3095829934871712, "turnover": 2.971755700476343, "n_trades": 105}
temperature_1.25: {"cagr": 0.044693869086831706, "ann_vol": 0.14469778248106616, "sharpe": 0.37495551941048816, "sharpe_excess": 0.31928434743081463, "max_drawdown": -0.27333820785807283, "total_return": 0.2997472961876817, "turnover": 3.3687783367363866, "n_trades": 111}
friction_x2: {"cagr": 0.04345067443598771, "ann_vol": 0.1448710197830471, "sharpe": 0.36645679221240113, "sharpe_excess": 0.3108546578307207, "max_drawdown": -0.2722929203654576, "total_return": 0.2905006966091186, "turnover": 3.19522557789646, "n_trades": 113}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: identical IS paths with and without later inputs; lagged contexts and resolved labels
IS: {"cagr": 0.04511961700726119, "ann_vol": 0.14486654928679296, "sharpe": 0.37749663413437134, "sharpe_excess": 0.32188813388379656, "max_drawdown": -0.2722817811879067, "total_return": 0.3029265739573659, "turnover": 3.195785382815238, "n_trades": 113}
OOS: {"cagr": 0.12166799231689596, "ann_vol": 0.1021150398491014, "sharpe": 1.1755131485249053, "sharpe_excess": 0.875815420125356, "max_drawdown": -0.14606064296258647, "total_return": 0.7714637269175901, "turnover": 4.582136136126561, "n_trades": 116}
FULL: {"cagr": 0.0791816721378229, "ann_vol": 0.12725651387709125, "sharpe": 0.662739431090892, "sharpe_excess": 0.5189965691209356, "max_drawdown": -0.2722817811879067, "total_return": 1.3080871646024979, "turnover": 3.824805699303203, "n_trades": 229}
BENCHMARK (SPY): {"is": {"cagr": 0.12581248610171958, "ann_vol": 0.18336853120340835, "sharpe": 0.7386234028726049, "sharpe_excess": 0.6946859746112987, "max_drawdown": -0.33722737548691073, "total_return": 1.0351299030152528, "turnover": 0.16669362208372981, "n_trades": 1}, "oos": {"cagr": 0.14400714823911853, "ann_vol": 0.1711585172459654, "sharpe": 0.8715827010666354, "sharpe_excess": 0.6925012240201219, "max_drawdown": -0.2449234010504291, "total_return": 0.9542692126189223, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13403169615236066, "ann_vol": 0.17790117490885352, "sharpe": 0.796362246173116, "sharpe_excess": 0.6934515925862155, "max_drawdown": -0.33722737548691073, "total_return": 2.977191713142876, "turnover": 0.09106076029230505, "n_trades": 1}}
已回测
RESULTS_JSON: {"strategy": "1083_ a_nonlinear_target_factor_model_with_att", "data_range": ["2015-01-02", "2025-12-31"], "is": {"cagr": 0.04511961700726119, "ann_vol": 0.14486654928679296, "sharpe": 0.37749663413437134, "sharpe_excess": 0.32188813388379656, "max_drawdown": -0.2722817811879067, "total_return": 0.3029265739573659, "turnover": 3.195785382815238, "n_trades": 113}, "oos": {"cagr": 0.12166799231689596, "ann_vol": 0.1021150398491014, "sharpe": 1.1755131485249053, "sharpe_excess": 0.875815420125356, "max_drawdown": -0.14606064296258647, "total_return": 0.7714637269175901, "turnover": 4.582136136126561, "n_trades": 116}, "full": {"cagr": 0.0791816721378229, "ann_vol": 0.12725651387709125, "sharpe": 0.662739431090892, "sharpe_excess": 0.5189965691209356, "max_drawdown": -0.2722817811879067, "total_return": 1.3080871646024979, "turnover": 3.824805699303203, "n_trades": 229}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12581248610171958, "ann_vol": 0.18336853120340835, "sharpe": 0.7386234028726049, "sharpe_excess": 0.6946859746112987, "max_drawdown": -0.33722737548691073, "total_return": 1.0351299030152528, "turnover": 0.16669362208372981, "n_trades": 1}, "oos": {"cagr": 0.14400714823911853, "ann_vol": 0.1711585172459654, "sharpe": 0.8715827010666354, "sharpe_excess": 0.6925012240201219, "max_drawdown": -0.2449234010504291, "total_return": 0.9542692126189223, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13403169615236066, "ann_vol": 0.17790117490885352, "sharpe": 0.796362246173116, "sharpe_excess": 0.6934515925862155, "max_drawdown": -0.33722737548691073, "total_return": 2.977191713142876, "turnover": 0.09106076029230505, "n_trades": 1}}}
```
