# backtest_results — 636_admissible_portfolio_optimization_inform

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C221；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/636_admissible_portfolio_optimization_inform && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:58:25 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/636_admissible_portfolio_optimization_inform/logs/run_20261127_185825.log
- 日志 sha256：04ab92d875049e0bea95964cb4e279cd68adc5d641635e613822e8f5d6205dc1
- 全样本 n_trades：1334
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:54:58+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close
ROBUSTNESS: in-sample only. Default fixed before simulation.
IS lookback=90: {"cagr": 0.11604583749092012, "ann_vol": 0.12316867870861399, "sharpe": 0.9533024030413771, "sharpe_excess": 0.918623952501278, "max_drawdown": -0.15780316831586894, "total_return": 1.991398338838568, "turnover": 7.855391367081923, "n_trades": 828}
IS lookback=150: {"cagr": 0.11111118517981389, "ann_vol": 0.12249904016413109, "sharpe": 0.9216488083430779, "sharpe_excess": 0.8869051412951406, "max_drawdown": -0.1685117310827644, "total_return": 1.8619847006986312, "turnover": 6.733381483457453, "n_trades": 822}
IS cost=10bps slippage=10bps: {"cagr": 0.10916565307932258, "ann_vol": 0.12299040323694269, "sharpe": 0.9042122365431988, "sharpe_excess": 0.8695545826892486, "max_drawdown": -0.16789440163321145, "total_return": 1.8123627666422975, "turnover": 7.447933989808506, "n_trades": 834}
IS diagonal residual: {"cagr": 0.1118632873159413, "ann_vol": 0.1224396706674421, "sharpe": 0.9275733791531737, "sharpe_excess": 0.8927751957526087, "max_drawdown": -0.1603423583632897, "total_return": 1.8813776731265026, "turnover": 7.332884961502617, "n_trades": 822}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: factor windows end at the signal close. Fills are 1 session(s) later at the open.
LOOK_AHEAD_CHECK: ETF closes are observed before the next open. BIL is used only for metrics.
LOOK_AHEAD_CHECK: adjusted price ratios cancel common scaling. Opening exposure sizes the fills.
LOOK_AHEAD_CHECK: truncated IS targets and daily results match. All alternatives use IS only.
FACTOR_SCREEN: {"signals": 192, "above_residual_correlation_tolerance": 191, "median_full_to_diagonal_variance": 0.9937626417921098}
IS: {"cagr": 0.11746485655857408, "ann_vol": 0.12286838054177932, "sharpe": 0.9656840294446352, "sharpe_excess": 0.9309444476995795, "max_drawdown": -0.1662104469421556, "total_return": 2.0295750568518436, "turnover": 7.450869353587827, "n_trades": 834}
OOS: {"cagr": 0.08876105381810473, "ann_vol": 0.17345501332990532, "sharpe": 0.577412059171042, "sharpe_excess": 0.42651913129289226, "max_drawdown": -0.3061672009391454, "total_return": 0.663448011840023, "turnover": 5.879493022453575, "n_trades": 500}
FULL: {"cagr": 0.10661777896010771, "ann_vol": 0.1439089848568151, "sharpe": 0.7763137611753427, "sharpe_excess": 0.6896744265415566, "max_drawdown": -0.3061672009391456, "total_return": 4.039540605040287, "turnover": 6.861847353252146, "n_trades": 1334}
BENCHMARK (equal_weight_sectors): {"is": {"cagr": 0.12442189716411978, "ann_vol": 0.14277809859334653, "sharpe": 0.8930490606607236, "sharpe_excess": 0.8631504863592664, "max_drawdown": -0.18505188896069713, "total_return": 2.2231642951312165, "turnover": 0.34425528900553554, "n_trades": 1080}, "oos": {"cagr": 0.12464218851644193, "ann_vol": 0.19818193071211418, "sharpe": 0.6923713529018142, "sharpe_excess": 0.5602493676644869, "max_drawdown": -0.36709738696964933, "total_return": 1.019651677737063, "turnover": 0.3446230367812443, "n_trades": 648}, "full": {"cagr": 0.12450446714124963, "ann_vol": 0.1657065724953538, "sharpe": 0.7914393705404097, "sharpe_excess": 0.7161651719337935, "max_drawdown": -0.36709738696964955, "total_return": 5.509669176283898, "turnover": 0.34439313728934584, "n_trades": 1728}}
STATUS: 已回测，待审查
RESULTS_JSON: {"strategy": "636_admissible_portfolio_optimization_inform", "data_range": {"start": "2010-01-05", "end": "2025-12-31", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.11746485655857408, "ann_vol": 0.12286838054177932, "sharpe": 0.9656840294446352, "sharpe_excess": 0.9309444476995795, "max_drawdown": -0.1662104469421556, "total_return": 2.0295750568518436, "turnover": 7.450869353587827, "n_trades": 834}, "oos": {"cagr": 0.08876105381810473, "ann_vol": 0.17345501332990532, "sharpe": 0.577412059171042, "sharpe_excess": 0.42651913129289226, "max_drawdown": -0.3061672009391454, "total_return": 0.663448011840023, "turnover": 5.879493022453575, "n_trades": 500}, "full": {"cagr": 0.10661777896010771, "ann_vol": 0.1439089848568151, "sharpe": 0.7763137611753427, "sharpe_excess": 0.6896744265415566, "max_drawdown": -0.3061672009391456, "total_return": 4.039540605040287, "turnover": 6.861847353252146, "n_trades": 1334}, "benchmark": {"name": "equal_weight_sectors", "cagr": 0.12450446714124963, "ann_vol": 0.1657065724953538, "sharpe": 0.7914393705404097, "sharpe_excess": 0.7161651719337935, "max_drawdown": -0.36709738696964955, "total_return": 5.509669176283898, "turnover": 0.34439313728934584, "n_trades": 1728, "is": {"cagr": 0.12442189716411978, "ann_vol": 0.14277809859334653, "sharpe": 0.8930490606607236, "sharpe_excess": 0.8631504863592664, "max_drawdown": -0.18505188896069713, "total_return": 2.2231642951312165, "turnover": 0.34425528900553554, "n_trades": 1080}, "oos": {"cagr": 0.12464218851644193, "ann_vol": 0.19818193071211418, "sharpe": 0.6923713529018142, "sharpe_excess": 0.5602493676644869, "max_drawdown": -0.36709738696964933, "total_return": 1.019651677737063, "turnover": 0.3446230367812443, "n_trades": 648}, "full": {"cagr": 0.12450446714124963, "ann_vol": 0.1657065724953538, "sharpe": 0.7914393705404097, "sharpe_excess": 0.7161651719337935, "max_drawdown": -0.36709738696964955, "total_return": 5.509669176283898, "turnover": 0.34439313728934584, "n_trades": 1728}}}
```
