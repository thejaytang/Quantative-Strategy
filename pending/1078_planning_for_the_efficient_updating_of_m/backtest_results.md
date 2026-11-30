# backtest_results — 1078_planning_for_the_efficient_updating_of_m

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C527；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1078_planning_for_the_efficient_updating_of_m && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:18:33 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1078_planning_for_the_efficient_updating_of_m/logs/run_20261129_141833.log
- 日志 sha256：ee28489f6228ba102c08634ac48456f9518f576aae518e05e63d2109f72d59e4
- 全样本 n_trades：2081
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T11:16:17+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False); causal ex-date distributions form close total returns; fills use Open
ROBUSTNESS (IS only, fixed default and predeclared alternatives)
ROBUSTNESS daily_gross_limit_35pct: {"cagr": 0.0514853118448837, "ann_vol": 0.14090445723985293, "sharpe": 0.4268386140967158, "sharpe_excess": 0.4192725344303869, "max_drawdown": -0.2808381665055495, "total_return": 0.6108087436530825, "turnover": 7.054846051903052, "n_trades": 1130, "friction_sum": 0.033496521036119054}
ROBUSTNESS daily_gross_limit_55pct: {"cagr": 0.053465802299825116, "ann_vol": 0.14199978991034262, "sharpe": 0.4378948892108099, "sharpe_excess": 0.43041528556970265, "max_drawdown": -0.2717456785526662, "total_return": 0.6398511773348088, "turnover": 7.1931179144829684, "n_trades": 1136, "friction_sum": 0.03415303803443996}
ROBUSTNESS planning_window_4_sessions: {"cagr": 0.05266685712937269, "ann_vol": 0.14140806227314684, "sharpe": 0.43376803962374405, "sharpe_excess": 0.42624596437255724, "max_drawdown": -0.2864674062682948, "total_return": 0.6280793368947661, "turnover": 7.047114062247154, "n_trades": 910, "friction_sum": 0.03345980942650286}
ROBUSTNESS practical_removal_of_daily_limit: {"cagr": 0.05436403521153932, "ann_vol": 0.14219772881650802, "sharpe": 0.4434785601588222, "sharpe_excess": 0.43603559316313567, "max_drawdown": -0.274624888300083, "total_return": 0.6531768350747627, "turnover": 7.194676380792228, "n_trades": 1123, "friction_sum": 0.034160437657213896}
ROBUSTNESS double_commission_and_slippage: {"cagr": 0.049747486107160066, "ann_vol": 0.14176866636272584, "sharpe": 0.4134312740136562, "sharpe_excess": 0.4058613347886858, "max_drawdown": -0.2837526017182954, "total_return": 0.5857048011957491, "turnover": 7.179283044505237, "n_trades": 1131, "friction_sum": 0.06817469970436918}
IS: {"cagr": 0.05353009631862582, "ann_vol": 0.14175703822314933, "sharpe": 0.4388318551504618, "sharpe_excess": 0.4313415036741702, "max_drawdown": -0.27590904792842785, "total_return": 0.6408018025343962, "turnover": 7.179839478676164, "n_trades": 1130}
OOS: {"cagr": 0.07043407979307448, "ann_vol": 0.14860531133876967, "sharpe": 0.5324764170047624, "sharpe_excess": 0.36910782999623615, "max_drawdown": -0.2631249307376283, "total_return": 0.7214440541232887, "turnover": 5.960037241766524, "n_trades": 951}
FULL: {"cagr": 0.06121559475988381, "ann_vol": 0.14490869927548447, "sharpe": 0.4826093416001732, "sharpe_excess": 0.4020665871840702, "max_drawdown": -0.27590904792842785, "total_return": 1.8245485069676173, "turnover": 6.6228407733116565, "n_trades": 2081}
BENCHMARK: {"cagr": 0.10718106113930626, "ann_vol": 0.18471610827684892, "sharpe": 0.6437013327538735, "sharpe_excess": 0.5778867901610552, "max_drawdown": -0.46813558993585414, "total_return": 4.926162027438041, "turnover": 0.057192112390671165, "n_trades": 1}
DEFAULT_IS_FRICTION_SUM: 0.0340899918
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1078_ planning_for_the_efficient_updating_of_m", "data_range": ["2008-07-01", "2025-12-31"], "is": {"cagr": 0.05353009631862582, "ann_vol": 0.14175703822314933, "sharpe": 0.4388318551504618, "sharpe_excess": 0.4313415036741702, "max_drawdown": -0.27590904792842785, "total_return": 0.6408018025343962, "turnover": 7.179839478676164, "n_trades": 1130}, "oos": {"cagr": 0.07043407979307448, "ann_vol": 0.14860531133876967, "sharpe": 0.5324764170047624, "sharpe_excess": 0.36910782999623615, "max_drawdown": -0.2631249307376283, "total_return": 0.7214440541232887, "turnover": 5.960037241766524, "n_trades": 951}, "full": {"cagr": 0.06121559475988381, "ann_vol": 0.14490869927548447, "sharpe": 0.4826093416001732, "sharpe_excess": 0.4020665871840702, "max_drawdown": -0.27590904792842785, "total_return": 1.8245485069676173, "turnover": 6.6228407733116565, "n_trades": 2081}, "benchmark": {"cagr": 0.10718106113930626, "ann_vol": 0.18471610827684892, "sharpe": 0.6437013327538735, "sharpe_excess": 0.5778867901610552, "max_drawdown": -0.46813558993585414, "total_return": 4.926162027438041, "turnover": 0.057192112390671165, "n_trades": 1}}
```
