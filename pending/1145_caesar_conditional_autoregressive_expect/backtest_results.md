# backtest_results — 1145_caesar_conditional_autoregressive_expect

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C606；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1145_caesar_conditional_autoregressive_expect && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:50:20 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1145_caesar_conditional_autoregressive_expect/logs/run_20261129_155020.log
- 日志 sha256：d3e374c6da8a8c0b6d23865b63e1bd0b12e6a8a3f4deb1bd3524041ae1a26f20
- 全样本 n_trades：65
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:47:11.111664+00:00
DATA_SOURCE_TIMESTAMP: SPY 2026-11-29T14:47:10.836757+00:00
DATA_SOURCE_TIMESTAMP: BIL 2026-11-29T14:47:11.111664+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, forward total return using ex-date distributions
ROBUSTNESS (IS ONLY)
FIT_DIAGNOSTICS: alpha=0.050 fits=8 last_fit=2019-12-31 fallbacks_var_gap_joint=[0, 0, 0]
ROBUSTNESS_BASELINE: {"cagr": 0.0824605032739485, "ann_vol": 0.10973034021632684, "sharpe": 0.7772651806254774, "sharpe_excess": 0.6965146874719935, "max_drawdown": -0.14566634732842032, "total_return": 0.48520766700941453, "turnover": 6.2088956138152085, "n_trades": 31}
FIT_DIAGNOSTICS: alpha=0.040 fits=8 last_fit=2019-12-31 fallbacks_var_gap_joint=[0, 0, 0]
ROBUSTNESS_ALPHA_0.04: {"cagr": 0.07328383877110878, "ann_vol": 0.11258333872914644, "sharpe": 0.6847610367045025, "sharpe_excess": 0.6060884589095797, "max_drawdown": -0.1761493312183261, "total_return": 0.42340728099772984, "turnover": 6.60947146249265, "n_trades": 33}
FIT_DIAGNOSTICS: alpha=0.060 fits=8 last_fit=2019-12-31 fallbacks_var_gap_joint=[0, 0, 0]
ROBUSTNESS_ALPHA_0.06: {"cagr": 0.08373121791402793, "ann_vol": 0.11237714133003945, "sharpe": 0.7720261914155747, "sharpe_excess": 0.6931956309797684, "max_drawdown": -0.16094589360586875, "total_return": 0.49393177195869, "turnover": 6.609471462492651, "n_trades": 33}
ROBUSTNESS_THRESHOLD_0.85: {"cagr": 0.08698497378551417, "ann_vol": 0.10523311128285132, "sharpe": 0.845515331524518, "sharpe_excess": 0.7613606290952016, "max_drawdown": -0.14208490085214698, "total_return": 0.5164573986341188, "turnover": 7.010047311170092, "n_trades": 35}
ROBUSTNESS_THRESHOLD_0.95: {"cagr": 0.1012206924890191, "ann_vol": 0.12381299099922621, "sharpe": 0.8409678141725965, "sharpe_excess": 0.7692209448580876, "max_drawdown": -0.17574972894549445, "total_return": 0.6182271406935214, "turnover": 2.6037129757182393, "n_trades": 13}
ROBUSTNESS_COST_2X: {"cagr": 0.08044581914552307, "ann_vol": 0.10968304552914833, "sharpe": 0.7605640890473472, "sharpe_excess": 0.6797814070264058, "max_drawdown": -0.14771428972430178, "total_return": 0.4714593742691806, "turnover": 6.207934760315071, "n_trades": 31}
FIT_DIAGNOSTICS: alpha=0.050 fits=8 last_fit=2019-12-31 fallbacks_var_gap_joint=[0, 0, 0]
LOOKAHEAD_CHECK: close signals lagged to the open; open-only sizing; ex-date adjustments; no release-lag inputs; IS fitted coefficients frozen for OOS; IS path identical with OOS data removed
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.0824605032739485, "ann_vol": 0.10973034021632684, "sharpe": 0.7772651806254774, "sharpe_excess": 0.6965146874719935, "max_drawdown": -0.14566634732842032, "total_return": 0.48520766700941453, "turnover": 6.2088956138152085, "n_trades": 31}
OOS: {"cagr": 0.1445338909361229, "ann_vol": 0.1459712753945428, "sharpe": 0.9981948446291001, "sharpe_excess": 0.8188995132184506, "max_drawdown": -0.2756860429202054, "total_return": 1.2430622649515581, "turnover": 5.680845556906998, "n_trades": 34}
FULL: {"cagr": 0.11587293761482464, "ann_vol": 0.13073132418028718, "sharpe": 0.9043668022121205, "sharpe_excess": 0.7644314195210324, "max_drawdown": -0.27568604292020527, "total_return": 2.331413273485596, "turnover": 5.9210071518421135, "n_trades": 65}
BENCHMARK: {"symbol": "SPY", "cagr": 0.1340484013615948, "ann_vol": 0.17790043037845174, "sharpe": 0.7964476202555856, "sharpe_excess": 0.6935149227455205, "max_drawdown": -0.3371726392350439, "total_return": 2.977834825417611, "turnover": 0.09107896516132351, "n_trades": 1}
BENCHMARK_IS: {"cagr": 0.11481948057769054, "ann_vol": 0.13424279852735846, "sharpe": 0.877074610769333, "sharpe_excess": 0.8109734158259405, "max_drawdown": -0.19348907078015165, "total_return": 0.7204739687137145, "turnover": 0.20025788365359365, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.1503430126802685, "ann_vol": 0.20744354589605313, "sharpe": 0.7793240044371111, "sharpe_excess": 0.653093025230372, "max_drawdown": -0.33717263923504415, "total_return": 1.3120575479509329, "turnover": 0.0, "n_trades": 0}
RESULTS_JSON: {"strategy": "1145_caesar_conditional_autoregressive_expect", "data_range": {"start": "2015-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.0824605032739485, "ann_vol": 0.10973034021632684, "sharpe": 0.7772651806254774, "sharpe_excess": 0.6965146874719935, "max_drawdown": -0.14566634732842032, "total_return": 0.48520766700941453, "turnover": 6.2088956138152085, "n_trades": 31}, "oos": {"cagr": 0.1445338909361229, "ann_vol": 0.1459712753945428, "sharpe": 0.9981948446291001, "sharpe_excess": 0.8188995132184506, "max_drawdown": -0.2756860429202054, "total_return": 1.2430622649515581, "turnover": 5.680845556906998, "n_trades": 34}, "full": {"cagr": 0.11587293761482464, "ann_vol": 0.13073132418028718, "sharpe": 0.9043668022121205, "sharpe_excess": 0.7644314195210324, "max_drawdown": -0.27568604292020527, "total_return": 2.331413273485596, "turnover": 5.9210071518421135, "n_trades": 65}, "benchmark": {"symbol": "SPY", "cagr": 0.1340484013615948, "ann_vol": 0.17790043037845174, "sharpe": 0.7964476202555856, "sharpe_excess": 0.6935149227455205, "max_drawdown": -0.3371726392350439, "total_return": 2.977834825417611, "turnover": 0.09107896516132351, "n_trades": 1}}
```
