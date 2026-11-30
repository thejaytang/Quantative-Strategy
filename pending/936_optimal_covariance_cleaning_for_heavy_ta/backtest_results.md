# backtest_results — 936_optimal_covariance_cleaning_for_heavy_ta

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C369；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/936_optimal_covariance_cleaning_for_heavy_ta && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 13:11:53 CET；耗时：15s；退出码：0
- 日志路径：/workspace/investment-system/strategies/936_optimal_covariance_cleaning_for_heavy_ta/logs/run_20261128_131153.log
- 日志 sha256：11a3abe3a5f9dd1b1b9c57301607e025581fd6d3966ff6e62f174bedeaea6ae8
- 全样本 n_trades：1685
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/936_optimal_covariance_cleaning_for_heavy_ta/strategy.py:47: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  raw = pd.read_csv(source, header=[0, 1], index_col=0, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-28T12:09:31+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with explicit ex-date distributions
ROBUSTNESS IS {"lookback_sessions": 210}: {"cagr": 0.1078205703516284, "ann_vol": 0.14832683653846232, "sharpe": 0.7649620965258881, "sharpe_excess": 0.7122338494773254, "max_drawdown": -0.33262490693341495, "total_return": 1.9256549110481989, "turnover": 2.149347989001994, "n_trades": 1386}
ROBUSTNESS IS {"lookback_sessions": 294}: {"cagr": 0.10646242927725091, "ann_vol": 0.14869232258912127, "sharpe": 0.7551888310653857, "sharpe_excess": 0.7025959388045593, "max_drawdown": -0.32987985867134983, "total_return": 1.8882690449666075, "turnover": 1.8463055844781722, "n_trades": 1377}
ROBUSTNESS IS {"degrees_of_freedom": 4.5}: {"cagr": 0.10655252480640964, "ann_vol": 0.14770994111865568, "sharpe": 0.7597605871026547, "sharpe_excess": 0.7068086817928043, "max_drawdown": -0.32700329821031426, "total_return": 1.8907356759783558, "turnover": 1.9588894944826543, "n_trades": 1355}
ROBUSTNESS IS {"degrees_of_freedom": 8.0}: {"cagr": 0.10693945387160841, "ann_vol": 0.14781091168797228, "sharpe": 0.7617109133132974, "sharpe_excess": 0.7087942346137208, "max_drawdown": -0.32710904106050676, "total_return": 1.9013506814089833, "turnover": 1.9102816003684695, "n_trades": 1361}
ROBUSTNESS IS {"commission_bps": 4.0, "slippage_bps": 10.0}: {"cagr": 0.10514625345576745, "ann_vol": 0.14779822957233127, "sharpe": 0.750789430776112, "sharpe_excess": 0.697871776971759, "max_drawdown": -0.3271406735714436, "total_return": 1.8524512621679272, "turnover": 1.9153212091079976, "n_trades": 1357}
ROBUSTNESS IS {"estimator": "sample"}: {"cagr": 0.10665670412669237, "ann_vol": 0.14783607910470378, "sharpe": 0.7599293485795576, "sharpe_excess": 0.7070058147513953, "max_drawdown": -0.32993615719224334, "total_return": 1.8935902679619345, "turnover": 2.1003476036409547, "n_trades": 1345}
OFFICIAL_PARAMETERS: {"estimator": "student_t_mp", "lookback_sessions": 252, "degrees_of_freedom": 6.0, "commission_bps": 2.0, "slippage_bps": 5.0}
STRATEGY IS: {"cagr": 0.10662911602758118, "ann_vol": 0.14779935861424084, "sharpe": 0.7598602988403069, "sharpe_excess": 0.7069402330658776, "max_drawdown": -0.32706002512993826, "total_return": 1.8928340851078067, "turnover": 1.915575536524474, "n_trades": 1357}
BENCHMARK IS: {"cagr": 0.11930635092226183, "ann_vol": 0.19217915206928585, "sharpe": 0.683259352076984, "sharpe_excess": 0.6426084696998237, "max_drawdown": -0.39185300551413127, "total_return": 2.2597717797046926, "turnover": 0.48921214692571624, "n_trades": 4032}
STRATEGY OOS: {"cagr": 0.10198959700717469, "ann_vol": 0.1189938483373736, "sharpe": 0.8758493680447932, "sharpe_excess": 0.479660785941855, "max_drawdown": -0.14018289683216545, "total_return": 0.2738227318205595, "turnover": 1.698664288431697, "n_trades": 328}
BENCHMARK OOS: {"cagr": 0.1573195071962099, "ann_vol": 0.16221725979633062, "sharpe": 0.9817712584891232, "sharpe_excess": 0.6908496750827693, "max_drawdown": -0.20770527984925913, "total_return": 0.43922795563735684, "turnover": 0.40054758530451795, "n_trades": 960}
STRATEGY FULL: {"cagr": 0.10573658846661971, "ann_vol": 0.14270245171549162, "sharpe": 0.7761178708258307, "sharpe_excess": 0.6683511792371386, "max_drawdown": -0.32706002512993826, "total_return": 2.684957816995651, "turnover": 1.8739179634962588, "n_trades": 1685}
BENCHMARK FULL: {"cagr": 0.12650858112661623, "ann_vol": 0.1867762949053244, "sharpe": 0.731765037048507, "sharpe_excess": 0.6494711744958339, "max_drawdown": -0.39185300551413127, "total_return": 3.6915546743487404, "turnover": 0.47218421276727207, "n_trades": 4992}
PARAM_COMBOS_TRIED: 7
已回测 | 研究用途 | 待审查
RESULTS_JSON: {"strategy": "936_optimal_covariance_cleaning_for_heavy_ta", "data_range": ["2013-01-02", "2025-12-31"], "is": {"cagr": 0.10662911602758118, "ann_vol": 0.14779935861424084, "sharpe": 0.7598602988403069, "sharpe_excess": 0.7069402330658776, "max_drawdown": -0.32706002512993826, "total_return": 1.8928340851078067, "turnover": 1.915575536524474, "n_trades": 1357}, "oos": {"cagr": 0.10198959700717469, "ann_vol": 0.1189938483373736, "sharpe": 0.8758493680447932, "sharpe_excess": 0.479660785941855, "max_drawdown": -0.14018289683216545, "total_return": 0.2738227318205595, "turnover": 1.698664288431697, "n_trades": 328}, "full": {"cagr": 0.10573658846661971, "ann_vol": 0.14270245171549162, "sharpe": 0.7761178708258307, "sharpe_excess": 0.6683511792371386, "max_drawdown": -0.32706002512993826, "total_return": 2.684957816995651, "turnover": 1.8739179634962588, "n_trades": 1685}, "benchmark": {"name": "equal_weight_monthly", "is": {"cagr": 0.11930635092226183, "ann_vol": 0.19217915206928585, "sharpe": 0.683259352076984, "sharpe_excess": 0.6426084696998237, "max_drawdown": -0.39185300551413127, "total_return": 2.2597717797046926, "turnover": 0.48921214692571624, "n_trades": 4032}, "oos": {"cagr": 0.1573195071962099, "ann_vol": 0.16221725979633062, "sharpe": 0.9817712584891232, "sharpe_excess": 0.6908496750827693, "max_drawdown": -0.20770527984925913, "total_return": 0.43922795563735684, "turnover": 0.40054758530451795, "n_trades": 960}, "full": {"cagr": 0.12650858112661623, "ann_vol": 0.1867762949053244, "sharpe": 0.731765037048507, "sharpe_excess": 0.6494711744958339, "max_drawdown": -0.39185300551413127, "total_return": 3.6915546743487404, "turnover": 0.47218421276727207, "n_trades": 4992}}}
```
