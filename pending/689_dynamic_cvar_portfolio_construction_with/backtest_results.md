# backtest_results — 689_dynamic_cvar_portfolio_construction_with

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C260；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/689_dynamic_cvar_portfolio_construction_with && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:13:07 CET；耗时：65s；退出码：0
- 日志路径：/workspace/investment-system/strategies/689_dynamic_cvar_portfolio_construction_with/logs/run_20261127_191307.log
- 日志 sha256：5dd58f1c772208dafcf63f9aecf65b3289e210f2d7d877903487791698f2eaa9
- 全样本 n_trades：1138
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:08:19+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC and explicit cash distributions
ROBUSTNESS (IS only)
IS default 2009-01-02..2016-12-30 {"cagr": 0.13199711243243062, "ann_vol": 0.13188572122292355, "sharpe": 1.0063283466301094, "sharpe_excess": 1.0045663797413167, "max_drawdown": -0.24716480753543746, "total_return": 1.6936130560497933, "turnover": 3.932200577094615, "n_trades": 489}
IS factors=2 2009-01-02..2016-12-30 {"cagr": 0.12957893503214857, "ann_vol": 0.1303711115736853, "sharpe": 1.0000716479676208, "sharpe_excess": 0.9981810791823282, "max_drawdown": -0.2209862838561626, "total_return": 1.6479678374165099, "turnover": 3.8221703931688054, "n_trades": 504}
IS factors=4 2009-01-02..2016-12-30 {"cagr": 0.1387735520023594, "ann_vol": 0.1321126825399898, "sharpe": 1.0500042138669492, "sharpe_excess": 1.0482384748106566, "max_drawdown": -0.22363296552253276, "total_return": 1.825212123534555, "turnover": 3.7442422806227986, "n_trades": 496}
IS cvar_confidence=0.94 2009-01-02..2016-12-30 {"cagr": 0.13140456518129118, "ann_vol": 0.13184092507525835, "sharpe": 1.0026486247637938, "sharpe_excess": 1.0008831316641196, "max_drawdown": -0.2445117813311889, "total_return": 1.6823650084914448, "turnover": 3.9087867493957464, "n_trades": 498}
IS cvar_confidence=0.96 2009-01-02..2016-12-30 {"cagr": 0.13240837638541136, "ann_vol": 0.13190906935182786, "sharpe": 1.0089269606334932, "sharpe_excess": 1.0071576288330026, "max_drawdown": -0.24513428282653849, "total_return": 1.7014441263732127, "turnover": 3.9810290900787497, "n_trades": 489}
IS paired block bootstrap 2009-01-02..2016-12-30 {"cagr": 0.13960529452684245, "ann_vol": 0.13213197415199418, "sharpe": 1.0553975439358663, "sharpe_excess": 1.0536760719323992, "max_drawdown": -0.2107142023534435, "total_return": 1.8417458470376347, "turnover": 3.7162339729321, "n_trades": 486}
EXECUTION: signal 2008-12-31 close, first fill 2009-01-02 open, lag 1 session(s), cost 2 bps and slippage 3 bps per side
PARAM_COMBOS_TRIED: 6
IS 2009-01-02..2016-12-30 {"cagr": 0.13199711243243062, "ann_vol": 0.13188572122292355, "sharpe": 1.0063283466301094, "sharpe_excess": 1.0045663797413167, "max_drawdown": -0.24716480753543746, "total_return": 1.6936130560497933, "turnover": 3.932200577094615, "n_trades": 489}
OOS 2017-01-03..2025-12-31 {"cagr": 0.12194160181580127, "ann_vol": 0.15042579449846016, "sharpe": 0.8404340889544513, "sharpe_excess": 0.6916097649042823, "max_drawdown": -0.2989373404624388, "total_return": 1.8089402451006653, "turnover": 4.884846084844793, "n_trades": 649}
FULL 2009-01-02..2025-12-31 {"cagr": 0.1266665801786948, "ann_vol": 0.14197907833771906, "sharpe": 0.9113246558693457, "sharpe_excess": 0.8273023294194346, "max_drawdown": -0.2989373404624388, "total_return": 6.566198117866882, "turnover": 4.436149159538698, "n_trades": 1138}
BENCHMARK monthly equal weight 2009-01-02..2025-12-31 {"cagr": 0.13330658161105746, "ann_vol": 0.1731754183147193, "sharpe": 0.8096404018157889, "sharpe_excess": 0.7408386448300914, "max_drawdown": -0.3660393680909054, "total_return": 7.359507098886509, "turnover": 0.34488413876214224, "n_trades": 1836}
RUN_STATUS: 已回测 | 确有交易（模拟成交） | 待审
RESULTS_JSON: {"strategy": "689_dynamic_cvar_portfolio_construction_with", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.13199711243243062, "ann_vol": 0.13188572122292355, "sharpe": 1.0063283466301094, "sharpe_excess": 1.0045663797413167, "max_drawdown": -0.24716480753543746, "total_return": 1.6936130560497933, "turnover": 3.932200577094615, "n_trades": 489}, "oos": {"cagr": 0.12194160181580127, "ann_vol": 0.15042579449846016, "sharpe": 0.8404340889544513, "sharpe_excess": 0.6916097649042823, "max_drawdown": -0.2989373404624388, "total_return": 1.8089402451006653, "turnover": 4.884846084844793, "n_trades": 649}, "full": {"cagr": 0.1266665801786948, "ann_vol": 0.14197907833771906, "sharpe": 0.9113246558693457, "sharpe_excess": 0.8273023294194346, "max_drawdown": -0.2989373404624388, "total_return": 6.566198117866882, "turnover": 4.436149159538698, "n_trades": 1138}, "benchmark": {"cagr": 0.13330658161105746, "ann_vol": 0.1731754183147193, "sharpe": 0.8096404018157889, "sharpe_excess": 0.7408386448300914, "max_drawdown": -0.3660393680909054, "total_return": 7.359507098886509, "turnover": 0.34488413876214224, "n_trades": 1836}}
```
