# backtest_results — 781_a_krasnoselskii_mann_proximity_algorithm

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C318；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/781_a_krasnoselskii_mann_proximity_algorithm && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:48:56 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/781_a_krasnoselskii_mann_proximity_algorithm/logs/run_20261127_194856.log
- 日志 sha256：41ab5c4cc2c63aa6623da6a650116eef020fad4d5bbd0a9bf734ee91e9125c02
- 全样本 n_trades：1117
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:45:36+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted open and close, ex-date distributions reinvested at the open
ROBUSTNESS (IS only)
default: {"cagr": 0.041507775584532114, "ann_vol": 0.029667911052178933, "sharpe": 1.3857629169342482, "sharpe_excess": 1.3687437478406586, "max_drawdown": -0.043363530978991593, "total_return": 0.38385269804792843, "turnover": 1.5400828923404635, "n_trades": 545} rebalance_count=96 unattainable_band_count=0
lookback_16m: {"cagr": 0.04235538727715049, "ann_vol": 0.030319392990382464, "sharpe": 1.38346493505008, "sharpe_excess": 1.3678317111868985, "max_drawdown": -0.039164991785202274, "total_return": 0.3928746958327818, "turnover": 1.7717803414379056, "n_trades": 546} rebalance_count=96 unattainable_band_count=0
lookback_20m: {"cagr": 0.0407718794216676, "ann_vol": 0.029794711245421233, "sharpe": 1.3562662938833094, "sharpe_excess": 1.3389170097669933, "max_drawdown": -0.04493861206242289, "total_return": 0.3760613046871102, "turnover": 1.5130312288128815, "n_trades": 550} rebalance_count=96 unattainable_band_count=0
floor_0.02: {"cagr": 0.038792758814219175, "ann_vol": 0.02893451486634442, "sharpe": 1.3299192985632189, "sharpe_excess": 1.3127630021073835, "max_drawdown": -0.03822640950835465, "total_return": 0.355297184192473, "turnover": 1.1954051590368147, "n_trades": 541} rebalance_count=96 unattainable_band_count=0
floor_0.04: {"cagr": 0.04579072353312097, "ann_vol": 0.03176811481717941, "sharpe": 1.425383685508413, "sharpe_excess": 1.4088266622261643, "max_drawdown": -0.05583656287256844, "total_return": 0.42996957099610333, "turnover": 1.862771586050302, "n_trades": 542} rebalance_count=96 unattainable_band_count=0
no_return_band: {"cagr": 0.03536811357161396, "ann_vol": 0.02910459075031658, "sharpe": 1.208841314796384, "sharpe_excess": 1.1924639825155015, "max_drawdown": -0.04324229403294366, "total_return": 0.32001414969675257, "turnover": 1.09116758115125, "n_trades": 541} rebalance_count=96 unattainable_band_count=0
higher_cost: {"cagr": 0.04070495595855439, "ann_vol": 0.02967867442035851, "sharpe": 1.3592846521659008, "sharpe_excess": 1.3423356989856483, "max_drawdown": -0.043974352107971626, "total_return": 0.3753546515346955, "turnover": 1.5391334813026973, "n_trades": 545} rebalance_count=96 unattainable_band_count=0
PARAM_COMBOS_TRIED: 7
DEFAULT_REBALANCES: 192 UNATTAINABLE_BANDS: 1
LOOKAHEAD_CHECK: monthly close to delayed open; ex-date actions; split-consistent open and close; exact independent IS replay match
IS: {"cagr": 0.041507775584532114, "ann_vol": 0.029667911052178933, "sharpe": 1.3857629169342482, "sharpe_excess": 1.3687437478406586, "max_drawdown": -0.043363530978991593, "total_return": 0.38385269804792843, "turnover": 1.5400828923404635, "n_trades": 545}
OOS: {"cagr": 0.03569425060581133, "ann_vol": 0.04875062486292231, "sharpe": 0.7438393829071457, "sharpe_excess": 0.2455846443204782, "max_drawdown": -0.10276533428628565, "total_return": 0.32297095437218615, "turnover": 1.8335605106112793, "n_trades": 572}
FULL: {"cagr": 0.038598390179453546, "ann_vol": 0.040344154262131865, "sharpe": 0.9589708552987313, "sharpe_excess": 0.6516749354729645, "max_drawdown": -0.10276533428628731, "total_return": 0.8307969246469833, "turnover": 1.6867487696621857, "n_trades": 1117}
BENCHMARK (monthly equal weight): {"cagr": 0.05824858837998459, "ann_vol": 0.08423996327737518, "sharpe": 0.7143390374649514, "sharpe_excess": 0.5669063887104872, "max_drawdown": -0.18581161743764718, "total_return": 1.4695771803276614, "turnover": 0.3566390869780082, "n_trades": 1920}
RESULTS_JSON: {"strategy": "781_a_krasnoselskii_mann_proximity_algorithm", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.041507775584532114, "ann_vol": 0.029667911052178933, "sharpe": 1.3857629169342482, "sharpe_excess": 1.3687437478406586, "max_drawdown": -0.043363530978991593, "total_return": 0.38385269804792843, "turnover": 1.5400828923404635, "n_trades": 545}, "oos": {"cagr": 0.03569425060581133, "ann_vol": 0.04875062486292231, "sharpe": 0.7438393829071457, "sharpe_excess": 0.2455846443204782, "max_drawdown": -0.10276533428628565, "total_return": 0.32297095437218615, "turnover": 1.8335605106112793, "n_trades": 572}, "full": {"cagr": 0.038598390179453546, "ann_vol": 0.040344154262131865, "sharpe": 0.9589708552987313, "sharpe_excess": 0.6516749354729645, "max_drawdown": -0.10276533428628731, "total_return": 0.8307969246469833, "turnover": 1.6867487696621857, "n_trades": 1117}, "benchmark": {"cagr": 0.05824858837998459, "ann_vol": 0.08423996327737518, "sharpe": 0.7143390374649514, "sharpe_excess": 0.5669063887104872, "max_drawdown": -0.18581161743764718, "total_return": 1.4695771803276614, "turnover": 0.3566390869780082, "n_trades": 1920}}
```
