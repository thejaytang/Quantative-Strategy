# backtest_results — 985_portfolio_volatility_estimation_relative

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C398；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/985_portfolio_volatility_estimation_relative && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 17:12:07 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/985_portfolio_volatility_estimation_relative/logs/run_20261128_171207.log
- 日志 sha256：63af61e111b1f61c5fcad03fcd46ef2cc64c6c67dc12621b6ca8e21716699da7
- 全样本 n_trades：872
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T16:07:49+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC and volume (auto_adjust=False), cash distributions credited explicitly
ROBUSTNESS (IS ONLY)
IS DEFAULT {"cagr": 0.056044846907774115, "ann_vol": 0.10935484248019868, "sharpe": 0.5533879603727877, "sharpe_excess": 0.5070586119611128, "max_drawdown": -0.16421864196112712, "total_return": 1.052521195899213, "turnover": 8.351195757213032, "n_trades": 656}
IS VARIANT {"params": {"beta_window": 100, "entropy_window": 10, "alpha": 1.34, "max_stocks": 15, "min_cross_section": 20, "lag_sessions": 1, "cost_bps": 5, "slippage_bps": 5}, "cagr": 0.06805337888690866, "ann_vol": 0.11403361055651186, "sharpe": 0.6345274074433009, "sharpe_excess": 0.5901080947080797, "max_drawdown": -0.18439600811189538, "total_return": 1.3825458741181476, "turnover": 8.251002295693295, "n_trades": 681}
IS VARIANT {"params": {"beta_window": 150, "entropy_window": 10, "alpha": 1.34, "max_stocks": 15, "min_cross_section": 20, "lag_sessions": 1, "cost_bps": 5, "slippage_bps": 5}, "cagr": 0.07536944147986069, "ann_vol": 0.1079107737253013, "sharpe": 0.7273867305922828, "sharpe_excess": 0.6803470077230812, "max_drawdown": -0.15511113476311789, "total_return": 1.6069682608783205, "turnover": 7.052239573316142, "n_trades": 596}
IS VARIANT {"params": {"beta_window": 125, "entropy_window": 8, "alpha": 1.34, "max_stocks": 15, "min_cross_section": 20, "lag_sessions": 1, "cost_bps": 5, "slippage_bps": 5}, "cagr": 0.030642574953299695, "ann_vol": 0.11501065984389225, "sharpe": 0.3199480037624528, "sharpe_excess": 0.2758323790906821, "max_drawdown": -0.2556197443080751, "total_return": 0.488846023952773, "turnover": 7.417012218391639, "n_trades": 574}
IS VARIANT {"params": {"beta_window": 125, "entropy_window": 12, "alpha": 1.34, "max_stocks": 15, "min_cross_section": 20, "lag_sessions": 1, "cost_bps": 5, "slippage_bps": 5}, "cagr": 0.07044333106848266, "ann_vol": 0.10212873500768506, "sharpe": 0.7176014287157534, "sharpe_excess": 0.6680653924266905, "max_drawdown": -0.12932077089341576, "total_return": 1.4538144062013685, "turnover": 5.926711041326914, "n_trades": 512}
IS VARIANT {"params": {"beta_window": 125, "entropy_window": 10, "alpha": 1.34, "max_stocks": 15, "min_cross_section": 20, "lag_sessions": 1, "cost_bps": 10, "slippage_bps": 10}, "cagr": 0.04726267207082269, "ann_vol": 0.10937995953335482, "sharpe": 0.47692833331084505, "sharpe_excess": 0.43058476153335506, "max_drawdown": -0.1675550978180197, "total_return": 0.8385000519353774, "turnover": 8.344248354549592, "n_trades": 656}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: EOD inputs, 1-session lag, opening quotes and prior marks size fills, ex-date payouts credited after fills, split-matched price and volume, BIL scoring only, IS prefix matches full run
STRATEGY IS {"cagr": 0.056044846907774115, "ann_vol": 0.10935484248019868, "sharpe": 0.5533879603727877, "sharpe_excess": 0.5070586119611128, "max_drawdown": -0.16421864196112712, "total_return": 1.052521195899213, "turnover": 8.351195757213032, "n_trades": 656}
BENCHMARK SPY IS {"cagr": 0.12119167753037452, "ann_vol": 0.17597643396131865, "sharpe": 0.7385098360070672, "sharpe_excess": 0.7092452750762417, "max_drawdown": -0.3369981365621446, "total_return": 3.519640994650911, "turnover": 0.07583508877520313, "n_trades": 1}
STRATEGY OOS {"cagr": 0.10280638315177182, "ann_vol": 0.14541622779189037, "sharpe": 0.7459476790586651, "sharpe_excess": 0.42312682846840943, "max_drawdown": -0.17759278863862515, "total_return": 0.31287137380238295, "turnover": 11.916893303616625, "n_trades": 216}
BENCHMARK SPY OOS {"cagr": 0.23306740623479438, "ann_vol": 0.15227251194187297, "sharpe": 1.4519917986848496, "sharpe_excess": 1.1429257140456093, "max_drawdown": -0.18755317719784892, "total_return": 0.7910273605223388, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL {"cagr": 0.06404588651683985, "ann_vol": 0.11642776703128073, "sharpe": 0.5915258514891611, "sharpe_excess": 0.4853492295348162, "max_drawdown": -0.19679444173540106, "total_return": 1.6946963222187148, "turnover": 8.972357283065149, "n_trades": 872}
BENCHMARK SPY FULL {"cagr": 0.1399235701788728, "ann_vol": 0.17207817222932306, "sharpe": 0.847504476060132, "sharpe_excess": 0.7752109884594226, "max_drawdown": -0.3369981365621446, "total_return": 7.094800681158189, "turnover": 0.06262425447316103, "n_trades": 1}
RESULTS_JSON: {"strategy": "985_portfolio_volatility_estimation_relative", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.056044846907774115, "ann_vol": 0.10935484248019868, "sharpe": 0.5533879603727877, "sharpe_excess": 0.5070586119611128, "max_drawdown": -0.16421864196112712, "total_return": 1.052521195899213, "turnover": 8.351195757213032, "n_trades": 656}, "oos": {"cagr": 0.10280638315177182, "ann_vol": 0.14541622779189037, "sharpe": 0.7459476790586651, "sharpe_excess": 0.42312682846840943, "max_drawdown": -0.17759278863862515, "total_return": 0.31287137380238295, "turnover": 11.916893303616625, "n_trades": 216}, "full": {"cagr": 0.06404588651683985, "ann_vol": 0.11642776703128073, "sharpe": 0.5915258514891611, "sharpe_excess": 0.4853492295348162, "max_drawdown": -0.19679444173540106, "total_return": 1.6946963222187148, "turnover": 8.972357283065149, "n_trades": 872}, "benchmark": {"name": "SPY", "cagr": 0.1399235701788728, "ann_vol": 0.17207817222932306, "sharpe": 0.847504476060132, "sharpe_excess": 0.7752109884594226, "max_drawdown": -0.3369981365621446, "total_return": 7.094800681158189, "turnover": 0.06262425447316103, "n_trades": 1}}
```
