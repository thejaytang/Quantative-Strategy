# backtest_results — 1031_risk_aggregation_and_allocation_in_the_p

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C458；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1031_risk_aggregation_and_allocation_in_the_p && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 07:16:12 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1031_risk_aggregation_and_allocation_in_the_p/logs/run_20261129_071612.log
- 日志 sha256：6a20b65505a93624b8dccaa8d117e08751606c2fb2bba0877801df3e7382be03
- 全样本 n_trades：576
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T04:43:08+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-adjusted quotes; ex-date distributions
ROBUSTNESS (IS only)
lookback_sessions=400: {"cagr": 0.11143174499751218, "ann_vol": 0.1344334620851672, "sharpe": 0.8533806446766056, "sharpe_excess": 0.8350029370044907, "max_drawdown": -0.15955028505580182, "total_return": 1.583550024893801, "turnover": 0.29711128436067274, "n_trades": 324}
lookback_sessions=600: {"cagr": 0.11289703763041126, "ann_vol": 0.13451787418506836, "sharpe": 0.8627221527741973, "sharpe_excess": 0.8443496326712051, "max_drawdown": -0.15699710715835624, "total_return": 1.6143124837582268, "turnover": 0.2758595800959151, "n_trades": 324}
tail_fraction=0.04: {"cagr": 0.11303888359789571, "ann_vol": 0.13425708854254148, "sharpe": 0.8650874563538998, "sharpe_excess": 0.8466711652805584, "max_drawdown": -0.1584140041885881, "total_return": 1.6173076185403281, "turnover": 0.2952899761385674, "n_trades": 324}
tail_fraction=0.06: {"cagr": 0.11261482924985211, "ann_vol": 0.13438214464071072, "sharpe": 0.8615702241868125, "sharpe_excess": 0.8431706535051965, "max_drawdown": -0.15838159013958153, "total_return": 1.6083625970526154, "turnover": 0.2916494335042941, "n_trades": 324}
scenario_pairing=matched: {"cagr": 0.11349404786462336, "ann_vol": 0.133897492916316, "sharpe": 0.8701051805992409, "sharpe_excess": 0.851634267212553, "max_drawdown": -0.15877737403287395, "total_return": 1.6269391990614346, "turnover": 0.3195918506531382, "n_trades": 324}
FIRST_SIGNAL_CLOSE: 2009-12-31
FIRST_FILL_OPEN: 2010-01-04
OPEN_REBALANCES: 64
MIN_CASH: 0
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.1127215591035593, "ann_vol": 0.13434475457119782, "sharpe": 0.8624870171442167, "sharpe_excess": 0.8440829005607721, "max_drawdown": -0.1584073237031156, "total_return": 1.6106113991248714, "turnover": 0.2926873607075961, "n_trades": 324}
BENCHMARK IS: {"cagr": 0.10952175510927065, "ann_vol": 0.14516946556511753, "sharpe": 0.7887787830956599, "sharpe_excess": 0.7718295173529887, "max_drawdown": -0.18301500779222502, "total_return": 1.5439346907086642, "turnover": 0.2471159106380168, "n_trades": 324}
OOS: {"cagr": 0.13690352084278734, "ann_vol": 0.17917595286332375, "sharpe": 0.8061610689520957, "sharpe_excess": 0.6649620919936206, "max_drawdown": -0.3526811002632463, "total_return": 1.4500828948297144, "turnover": 0.2504203748278734, "n_trades": 252}
BENCHMARK OOS: {"cagr": 0.1469442812385764, "ann_vol": 0.1881226744680957, "sharpe": 0.8234371999882508, "sharpe_excess": 0.6889110699823529, "max_drawdown": -0.3619117881567959, "total_return": 1.6052603263626843, "turnover": 0.20790596016207713, "n_trades": 252}
FULL: {"cagr": 0.12323422395972194, "ann_vol": 0.15553262447950159, "sharpe": 0.8253458893120319, "sharpe_excess": 0.7453604790519776, "max_drawdown": -0.3526811002632466, "total_return": 5.396214334043381, "turnover": 0.27420080624728, "n_trades": 576}
BENCHMARK FULL: {"cagr": 0.12573683043419326, "ann_vol": 0.1653178276769267, "sharpe": 0.799531695308525, "sharpe_excess": 0.7242737157818574, "max_drawdown": -0.3619117881567959, "total_return": 5.627612122560979, "turnover": 0.22996642931653227, "n_trades": 576}
RESULTS_JSON: {"strategy": "1031_ risk_aggregation_and_allocation_in_the_p", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.1127215591035593, "ann_vol": 0.13434475457119782, "sharpe": 0.8624870171442167, "sharpe_excess": 0.8440829005607721, "max_drawdown": -0.1584073237031156, "total_return": 1.6106113991248714, "turnover": 0.2926873607075961, "n_trades": 324}, "oos": {"cagr": 0.13690352084278734, "ann_vol": 0.17917595286332375, "sharpe": 0.8061610689520957, "sharpe_excess": 0.6649620919936206, "max_drawdown": -0.3526811002632463, "total_return": 1.4500828948297144, "turnover": 0.2504203748278734, "n_trades": 252}, "full": {"cagr": 0.12323422395972194, "ann_vol": 0.15553262447950159, "sharpe": 0.8253458893120319, "sharpe_excess": 0.7453604790519776, "max_drawdown": -0.3526811002632466, "total_return": 5.396214334043381, "turnover": 0.27420080624728, "n_trades": 576}, "benchmark": {"name": "Quarterly equal weight, same sector ETFs", "is": {"cagr": 0.10952175510927065, "ann_vol": 0.14516946556511753, "sharpe": 0.7887787830956599, "sharpe_excess": 0.7718295173529887, "max_drawdown": -0.18301500779222502, "total_return": 1.5439346907086642, "turnover": 0.2471159106380168, "n_trades": 324}, "oos": {"cagr": 0.1469442812385764, "ann_vol": 0.1881226744680957, "sharpe": 0.8234371999882508, "sharpe_excess": 0.6889110699823529, "max_drawdown": -0.3619117881567959, "total_return": 1.6052603263626843, "turnover": 0.20790596016207713, "n_trades": 252}, "full": {"cagr": 0.12573683043419326, "ann_vol": 0.1653178276769267, "sharpe": 0.799531695308525, "sharpe_excess": 0.7242737157818574, "max_drawdown": -0.3619117881567959, "total_return": 5.627612122560979, "turnover": 0.22996642931653227, "n_trades": 576}}}
```
