# backtest_results — 661_onflow_a_model_free_online_portfolio_all

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C238；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/661_onflow_a_model_free_online_portfolio_all && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:01:29 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/661_onflow_a_model_free_online_portfolio_all/logs/run_20261127_190129.log
- 日志 sha256：96e4240bae857996aadcd98c2bcd049b86f1419b2be869120393235cc3702b27
- 全样本 n_trades：20120
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:59:09+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distribution reinvestment at open
ROBUSTNESS: in-sample observations only
  tau=0.025, cost_bps=5, slippage_bps=2 {"cagr": 0.11211231859146653, "ann_vol": 0.09549807844414117, "sharpe": 1.1606968427842639, "sharpe_excess": 1.116089245776928, "max_drawdown": -0.13035326727096552, "total_return": 1.8890429291453121, "turnover": 1.5174730656900741, "n_trades": 12580}
  tau=0.075, cost_bps=5, slippage_bps=2 {"cagr": 0.11215848364292258, "ann_vol": 0.09557721636209691, "sharpe": 1.1602496692653665, "sharpe_excess": 1.1156798046883611, "max_drawdown": -0.13092739617676474, "total_return": 1.8902405235227953, "turnover": 1.5075614806145472, "n_trades": 12580}
  tau=0.1, cost_bps=5, slippage_bps=2 {"cagr": 0.11218137825846775, "ann_vol": 0.09561687830818874, "sharpe": 1.1600235756140829, "sharpe_excess": 1.1154726078585488, "max_drawdown": -0.1312125768749326, "total_return": 1.8908346117121893, "turnover": 1.5026299061232582, "n_trades": 12580}
  tau=0.05, cost_bps=15, slippage_bps=6 {"cagr": 0.10983300616832081, "ann_vol": 0.09558342628673289, "sharpe": 1.1382733329913624, "sharpe_excess": 1.0937420169660876, "max_drawdown": -0.13146821801372155, "total_return": 1.8304663077632637, "turnover": 1.5100946670380138, "n_trades": 12580}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.11213540914687936, "ann_vol": 0.09553755350266015, "sharpe": 1.1604742795034293, "sharpe_excess": 1.1158855091282796, "max_drawdown": -0.13064081476183065, "total_return": 1.889641878808869, "turnover": 1.512508258158633, "n_trades": 12580}
OOS: {"cagr": 0.12358567911525675, "ann_vol": 0.14924060979115936, "sharpe": 0.8556613210660267, "sharpe_excess": 0.680311154077222, "max_drawdown": -0.256778705414627, "total_return": 1.0083245544804549, "turnover": 1.684268654584182, "n_trades": 7540}
FULL: {"cagr": 0.11641267994286753, "ann_vol": 0.11853104999957201, "sharpe": 0.9885691971662887, "sharpe_excess": 0.8835687886234003, "max_drawdown": -0.256778705414627, "total_return": 4.803338738866898, "turnover": 1.576875722823078, "n_trades": 20120}
BENCHMARK (equal-weight daily, full): {"cagr": 0.1163068966015457, "ann_vol": 0.11831122490120126, "sharpe": 0.9893842117710088, "sharpe_excess": 0.8841881004711811, "max_drawdown": -0.2563668742116797, "total_return": 4.794564288486968, "turnover": 1.5882362643343013, "n_trades": 20120}
RESULTS_JSON: {"strategy": "661_onflow_a_model_free_online_portfolio_all", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.11213540914687936, "ann_vol": 0.09553755350266015, "sharpe": 1.1604742795034293, "sharpe_excess": 1.1158855091282796, "max_drawdown": -0.13064081476183065, "total_return": 1.889641878808869, "turnover": 1.512508258158633, "n_trades": 12580}, "oos": {"cagr": 0.12358567911525675, "ann_vol": 0.14924060979115936, "sharpe": 0.8556613210660267, "sharpe_excess": 0.680311154077222, "max_drawdown": -0.256778705414627, "total_return": 1.0083245544804549, "turnover": 1.684268654584182, "n_trades": 7540}, "full": {"cagr": 0.11641267994286753, "ann_vol": 0.11853104999957201, "sharpe": 0.9885691971662887, "sharpe_excess": 0.8835687886234003, "max_drawdown": -0.256778705414627, "total_return": 4.803338738866898, "turnover": 1.576875722823078, "n_trades": 20120}, "benchmark": {"cagr": 0.1163068966015457, "ann_vol": 0.11831122490120126, "sharpe": 0.9893842117710088, "sharpe_excess": 0.8841881004711811, "max_drawdown": -0.2563668742116797, "total_return": 4.794564288486968, "turnover": 1.5882362643343013, "n_trades": 20120}}
```
