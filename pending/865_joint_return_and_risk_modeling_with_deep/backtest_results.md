# backtest_results — 865_joint_return_and_risk_modeling_with_deep

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C535；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/865_joint_return_and_risk_modeling_with_deep && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:39:18 CET；耗时：29s；退出码：0
- 日志路径：/workspace/investment-system/strategies/865_joint_return_and_risk_modeling_with_deep/logs/run_20261128_043918.log
- 日志 sha256：2adccfcbc9b30da9e987f6b93b662074fc88377ae0ba90212ecf480dc8779f3c
- 全样本 n_trades：649
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:28:53.248267+00:00
PRICE_ADJUSTMENT: Yahoo Adj Close total return; split-adjusted Open/Close for execution with separate ex-date distributions
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.32445348781168337, "ann_vol": 0.19802191544401918, "sharpe": 1.5189411028153343, "sharpe_excess": 1.4617709185378007, "max_drawdown": -0.3053207145983402, "total_return": 2.06686053781741, "turnover": 10.856932640998886, "n_trades": 351}
lookback_15: {"cagr": 0.37146768598659574, "ann_vol": 0.1932493355389574, "sharpe": 1.7322882196532399, "sharpe_excess": 1.6738868583991564, "max_drawdown": -0.2610295203806068, "total_return": 2.5245944728516823, "turnover": 10.976075312094153, "n_trades": 352}
lookback_25: {"cagr": 0.3040639917255552, "ann_vol": 0.19296493596731285, "sharpe": 1.4730852746531629, "sharpe_excess": 1.4144378195386262, "max_drawdown": -0.2673988757768534, "total_return": 1.8828563785436239, "turnover": 10.072713782272055, "n_trades": 336}
friction_x2: {"cagr": 0.3101735021208054, "ann_vol": 0.19832193898475695, "sharpe": 1.46223159642804, "sharpe_excess": 1.4051561748347863, "max_drawdown": -0.307279464121638, "total_return": 1.9370982549646216, "turnover": 10.845658084549125, "n_trades": 351}
LOOK_AHEAD_CHECK: completed labels only, close-to-next-open lag, open-only sizing, ex-date recognition with delayed cash, split-adjusted units, exact IS prefix match
PARAM_COMBOS_TRIED: 4
已回测 | 确有交易 | 待审查
IS: {"cagr": 0.32445348781168337, "ann_vol": 0.19802191544401918, "sharpe": 1.5189411028153343, "sharpe_excess": 1.4617709185378007, "max_drawdown": -0.3053207145983402, "total_return": 2.06686053781741, "turnover": 10.856932640998886, "n_trades": 351}
OOS: {"cagr": 0.1851379372597728, "ann_vol": 0.30586800971585915, "sharpe": 0.7088614675351425, "sharpe_excess": 0.65318584146072, "max_drawdown": -0.34991799646282673, "total_return": 0.9981935041880465, "turnover": 16.150405180461096, "n_trades": 298}
FULL: {"cagr": 0.2521072021431885, "ann_vol": 0.25817163438879487, "sharpe": 1.0006765420279642, "sharpe_excess": 0.9456836325765424, "max_drawdown": -0.3499179964628266, "total_return": 5.128180804917441, "turnover": 13.532324519949523, "n_trades": 649}
BENCHMARK: {"name": "Same-universe monthly equal weight", "cagr": 0.31685230226619, "ann_vol": 0.24864644194954708, "sharpe": 1.2323816419929774, "sharpe_excess": 1.1751888971858349, "max_drawdown": -0.3729694170135335, "total_return": 8.2020840132815, "turnover": 0.7628860225515224, "n_trades": 970}
RESULTS_JSON: {"strategy": "865_joint_return_and_risk_modeling_with_deep", "data_range": ["2016-01-05", "2024-01-31"], "is": {"cagr": 0.32445348781168337, "ann_vol": 0.19802191544401918, "sharpe": 1.5189411028153343, "sharpe_excess": 1.4617709185378007, "max_drawdown": -0.3053207145983402, "total_return": 2.06686053781741, "turnover": 10.856932640998886, "n_trades": 351}, "oos": {"cagr": 0.1851379372597728, "ann_vol": 0.30586800971585915, "sharpe": 0.7088614675351425, "sharpe_excess": 0.65318584146072, "max_drawdown": -0.34991799646282673, "total_return": 0.9981935041880465, "turnover": 16.150405180461096, "n_trades": 298}, "full": {"cagr": 0.2521072021431885, "ann_vol": 0.25817163438879487, "sharpe": 1.0006765420279642, "sharpe_excess": 0.9456836325765424, "max_drawdown": -0.3499179964628266, "total_return": 5.128180804917441, "turnover": 13.532324519949523, "n_trades": 649}, "benchmark": {"name": "Same-universe monthly equal weight", "cagr": 0.31685230226619, "ann_vol": 0.24864644194954708, "sharpe": 1.2323816419929774, "sharpe_excess": 1.1751888971858349, "max_drawdown": -0.3729694170135335, "total_return": 8.2020840132815, "turnover": 0.7628860225515224, "n_trades": 970}}
```
