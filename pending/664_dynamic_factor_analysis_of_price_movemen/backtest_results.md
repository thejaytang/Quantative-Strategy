# backtest_results — 664_dynamic_factor_analysis_of_price_movemen

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C243；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/664_dynamic_factor_analysis_of_price_movemen && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:03:22 CET；耗时：31s；退出码：0
- 日志路径：/workspace/investment-system/strategies/664_dynamic_factor_analysis_of_price_movemen/logs/run_20261127_190322.log
- 日志 sha256：b6adfd4792dd18afd7bdb5dcbe2740d9bf1db6bb3406fbd15371b50ca684ab5f
- 全样本 n_trades：991
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/664_dynamic_factor_analysis_of_price_movemen/strategy.py:74: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  bars = pd.read_csv(stream, header=[0, 1], index_col=0, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-27T18:02:18+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split/dividend-adjusted open and close (total-return basis)
ROBUSTNESS (IS only)
  trend_sessions=42 {"cagr": 0.08507277453067363, "ann_vol": 0.17186831684301113, "sharpe": 0.5613327888870889, "sharpe_excess": 0.5369743153384129, "max_drawdown": -0.3377808716980202, "total_return": 1.452592552308679, "turnover": 9.454450962384641, "n_trades": 731}
  trend_sessions=84 {"cagr": 0.10757910118230085, "ann_vol": 0.1730347574086671, "sharpe": 0.6772865754572467, "sharpe_excess": 0.653081070000074, "max_drawdown": -0.3403460050729, "total_return": 2.0732225165322316, "turnover": 7.742622806271151, "n_trades": 693}
  fit_sessions=315 {"cagr": 0.12633620164573434, "ann_vol": 0.17375816400412747, "sharpe": 0.7718450497799272, "sharpe_excess": 0.7477487237583823, "max_drawdown": -0.328656412238561, "total_return": 2.6960120419764295, "turnover": 7.008124036449704, "n_trades": 677}
  combined_one_way_cost_bps=30 {"cagr": 0.0972079733506841, "ann_vol": 0.17331437366171917, "sharpe": 0.6221739729268624, "sharpe_excess": 0.5980808895055743, "max_drawdown": -0.34297742285021504, "total_return": 1.7713978384707438, "turnover": 7.401922510682429, "n_trades": 686}
EM_ITERATION_CAP_HITS: IS=0/132 OOS=0/60 alternate_IS=0/132
PARAM_COMBOS_TRIED: 5
  DEFAULT IS {"cagr": 0.11360579866568843, "ann_vol": 0.17331083539744022, "sharpe": 0.7077983898206336, "sharpe_excess": 0.6836696886546615, "max_drawdown": -0.34034600507756263, "total_return": 2.2620453422117417, "turnover": 7.415908757254479, "n_trades": 686}
  SPY IS {"cagr": 0.13791359881595833, "ann_vol": 0.17253286516036578, "sharpe": 0.8356658433363342, "sharpe_excess": 0.8111820231649368, "max_drawdown": -0.3371726378600284, "total_return": 3.1355587558252465, "turnover": 0.09091666729803242, "n_trades": 1}
  DEFAULT OOS {"cagr": 0.14693945260079544, "ann_vol": 0.15788913228428567, "sharpe": 0.9474725001409673, "sharpe_excess": 0.7532170074925815, "max_drawdown": -0.16205196712045344, "total_return": 0.9793431873775891, "turnover": 6.7272996138889365, "n_trades": 305}
  SPY OOS {"cagr": 0.1439613576409724, "ann_vol": 0.17116057678975788, "sharpe": 0.8713403025356129, "sharpe_excess": 0.6922151174176432, "max_drawdown": -0.24496400799085538, "total_return": 0.953879682933958, "turnover": 0.0, "n_trades": 0}
  DEFAULT FULL {"cagr": 0.12389655726616566, "ann_vol": 0.16863480612343013, "sharpe": 0.7772234556979477, "sharpe_excess": 0.7034478012077435, "max_drawdown": -0.34034600507756263, "total_return": 5.456707225023617, "turnover": 7.2011462137843605, "n_trades": 991}
  SPY FULL {"cagr": 0.13979632736453196, "ann_vol": 0.17208484918506892, "sharpe": 0.8468294502364099, "sharpe_excess": 0.7743727033413821, "max_drawdown": -0.3371726378600284, "total_return": 7.080384230586617, "turnover": 0.06256169278038066, "n_trades": 1}
LOOK_AHEAD_CHECK: rolling train before filter; month-end close to later open; market bars only; adjusted price ratios; IS-only alternatives
REVIEW_STATUS: 已回测 / 待复核
RESULTS_JSON: {"strategy": "664_dynamic_factor_analysis_of_price_movemen", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.11360579866568843, "ann_vol": 0.17331083539744022, "sharpe": 0.7077983898206336, "sharpe_excess": 0.6836696886546615, "max_drawdown": -0.34034600507756263, "total_return": 2.2620453422117417, "turnover": 7.415908757254479, "n_trades": 686}, "oos": {"cagr": 0.14693945260079544, "ann_vol": 0.15788913228428567, "sharpe": 0.9474725001409673, "sharpe_excess": 0.7532170074925815, "max_drawdown": -0.16205196712045344, "total_return": 0.9793431873775891, "turnover": 6.7272996138889365, "n_trades": 305}, "full": {"cagr": 0.12389655726616566, "ann_vol": 0.16863480612343013, "sharpe": 0.7772234556979477, "sharpe_excess": 0.7034478012077435, "max_drawdown": -0.34034600507756263, "total_return": 5.456707225023617, "turnover": 7.2011462137843605, "n_trades": 991}, "benchmark": {"name": "SPY buy and hold", "cagr": 0.13979632736453196, "ann_vol": 0.17208484918506892, "sharpe": 0.8468294502364099, "sharpe_excess": 0.7743727033413821, "max_drawdown": -0.3371726378600284, "total_return": 7.080384230586617, "turnover": 0.06256169278038066, "n_trades": 1, "is": {"cagr": 0.13791359881595833, "ann_vol": 0.17253286516036578, "sharpe": 0.8356658433363342, "sharpe_excess": 0.8111820231649368, "max_drawdown": -0.3371726378600284, "total_return": 3.1355587558252465, "turnover": 0.09091666729803242, "n_trades": 1}, "oos": {"cagr": 0.1439613576409724, "ann_vol": 0.17116057678975788, "sharpe": 0.8713403025356129, "sharpe_excess": 0.6922151174176432, "max_drawdown": -0.24496400799085538, "total_return": 0.953879682933958, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13979632736453196, "ann_vol": 0.17208484918506892, "sharpe": 0.8468294502364099, "sharpe_excess": 0.7743727033413821, "max_drawdown": -0.3371726378600284, "total_return": 7.080384230586617, "turnover": 0.06256169278038066, "n_trades": 1}}}
```
