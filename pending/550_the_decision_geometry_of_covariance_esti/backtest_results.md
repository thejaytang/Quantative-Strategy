# backtest_results — 550_the_decision_geometry_of_covariance_esti

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C165；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/550_the_decision_geometry_of_covariance_esti && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:24:02 CET；耗时：109s；退出码：0
- 日志路径：/workspace/investment-system/strategies/550_the_decision_geometry_of_covariance_esti/logs/run_20261127_092402.log
- 日志 sha256：5eadd3e5dcbc825e2dae09fe3abf2712200f77cf7158b8baad64dea9f21dc44f
- 全样本 n_trades：4882
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/550_the_decision_geometry_of_covariance_esti/strategy.py:49: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(
DATA_FETCHED_AT: 2026-11-27T08:21:35+00:00
PRICE_ADJUSTMENT: yfinance Adj Close (split- and dividend-adjusted total-return proxy)
UNIVERSE: 125 fixed candidates, up to 100 selected
EXECUTION: month-end close signal, 1 session(s) to execution close, 5 bps cost plus 5 bps slippage per side; cash proxy BIL
ROBUSTNESS (IS only, one change at a time)
ROBUSTNESS_IS lookback_sessions=210: {"cagr": 0.12485880569644134, "ann_vol": 0.10049608414745727, "sharpe": 1.221310164271131, "sharpe_excess": 1.2149773484924473, "max_drawdown": -0.10361122825556646, "total_return": 1.5596217382431385, "turnover": 4.110326479999762, "n_trades": 2102}
ROBUSTNESS_IS lookback_sessions=294: {"cagr": 0.1191093771022029, "ann_vol": 0.10103996758790779, "sharpe": 1.1645390553673594, "sharpe_excess": 1.1584699785607817, "max_drawdown": -0.11264710488572383, "total_return": 1.4569621268349051, "turnover": 3.18357383859886, "n_trades": 1936}
ROBUSTNESS_IS clip_mad=4.0: {"cagr": 0.12045337361907302, "ann_vol": 0.10008049828539946, "sharpe": 1.1867334429655547, "sharpe_excess": 1.1803201683414708, "max_drawdown": -0.1056771351867446, "total_return": 1.4806316891705875, "turnover": 3.4927182225193687, "n_trades": 2003}
ROBUSTNESS_IS clip_mad=6.0: {"cagr": 0.12029534967000027, "ann_vol": 0.10037256691590533, "sharpe": 1.1821698561090779, "sharpe_excess": 1.1758407951163659, "max_drawdown": -0.10619699872564115, "total_return": 1.4778383695164607, "turnover": 3.5553333785819476, "n_trades": 2054}
ROBUSTNESS_IS diagonal_shrinkage=0.05: {"cagr": 0.1192652161166007, "ann_vol": 0.10030124670592874, "sharpe": 1.1737622867196211, "sharpe_excess": 1.1674212868529135, "max_drawdown": -0.10620193389267507, "total_return": 1.4596964929907106, "turnover": 3.6342997623967355, "n_trades": 1917}
ROBUSTNESS_IS diagonal_shrinkage=0.15: {"cagr": 0.12116075102841224, "ann_vol": 0.10017565058962678, "sharpe": 1.1920064874838543, "sharpe_excess": 1.1856262635138657, "max_drawdown": -0.10616122877919121, "total_return": 1.493169481744335, "turnover": 3.441593418662864, "n_trades": 2155}
ROBUSTNESS_IS centered_unclipped: {"cagr": 0.1202259450127172, "ann_vol": 0.10034051744865592, "sharpe": 1.1818993859797648, "sharpe_excess": 1.1756213542977954, "max_drawdown": -0.1063550558261549, "total_return": 1.4766124039252118, "turnover": 3.5377740566475953, "n_trades": 2084}
PERIODS: 2010-01-04 through 2025-12-31, IS through 2017-12-31
DEFERRED_CLOSES: 0
SIGNAL_DIAGNOSTICS_MEDIAN: {"eligible_selected": 100.0, "effective_names": 10.684483644327397, "sample_condition": 1626.4519777987607, "modeled_condition": 522.3158297088773, "projected_change": 0.03690649726626202}
PARAM_COMBOS_TRIED: 8
STRATEGY_IS: {"cagr": 0.12032676925549142, "ann_vol": 0.1002162902011315, "sharpe": 1.1841354811430576, "sharpe_excess": 1.1777722833788828, "max_drawdown": -0.10625308437274394, "total_return": 1.4783935404039266, "turnover": 3.539131948427832, "n_trades": 2036}
STRATEGY_OOS: {"cagr": 0.08404736833476852, "ann_vol": 0.14876398575468275, "sharpe": 0.6170655618461949, "sharpe_excess": 0.45384391901277815, "max_drawdown": -0.2931282236457976, "total_return": 0.9041040368712341, "turnover": 4.750699052871422, "n_trades": 2846}
STRATEGY_FULL: {"cagr": 0.10204680325233201, "ann_vol": 0.12680980790280094, "sharpe": 0.829904867290385, "sharpe_excess": 0.7319907399106527, "max_drawdown": -0.29312822364579794, "total_return": 3.7191191452386754, "turnover": 4.144614415385104, "n_trades": 4882}
BENCHMARK_IS SPY: {"cagr": 0.1358916824301161, "ann_vol": 0.14625076458985709, "sharpe": 0.9446989060163696, "sharpe_excess": 0.9405152846526891, "max_drawdown": -0.18605500008325548, "total_return": 1.7671747274138636, "turnover": 0.12506122789282254, "n_trades": 1}
BENCHMARK_OOS SPY: {"cagr": 0.14249976091857638, "ann_vol": 0.19456068723655043, "sharpe": 0.7824199087216301, "sharpe_excess": 0.6574562867019935, "max_drawdown": -0.33717273705917394, "total_return": 1.8953495584691513, "turnover": 0.0, "n_trades": 0}
BENCHMARK_FULL SPY: {"cagr": 0.13918928810527428, "ann_vol": 0.17207647783040117, "sharpe": 0.8437646605069676, "sharpe_excess": 0.7714657017728433, "max_drawdown": -0.33717273705917417, "total_return": 7.011938125224747, "turnover": 0.06256169278038066, "n_trades": 1}
RESULTS_JSON: {"strategy": "550_ the_decision_geometry_of_covariance_esti", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.12032676925549142, "ann_vol": 0.1002162902011315, "sharpe": 1.1841354811430576, "sharpe_excess": 1.1777722833788828, "max_drawdown": -0.10625308437274394, "total_return": 1.4783935404039266, "turnover": 3.539131948427832, "n_trades": 2036}, "oos": {"cagr": 0.08404736833476852, "ann_vol": 0.14876398575468275, "sharpe": 0.6170655618461949, "sharpe_excess": 0.45384391901277815, "max_drawdown": -0.2931282236457976, "total_return": 0.9041040368712341, "turnover": 4.750699052871422, "n_trades": 2846}, "full": {"cagr": 0.10204680325233201, "ann_vol": 0.12680980790280094, "sharpe": 0.829904867290385, "sharpe_excess": 0.7319907399106527, "max_drawdown": -0.29312822364579794, "total_return": 3.7191191452386754, "turnover": 4.144614415385104, "n_trades": 4882}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.1358916824301161, "ann_vol": 0.14625076458985709, "sharpe": 0.9446989060163696, "sharpe_excess": 0.9405152846526891, "max_drawdown": -0.18605500008325548, "total_return": 1.7671747274138636, "turnover": 0.12506122789282254, "n_trades": 1}, "oos": {"cagr": 0.14249976091857638, "ann_vol": 0.19456068723655043, "sharpe": 0.7824199087216301, "sharpe_excess": 0.6574562867019935, "max_drawdown": -0.33717273705917394, "total_return": 1.8953495584691513, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13918928810527428, "ann_vol": 0.17207647783040117, "sharpe": 0.8437646605069676, "sharpe_excess": 0.7714657017728433, "max_drawdown": -0.33717273705917417, "total_return": 7.011938125224747, "turnover": 0.06256169278038066, "n_trades": 1}}}
```
