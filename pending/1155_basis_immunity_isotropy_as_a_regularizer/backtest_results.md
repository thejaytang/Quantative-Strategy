# backtest_results — 1155_basis_immunity_isotropy_as_a_regularizer

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C617；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1155_basis_immunity_isotropy_as_a_regularizer && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:58:46 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1155_basis_immunity_isotropy_as_a_regularizer/logs/run_20261129_155846.log
- 日志 sha256：17752ae1a0f99b47753f7cd746c206d21fafb0be49429f0eba0147d4592a26ed
- 全样本 n_trades：1728
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:57:04+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; explicit ex-date cash distributions
IS: {"cagr": -0.04412486254641235, "ann_vol": 0.04740473604565596, "sharpe": -0.9282042841704314, "sharpe_excess": -1.014442692585659, "max_drawdown": -0.36797641355746147, "total_return": -0.36273106400132193, "turnover": 5.911922865798148, "n_trades": 1080}
OOS: {"cagr": -0.02672504814735377, "ann_vol": 0.06779140648831945, "sharpe": -0.36567565997398976, "sharpe_excess": -0.750665470147553, "max_drawdown": -0.2572010866812118, "total_return": -0.14964549548335226, "turnover": 7.37299524933718, "n_trades": 648}
FULL: {"cagr": -0.03764100139408377, "ann_vol": 0.05591707913031191, "sharpe": -0.6581477341103668, "sharpe_excess": -0.878809996965529, "max_drawdown": -0.5225577082183009, "total_return": -0.4580954896849867, "turnover": 6.459461920066752, "n_trades": 1728}
BENCHMARK (SPY buy and hold): {"cagr": 0.12712012092143743, "ann_vol": 0.1564325855265397, "sharpe": 0.8435471741196621, "sharpe_excess": 0.7640016806312628, "max_drawdown": -0.30175328432630677, "total_return": 5.758859143184806, "turnover": 0.06258041749502982, "n_trades": 1}
BENCHMARK_IS: {"cagr": 0.12400179436689429, "ann_vol": 0.1385200582253983, "sharpe": 0.9134741791209717, "sharpe_excess": 0.8829685888762515, "max_drawdown": -0.1813081868342924, "total_return": 2.2126559606594363, "turnover": 0.10008887122416535, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.13234211607061375, "ann_vol": 0.18249421118923556, "sharpe": 0.772668188297737, "sharpe_excess": 0.6292156159904222, "max_drawdown": -0.301753284326307, "total_return": 1.1038228885851353, "turnover": 0.0, "n_trades": 0}
ALLOCATION_DIAGNOSTICS: {"scheduled_rebalances": 192, "isotropy_bound_active": 14, "negative_average_off_diagonal": 0, "fills_increasing_shorts": 597}
ROBUSTNESS (IS only)
BASE (tau=1.0): {"cagr": -0.04412486254641235, "ann_vol": 0.04740473604565596, "sharpe": -0.9282042841704314, "sharpe_excess": -1.014442692585659, "max_drawdown": -0.36797641355746147, "total_return": -0.36273106400132193, "turnover": 5.911922865798148, "n_trades": 1080}
ISOTROPY (tau=0.75): {"cagr": -0.043746930105583504, "ann_vol": 0.0471873830656364, "sharpe": -0.9243217151227712, "sharpe_excess": -1.010928654792688, "max_drawdown": -0.3654770591081221, "total_return": -0.36021096667460806, "turnover": 5.978986742028909, "n_trades": 1080, "isotropy_bound_active": 38}
ISOTROPY (tau=1.25): {"cagr": -0.044306074827050845, "ann_vol": 0.04747161199683461, "sharpe": -0.930822893903636, "sharpe_excess": -1.0169455581417202, "max_drawdown": -0.36917166707176574, "total_return": -0.36393623727594104, "turnover": 5.900786837373737, "n_trades": 1080, "isotropy_bound_active": 8}
ISOTROPY (tau=None): {"cagr": -0.044154871248613836, "ann_vol": 0.04747982667339679, "sharpe": -0.9273223682228162, "sharpe_excess": -1.013438263064177, "max_drawdown": -0.36817448788266915, "total_return": -0.36293078220358765, "turnover": 5.897438622057713, "n_trades": 1080, "isotropy_bound_active": 0}
EXECUTION COST (2x): {"cagr": -0.04803656087216679, "ann_vol": 0.04736292925053636, "sharpe": -1.015628122884978, "sharpe_excess": -1.1019198742361285, "max_drawdown": -0.3930834667401608, "total_return": -0.38829496702996247, "turnover": 5.905892111728716, "n_trades": 1080}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1155_basis_immunity_isotropy_as_a_regularizer", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": -0.04412486254641235, "ann_vol": 0.04740473604565596, "sharpe": -0.9282042841704314, "sharpe_excess": -1.014442692585659, "max_drawdown": -0.36797641355746147, "total_return": -0.36273106400132193, "turnover": 5.911922865798148, "n_trades": 1080}, "oos": {"cagr": -0.02672504814735377, "ann_vol": 0.06779140648831945, "sharpe": -0.36567565997398976, "sharpe_excess": -0.750665470147553, "max_drawdown": -0.2572010866812118, "total_return": -0.14964549548335226, "turnover": 7.37299524933718, "n_trades": 648}, "full": {"cagr": -0.03764100139408377, "ann_vol": 0.05591707913031191, "sharpe": -0.6581477341103668, "sharpe_excess": -0.878809996965529, "max_drawdown": -0.5225577082183009, "total_return": -0.4580954896849867, "turnover": 6.459461920066752, "n_trades": 1728}, "benchmark": {"cagr": 0.12712012092143743, "ann_vol": 0.1564325855265397, "sharpe": 0.8435471741196621, "sharpe_excess": 0.7640016806312628, "max_drawdown": -0.30175328432630677, "total_return": 5.758859143184806, "turnover": 0.06258041749502982, "n_trades": 1}}
```
