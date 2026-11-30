# backtest_results — 1000_portfolio_optimization_with_allocation_c

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C416；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1000_portfolio_optimization_with_allocation_c && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 23:08:26 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1000_portfolio_optimization_with_allocation_c/logs/run_20261128_230826.log
- 日志 sha256：a340b87de479158ae62711b6438856a0ca65c6e92a7fef46ce92a7a1c564d151
- 全样本 n_trades：352
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T19:45:51+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, explicit ex-date cash distributions
ROBUSTNESS (IS only)
  gamma_4: {"cagr": 0.04552863223368675, "ann_vol": 0.09745398694375285, "sharpe": 0.5057686157012823, "sharpe_excess": 0.37749999954923685, "max_drawdown": -0.1820856447629312, "total_return": 0.8634570171541476, "turnover": 4.107161628509444, "n_trades": 241}
  gamma_6: {"cagr": 0.048719522848848396, "ann_vol": 0.0850774797146863, "sharpe": 0.601837120566625, "sharpe_excess": 0.45486891491050735, "max_drawdown": -0.1272193760500172, "total_return": 0.9445585861989443, "turnover": 4.059757476839529, "n_trades": 272}
  lookback_315: {"cagr": 0.05300203973346429, "ann_vol": 0.08625019271461927, "sharpe": 0.642068817590544, "sharpe_excess": 0.4970749124941645, "max_drawdown": -0.15142726110188942, "total_return": 1.0585619928190062, "turnover": 3.85649160971814, "n_trades": 271}
  double_friction: {"cagr": 0.04512264364529606, "ann_vol": 0.09093232869983822, "sharpe": 0.530981898362916, "sharpe_excess": 0.3935015937422306, "max_drawdown": -0.15714282095388854, "total_return": 0.8533664586418339, "turnover": 4.04288269356643, "n_trades": 252}
IS: {"cagr": 0.04723643096101804, "ann_vol": 0.09091144194699474, "sharpe": 0.5533113702723828, "sharpe_excess": 0.41579774719844714, "max_drawdown": -0.1538411255465807, "total_return": 0.9064642847337299, "turnover": 4.043680311714394, "n_trades": 252}
OOS: {"cagr": 0.10812314288999714, "ann_vol": 0.09881202993097553, "sharpe": 1.0887250712083405, "sharpe_excess": 0.8161992213007079, "max_drawdown": -0.13633303227746296, "total_return": 1.0483701071124818, "turnover": 3.018319283963794, "n_trades": 100}
FULL: {"cagr": 0.06713948786301205, "ann_vol": 0.09362364876947507, "sharpe": 0.7410922380433012, "sharpe_excess": 0.5562331188253042, "max_drawdown": -0.1538411255465807, "total_return": 2.9051444511261235, "turnover": 3.7020873893518993, "n_trades": 352}
BENCHMARK: {"cagr": 0.0802606120309377, "ann_vol": 0.10689526968237016, "sharpe": 0.7757839505526362, "sharpe_excess": 0.6137339885864498, "max_drawdown": -0.3248940476494909, "total_return": 4.045473390553262, "turnover": 0.2690127897809215, "n_trades": 504}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1000_ portfolio_optimization_with_allocation_c", "data_range": ["2005-01-03", "2025-12-31"], "is": {"cagr": 0.04723643096101804, "ann_vol": 0.09091144194699474, "sharpe": 0.5533113702723828, "sharpe_excess": 0.41579774719844714, "max_drawdown": -0.1538411255465807, "total_return": 0.9064642847337299, "turnover": 4.043680311714394, "n_trades": 252}, "oos": {"cagr": 0.10812314288999714, "ann_vol": 0.09881202993097553, "sharpe": 1.0887250712083405, "sharpe_excess": 0.8161992213007079, "max_drawdown": -0.13633303227746296, "total_return": 1.0483701071124818, "turnover": 3.018319283963794, "n_trades": 100}, "full": {"cagr": 0.06713948786301205, "ann_vol": 0.09362364876947507, "sharpe": 0.7410922380433012, "sharpe_excess": 0.5562331188253042, "max_drawdown": -0.1538411255465807, "total_return": 2.9051444511261235, "turnover": 3.7020873893518993, "n_trades": 352}, "benchmark": {"cagr": 0.0802606120309377, "ann_vol": 0.10689526968237016, "sharpe": 0.7757839505526362, "sharpe_excess": 0.6137339885864498, "max_drawdown": -0.3248940476494909, "total_return": 4.045473390553262, "turnover": 0.2690127897809215, "n_trades": 504}}
```
