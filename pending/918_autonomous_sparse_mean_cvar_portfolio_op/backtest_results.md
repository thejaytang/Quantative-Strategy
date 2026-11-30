# backtest_results — 918_autonomous_sparse_mean_cvar_portfolio_op

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C345；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/918_autonomous_sparse_mean_cvar_portfolio_op && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:10:59 CET；耗时：21s；退出码：0
- 日志路径：/workspace/investment-system/strategies/918_autonomous_sparse_mean_cvar_portfolio_op/logs/run_20261128_061059.log
- 日志 sha256：035ab97ccbd29135f973059828c37ca81379082b2ae51d3e505ad512032e6148
- 全样本 n_trades：868
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:08:04+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, delayed cash distributions; dividend- and split-adjusted Adj Close returns for signals and BIL
ROBUSTNESS (IS only)
  cardinality_3: {"cagr": 0.060295782662347364, "ann_vol": 0.09364058234176315, "sharpe": 0.6722098777781167, "sharpe_excess": 0.6275721958406182, "max_drawdown": -0.1267613860737956, "total_return": 0.7941829954259465, "turnover": 72.78522514028137, "n_trades": 454, "mean_support_overlap": 0.9611111111111111, "solver_time_limits": 0}
  cardinality_5: {"cagr": 0.0708305744018356, "ann_vol": 0.09143176075554747, "sharpe": 0.7943514007089592, "sharpe_excess": 0.748411682985101, "max_drawdown": -0.10137757330799091, "total_return": 0.9803222577500159, "turnover": 67.07372180515044, "n_trades": 566, "mean_support_overlap": 0.9979166666666667, "solver_time_limits": 0}
  confidence_0.975: {"cagr": 0.07962343676861283, "ann_vol": 0.08858128193743521, "sharpe": 0.909344067080404, "sharpe_excess": 0.8619141953180945, "max_drawdown": -0.08982635519002458, "total_return": 1.148794609892556, "turnover": 65.28687428028454, "n_trades": 548, "solver_time_limits": 0}
  high_friction: {"cagr": 0.05680327871532698, "ann_vol": 0.09102067902020876, "sharpe": 0.6526281235687468, "sharpe_excess": 0.6066824211784821, "max_drawdown": -0.10355681255503335, "total_return": 0.7360437293061, "turnover": 68.57005220159925, "n_trades": 540}
PARAM_COMBOS_TRIED: 5
OFFICIAL_SOLVER_TIME_LIMITS: IS=0 OOS=0
IS: {"cagr": 0.0713748273828787, "ann_vol": 0.0909359234890071, "sharpe": 0.8037772103810403, "sharpe_excess": 0.7576100037512824, "max_drawdown": -0.10029524492729014, "total_return": 0.9903943053072917, "turnover": 68.61914939305547, "n_trades": 540}
BENCHMARK_SPY_IS: {"cagr": 0.12396805976963021, "ann_vol": 0.1385185344633526, "sharpe": 0.9132659337247478, "sharpe_excess": 0.8827585167749747, "max_drawdown": -0.18130825857670063, "total_return": 2.211693408460864, "turnover": 0.9990007495003125, "n_trades": 1}
OOS: {"cagr": 0.11861436913700385, "ann_vol": 0.11538961255338302, "sharpe": 1.029373073519953, "sharpe_excess": 0.8025963826198546, "max_drawdown": -0.13803538852009334, "total_return": 0.9557334230911074, "turnover": 38.76719210205885, "n_trades": 328}
BENCHMARK_SPY_OOS: {"cagr": 0.13234213121316163, "ann_vol": 0.18249423601169107, "sharpe": 0.7726681814590854, "sharpe_excess": 0.6291834784715186, "max_drawdown": -0.30175332834232704, "total_return": 1.103823056942177, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.0888395557697561, "ann_vol": 0.1007929691497301, "sharpe": 0.895036593934709, "sharpe_excess": 0.771783868456664, "max_drawdown": -0.13803538852009345, "total_return": 2.892680668019673, "turnover": 107.38634149511432, "n_trades": 868}
BENCHMARK_SPY_FULL: {"cagr": 0.1270989754271672, "ann_vol": 0.1564317554719928, "sharpe": 0.8434308345247405, "sharpe_excess": 0.7638698785816412, "max_drawdown": -0.3017533283423268, "total_return": 5.7568346445491345, "turnover": 0.9990007495003125, "n_trades": 1}
RESULTS_JSON: {"strategy": "918_autonomous_sparse_mean_cvar_portfolio_op", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.0713748273828787, "ann_vol": 0.0909359234890071, "sharpe": 0.8037772103810403, "sharpe_excess": 0.7576100037512824, "max_drawdown": -0.10029524492729014, "total_return": 0.9903943053072917, "turnover": 68.61914939305547, "n_trades": 540}, "oos": {"cagr": 0.11861436913700385, "ann_vol": 0.11538961255338302, "sharpe": 1.029373073519953, "sharpe_excess": 0.8025963826198546, "max_drawdown": -0.13803538852009334, "total_return": 0.9557334230911074, "turnover": 38.76719210205885, "n_trades": 328}, "full": {"cagr": 0.0888395557697561, "ann_vol": 0.1007929691497301, "sharpe": 0.895036593934709, "sharpe_excess": 0.771783868456664, "max_drawdown": -0.13803538852009345, "total_return": 2.892680668019673, "turnover": 107.38634149511432, "n_trades": 868}, "benchmark": {"cagr": 0.1270989754271672, "ann_vol": 0.1564317554719928, "sharpe": 0.8434308345247405, "sharpe_excess": 0.7638698785816412, "max_drawdown": -0.3017533283423268, "total_return": 5.7568346445491345, "turnover": 0.9990007495003125, "n_trades": 1}}
```
