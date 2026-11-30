# backtest_results — 1007_time_consistent_asset_allocation_for_ris

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C426；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1007_time_consistent_asset_allocation_for_ris && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:48:49 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1007_time_consistent_asset_allocation_for_ris/logs/run_20261129_004849.log
- 日志 sha256：d730f08f705ee18df6d4dfa59b0c3cb6e829bfab73ff54643706311cff4baba8
- 全样本 n_trades：412
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:47:47.778224+00:00
DATA_SOURCE_FETCHED_AT yahoo: 2026-11-28T23:11:41.369226+00:00
DATA_SOURCE_FETCHED_AT fred: 2026-11-28T23:47:47.778224+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; total-return signals from ex-date distributions
ROBUSTNESS (IS ONLY):
  risk_aversion=0.2: {"cagr": 0.052632523267138964, "ann_vol": 0.12612054928269475, "sharpe": 0.4699478438901914, "sharpe_excess": 0.46391585826476917, "max_drawdown": -0.2347477877474471, "total_return": 0.5857176458759097, "turnover": 6.0292325471821195, "n_trades": 221}
  risk_aversion=0.3: {"cagr": 0.06270937669082755, "ann_vol": 0.11264962172723848, "sharpe": 0.5963770123515815, "sharpe_excess": 0.5895038854278805, "max_drawdown": -0.1660616541974409, "total_return": 0.7274924357831545, "turnover": 6.402765077434994, "n_trades": 265}
  single_stage: {"cagr": 0.06806586166334871, "ann_vol": 0.11520111965240487, "sharpe": 0.629361211984414, "sharpe_excess": 0.6225510375591481, "max_drawdown": -0.17454240548451427, "total_return": 0.8073482941892574, "turnover": 4.487968061664112, "n_trades": 244}
  cost_and_slippage_x2.0: {"cagr": 0.0600133879897744, "ann_vol": 0.11664740266874991, "sharpe": 0.5581131223680768, "sharpe_excess": 0.5514697091987517, "max_drawdown": -0.18107351313264797, "total_return": 0.6884990803245448, "turnover": 5.5891462839766115, "n_trades": 243}
STRATEGY_IS: {"cagr": 0.06594524766883425, "ann_vol": 0.11658784122227486, "sharpe": 0.6062120197411958, "sharpe_excess": 0.5995323006411414, "max_drawdown": -0.1723465883866372, "total_return": 0.7753496628127463, "turnover": 5.5919023317877, "n_trades": 243}
BENCHMARK_SPY_IS: {"cagr": 0.14770767500863458, "ann_vol": 0.16337716533105132, "sharpe": 0.9252244997331383, "sharpe_excess": 0.9194934676441141, "max_drawdown": -0.27131700309354856, "total_return": 2.4496044210458567, "turnover": 0.13068947876000134, "n_trades": 36}
STRATEGY_OOS: {"cagr": 0.055046295210494645, "ann_vol": 0.15832461700816744, "sharpe": 0.41764997509533086, "sharpe_excess": 0.2642114871534527, "max_drawdown": -0.2734444798853001, "total_return": 0.5335939902131255, "turnover": 4.238501525617028, "n_trades": 169}
BENCHMARK_SPY_OOS: {"cagr": 0.14200260669119835, "ann_vol": 0.19417660436756287, "sharpe": 0.7813459624686313, "sharpe_excess": 0.6561599378803359, "max_drawdown": -0.3368918857462406, "total_return": 1.8853106137330555, "turnover": 0.015454480839146262, "n_trades": 32}
STRATEGY_FULL: {"cagr": 0.06080552398496497, "ann_vol": 0.1377836696861871, "sharpe": 0.4974161975212207, "sharpe_excess": 0.4115439448026791, "max_drawdown": -0.2734444798852994, "total_return": 1.722665573416558, "turnover": 4.955398818876282, "n_trades": 412}
BENCHMARK_SPY_FULL: {"cagr": 0.14502104377045288, "ann_vol": 0.17850389576778153, "sharpe": 0.8482909630611434, "sharpe_excess": 0.781576747832419, "max_drawdown": -0.3368918857462406, "total_return": 8.953180249224143, "turnover": 0.07649453469572642, "n_trades": 68}
PARAM_COMBOS_TRIED: 5
LOOKAHEAD_CHECK: lagged opening-price sizing; delayed DTB3 and prior-close accrual; split-adjusted bars and ex-date distributions; identical IS schedule with and without OOS dates
RESULTS_JSON: {"strategy": "1007_time_consistent_asset_allocation_for_ris", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.06594524766883425, "ann_vol": 0.11658784122227486, "sharpe": 0.6062120197411958, "sharpe_excess": 0.5995323006411414, "max_drawdown": -0.1723465883866372, "total_return": 0.7753496628127463, "turnover": 5.5919023317877, "n_trades": 243}, "oos": {"cagr": 0.055046295210494645, "ann_vol": 0.15832461700816744, "sharpe": 0.41764997509533086, "sharpe_excess": 0.2642114871534527, "max_drawdown": -0.2734444798853001, "total_return": 0.5335939902131255, "turnover": 4.238501525617028, "n_trades": 169}, "full": {"cagr": 0.06080552398496497, "ann_vol": 0.1377836696861871, "sharpe": 0.4974161975212207, "sharpe_excess": 0.4115439448026791, "max_drawdown": -0.2734444798852994, "total_return": 1.722665573416558, "turnover": 4.955398818876282, "n_trades": 412}, "benchmark": {"cagr": 0.14502104377045288, "ann_vol": 0.17850389576778153, "sharpe": 0.8482909630611434, "sharpe_excess": 0.781576747832419, "max_drawdown": -0.3368918857462406, "total_return": 8.953180249224143, "turnover": 0.07649453469572642, "n_trades": 68}}
```
