# backtest_results — 981_sparse_spanning_portfolios_and_under_div

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C393；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/981_sparse_spanning_portfolios_and_under_div && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 17:06:45 CET；耗时：65s；退出码：0
- 日志路径：/workspace/investment-system/strategies/981_sparse_spanning_portfolios_and_under_div/logs/run_20261128_170645.log
- 日志 sha256：2e4cf1e497d96a88674b266364e57d80b05396a5a0c87f37dde281f74d463ca8
- 全样本 n_trades：615
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:24:50+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC plus ex-date cash distributions
ROBUSTNESS (IS only; default parameters fixed in config)
  cap_3 {"cagr": 0.05201358264193989, "ann_vol": 0.14347445953794358, "sharpe": 0.4253291085075293, "sharpe_excess": 0.4279444059400411, "max_drawdown": -0.19653369858788983, "total_return": 0.35504372632138415, "turnover": 4.160294199164852, "n_trades": 233}
  cap_5 {"cagr": 0.06361711088873712, "ann_vol": 0.14345451189296163, "sharpe": 0.5018502278585656, "sharpe_excess": 0.504398957041435, "max_drawdown": -0.19736804285353915, "total_return": 0.4471025558749919, "turnover": 2.877907335585243, "n_trades": 249}
  lookback_108 {"cagr": 0.07405006551559778, "ann_vol": 0.14031837684235818, "sharpe": 0.5794749195060012, "sharpe_excess": 0.5819207289616396, "max_drawdown": -0.16971788834323775, "total_return": 0.5342669475759698, "turnover": 2.9378933782795786, "n_trades": 229}
  lookback_132 {"cagr": 0.04897626955954748, "ann_vol": 0.14362785826136457, "sharpe": 0.4049082784019928, "sharpe_excess": 0.40749103956266763, "max_drawdown": -0.1927852632057705, "total_return": 0.33176983595981246, "turnover": 3.461908230332297, "n_trades": 278}
  higher_cost {"cagr": 0.05151790819007207, "ann_vol": 0.14372808375794988, "sharpe": 0.42155753199896223, "sharpe_excess": 0.42418074421050633, "max_drawdown": -0.2009282799384734, "total_return": 0.35122257556113445, "turnover": 2.927197576528634, "n_trades": 248}
IS {"cagr": 0.06391966861169363, "ann_vol": 0.14344043190981134, "sharpe": 0.503869197043063, "sharpe_excess": 0.5064197449496429, "max_drawdown": -0.19736804285353904, "total_return": 0.44957090741459105, "turnover": 2.9306314777027667, "n_trades": 248}
SPY IS {"cagr": 0.12157413039482035, "ann_vol": 0.14980752445768777, "sharpe": 0.8410894425679293, "sharpe_excess": 0.8431943859720042, "max_drawdown": -0.18609126753771343, "total_return": 0.9887145037560281, "turnover": 0.16622252711010263, "n_trades": 1}
OOS {"cagr": 0.14130558539737348, "ann_vol": 0.19459723244505214, "sharpe": 0.7769626850317017, "sharpe_excess": 0.662037326284115, "max_drawdown": -0.32973363416462076, "total_return": 2.275297629871642, "turnover": 1.858415973139714, "n_trades": 367}
SPY OOS {"cagr": 0.15072523821057704, "ann_vol": 0.18479973952999043, "sharpe": 0.8525462017478556, "sharpe_excess": 0.7314524674643001, "max_drawdown": -0.3369981365621446, "total_return": 2.5260871282387924, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.10967295061676685, "ann_vol": 0.17590922148649407, "sharpe": 0.6799066646552205, "sharpe_excess": 0.6045309707036903, "max_drawdown": -0.32973363416462087, "total_return": 3.7477761573858617, "turnover": 2.2876432827606603, "n_trades": 615}
SPY FULL {"cagr": 0.13896566267516075, "ann_vol": 0.1716319121517122, "sharpe": 0.8443695695078581, "sharpe_excess": 0.766971261963048, "max_drawdown": -0.3369981365621444, "total_return": 6.012380613435943, "turnover": 0.06654189181767099, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "981_sparse_spanning_portfolios_and_under_div", "data_range": {"start": "2011-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.06391966861169363, "ann_vol": 0.14344043190981134, "sharpe": 0.503869197043063, "sharpe_excess": 0.5064197449496429, "max_drawdown": -0.19736804285353904, "total_return": 0.44957090741459105, "turnover": 2.9306314777027667, "n_trades": 248}, "oos": {"cagr": 0.14130558539737348, "ann_vol": 0.19459723244505214, "sharpe": 0.7769626850317017, "sharpe_excess": 0.662037326284115, "max_drawdown": -0.32973363416462076, "total_return": 2.275297629871642, "turnover": 1.858415973139714, "n_trades": 367}, "full": {"cagr": 0.10967295061676685, "ann_vol": 0.17590922148649407, "sharpe": 0.6799066646552205, "sharpe_excess": 0.6045309707036903, "max_drawdown": -0.32973363416462087, "total_return": 3.7477761573858617, "turnover": 2.2876432827606603, "n_trades": 615}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12157413039482035, "ann_vol": 0.14980752445768777, "sharpe": 0.8410894425679293, "sharpe_excess": 0.8431943859720042, "max_drawdown": -0.18609126753771343, "total_return": 0.9887145037560281, "turnover": 0.16622252711010263, "n_trades": 1}, "oos": {"cagr": 0.15072523821057704, "ann_vol": 0.18479973952999043, "sharpe": 0.8525462017478556, "sharpe_excess": 0.7314524674643001, "max_drawdown": -0.3369981365621446, "total_return": 2.5260871282387924, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13896566267516075, "ann_vol": 0.1716319121517122, "sharpe": 0.8443695695078581, "sharpe_excess": 0.766971261963048, "max_drawdown": -0.3369981365621444, "total_return": 6.012380613435943, "turnover": 0.06654189181767099, "n_trades": 1}}}
```
