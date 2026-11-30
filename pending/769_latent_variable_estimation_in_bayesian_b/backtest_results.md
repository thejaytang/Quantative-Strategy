# backtest_results — 769_latent_variable_estimation_in_bayesian_b

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C313；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/769_latent_variable_estimation_in_bayesian_b && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:46:43 CET；耗时：13s；退出码：0
- 日志路径：/workspace/investment-system/strategies/769_latent_variable_estimation_in_bayesian_b/logs/run_20261127_194643.log
- 日志 sha256：736358d3db64e5b643269041444a135a6f6454f6729cca28434eeea86288be14
- 全样本 n_trades：1149
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:43:06+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close, forward total return with ex-date distributions at open
DATA_SOURCE: yfinance (cache)
ROBUSTNESS (IS only, fixed default): {"cagr": 0.06426288870438102, "ann_vol": 0.17902630138637476, "sharpe": 0.43750710069992366, "sharpe_excess": 0.4256709728400802, "max_drawdown": -0.4551551471036325, "total_return": 0.7511886286366911, "turnover": 6.830986139734167, "n_trades": 564}
ROBUSTNESS (training_sessions=210): {"cagr": 0.056836535038076175, "ann_vol": 0.1794422800369589, "sharpe": 0.39788018952587134, "sharpe_excess": 0.38632957185582306, "max_drawdown": -0.44323289958844314, "total_return": 0.6442774372527764, "turnover": 6.846595279333037, "n_trades": 558}
ROBUSTNESS (training_sessions=294): {"cagr": 0.05388400575980712, "ann_vol": 0.17779322240834053, "sharpe": 0.38417409404223984, "sharpe_excess": 0.3725691187558988, "max_drawdown": -0.4628970079422776, "total_return": 0.6034110560047976, "turnover": 6.949170782634577, "n_trades": 561}
ROBUSTNESS (friction_x2): {"cagr": 0.05845988184280948, "ann_vol": 0.17905289970881122, "sharpe": 0.4069291522176348, "sharpe_excess": 0.39528155000331056, "max_drawdown": -0.458450280668791, "total_return": 0.6671385827141973, "turnover": 6.829607297290763, "n_trades": 564}
LOOK_AHEAD_CHECK: Positive signal lag and matured labels. Bars and ex-date actions available by phase. Fill-day close and split-scale replay passed. IS prefix matched exactly.
IS: {"cagr": 0.06426288870438102, "ann_vol": 0.17902630138637476, "sharpe": 0.43750710069992366, "sharpe_excess": 0.4256709728400802, "max_drawdown": -0.4551551471036325, "total_return": 0.7511886286366911, "turnover": 6.830986139734167, "n_trades": 564}
BENCHMARK SPY IS: {"cagr": 0.07023873354193277, "ann_vol": 0.21320203261163087, "sharpe": 0.4248840923629261, "sharpe_excess": 0.4148789273775925, "max_drawdown": -0.5245443543751099, "total_return": 0.8416580489889973, "turnover": 0.11107126649793884, "n_trades": 1}
OOS: {"cagr": 0.10933668444609723, "ann_vol": 0.1763268146926987, "sharpe": 0.6772183939633781, "sharpe_excess": 0.5503278660380319, "max_drawdown": -0.3247534254820964, "total_return": 1.5380340015954501, "turnover": 7.901646822358985, "n_trades": 585}
BENCHMARK SPY OOS: {"cagr": 0.15063677353215033, "ann_vol": 0.18481310733496722, "sharpe": 0.8520820863900102, "sharpe_excess": 0.7309996879011901, "max_drawdown": -0.33722737548679615, "total_return": 2.523654642990137, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.08654120975458479, "ann_vol": 0.17766826796156304, "sharpe": 0.5563505606888219, "sharpe_excess": 0.48729863802684387, "max_drawdown": -0.4551551471036325, "total_return": 3.4445762826872732, "turnover": 7.365725478240976, "n_trades": 1149}
BENCHMARK SPY FULL: {"cagr": 0.1096655225017944, "ann_vol": 0.1995178762579107, "sharpe": 0.6214687344565276, "sharpe_excess": 0.5596040264543248, "max_drawdown": -0.5245443543751099, "total_return": 5.489366935120202, "turnover": 0.05559694439188063, "n_trades": 1}
EXECUTION_CHECK: 216 monthly openings, minimum cash 5.81341615472e-13
RUN_STATUS: 已回测
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "769_latent_variable_estimation_in_bayesian_b", "data_range": ["2008-01-02", "2025-12-31"], "is": {"cagr": 0.06426288870438102, "ann_vol": 0.17902630138637476, "sharpe": 0.43750710069992366, "sharpe_excess": 0.4256709728400802, "max_drawdown": -0.4551551471036325, "total_return": 0.7511886286366911, "turnover": 6.830986139734167, "n_trades": 564}, "oos": {"cagr": 0.10933668444609723, "ann_vol": 0.1763268146926987, "sharpe": 0.6772183939633781, "sharpe_excess": 0.5503278660380319, "max_drawdown": -0.3247534254820964, "total_return": 1.5380340015954501, "turnover": 7.901646822358985, "n_trades": 585}, "full": {"cagr": 0.08654120975458479, "ann_vol": 0.17766826796156304, "sharpe": 0.5563505606888219, "sharpe_excess": 0.48729863802684387, "max_drawdown": -0.4551551471036325, "total_return": 3.4445762826872732, "turnover": 7.365725478240976, "n_trades": 1149}, "benchmark": {"ticker": "SPY", "cagr": 0.1096655225017944, "ann_vol": 0.1995178762579107, "sharpe": 0.6214687344565276, "sharpe_excess": 0.5596040264543248, "max_drawdown": -0.5245443543751099, "total_return": 5.489366935120202, "turnover": 0.05559694439188063, "n_trades": 1, "is": {"cagr": 0.07023873354193277, "ann_vol": 0.21320203261163087, "sharpe": 0.4248840923629261, "sharpe_excess": 0.4148789273775925, "max_drawdown": -0.5245443543751099, "total_return": 0.8416580489889973, "turnover": 0.11107126649793884, "n_trades": 1}, "oos": {"cagr": 0.15063677353215033, "ann_vol": 0.18481310733496722, "sharpe": 0.8520820863900102, "sharpe_excess": 0.7309996879011901, "max_drawdown": -0.33722737548679615, "total_return": 2.523654642990137, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1096655225017944, "ann_vol": 0.1995178762579107, "sharpe": 0.6214687344565276, "sharpe_excess": 0.5596040264543248, "max_drawdown": -0.5245443543751099, "total_return": 5.489366935120202, "turnover": 0.05559694439188063, "n_trades": 1}}}
```
