# backtest_results — 920_precision_versus_shrinkage_a_comparative

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C347；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/920_precision_versus_shrinkage_a_comparative && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:09:53 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/920_precision_versus_shrinkage_a_comparative/logs/run_20261128_060953.log
- 日志 sha256：27312ad405472636b81badeba50435224e212cdb5d5c50870afa3bc116526bd3
- 全样本 n_trades：908
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:05:48.010477+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distribution reinvestment at open
CALIBRATION: alpha=0.01, validation dates end 2009-12-31, losses={"0.01": 3.907657361331974e-05, "0.025": 3.9235665344006255e-05, "0.05": 3.959054937010309e-05, "0.1": 4.0340664830451755e-05, "0.2": 4.218046381714254e-05}
PARAM_COMBOS_TRIED: 9
BENCHMARK: Ledoit-Wolf long-only minimum variance (same universe and execution)
IS: {"cagr": 0.12860172108906176, "ann_vol": 0.11090164751595584, "sharpe": 1.14662958362911, "sharpe_excess": 1.1408477677594888, "max_drawdown": -0.11493408245834458, "total_return": 1.6284527909523496, "turnover": 2.3004042929944135, "n_trades": 414}
OOS: {"cagr": 0.07154080163666743, "ann_vol": 0.15557563263228757, "sharpe": 0.5222523560562724, "sharpe_excess": 0.366108268127379, "max_drawdown": -0.32201751024826153, "total_return": 0.7356985054073975, "turnover": 2.522705589864633, "n_trades": 494}
FULL: {"cagr": 0.09971540759564435, "ann_vol": 0.13507802320729112, "sharpe": 0.7715380541522727, "sharpe_excess": 0.6795015803201597, "max_drawdown": -0.3220175102482614, "total_return": 3.5622015807899405, "turnover": 2.4114996975684724, "n_trades": 908}
BENCHMARK: {"cagr": 0.10433672903896829, "ann_vol": 0.135382694353853, "sharpe": 0.8010966247119342, "sharpe_excess": 0.709240213300805, "max_drawdown": -0.3248911363510014, "total_return": 3.878159126598402, "turnover": 2.2711809127121403, "n_trades": 1013}
ROBUSTNESS (IS ONLY): {"alpha_x0.65": {"cagr": 0.12878246454940712, "ann_vol": 0.11092060371252889, "sharpe": 1.1478967585766566, "sharpe_excess": 1.1421150057016582, "max_drawdown": -0.11502438993505615, "total_return": 1.6318171963838894, "turnover": 2.3221330603439037, "n_trades": 417}, "alpha_x1.5": {"cagr": 0.12837296001164034, "ann_vol": 0.11087684471673835, "sharpe": 1.1450322881888075, "sharpe_excess": 1.1392474800187322, "max_drawdown": -0.1148087092804082, "total_return": 1.6241999682422663, "turnover": 2.276228128947857, "n_trades": 414}, "friction_stress": {"cagr": 0.12730879610798573, "ann_vol": 0.11090632019223304, "sharpe": 1.1362457460882018, "sharpe_excess": 1.1304758536021955, "max_drawdown": -0.1150992459425908, "total_return": 1.6044954757718322, "turnover": 2.299403426621621, "n_trades": 414}}
RESULTS_JSON: {"strategy": "920_precision_versus_shrinkage_a_comparative", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.12860172108906176, "ann_vol": 0.11090164751595584, "sharpe": 1.14662958362911, "sharpe_excess": 1.1408477677594888, "max_drawdown": -0.11493408245834458, "total_return": 1.6284527909523496, "turnover": 2.3004042929944135, "n_trades": 414}, "oos": {"cagr": 0.07154080163666743, "ann_vol": 0.15557563263228757, "sharpe": 0.5222523560562724, "sharpe_excess": 0.366108268127379, "max_drawdown": -0.32201751024826153, "total_return": 0.7356985054073975, "turnover": 2.522705589864633, "n_trades": 494}, "full": {"cagr": 0.09971540759564435, "ann_vol": 0.13507802320729112, "sharpe": 0.7715380541522727, "sharpe_excess": 0.6795015803201597, "max_drawdown": -0.3220175102482614, "total_return": 3.5622015807899405, "turnover": 2.4114996975684724, "n_trades": 908}, "benchmark": {"cagr": 0.10433672903896829, "ann_vol": 0.135382694353853, "sharpe": 0.8010966247119342, "sharpe_excess": 0.709240213300805, "max_drawdown": -0.3248911363510014, "total_return": 3.878159126598402, "turnover": 2.2711809127121403, "n_trades": 1013}}
```
