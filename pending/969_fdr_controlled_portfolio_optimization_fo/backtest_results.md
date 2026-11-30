# backtest_results — 969_fdr_controlled_portfolio_optimization_fo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C366；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/969_fdr_controlled_portfolio_optimization_fo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 15:20:26 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/969_fdr_controlled_portfolio_optimization_fo/logs/run_20261128_152026.log
- 日志 sha256：8d8b5bc463f400b69a33034c672d52b1bb2e4513fc7f481b751097bbe54675bb
- 全样本 n_trades：484
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T14:10:43+00:00
PRICE_ADJUSTMENT: Yahoo Adj Close total-return signals and BIL; split-adjusted Open/Close for fills and marks with distributions credited at ex-date close
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.14215244437822117, "ann_vol": 0.17456543388358756, "sharpe": 0.8489627151970948, "sharpe_excess": 0.8478789000770911, "max_drawdown": -0.19936657423073934, "total_return": 1.8929069234993694, "turnover": 6.646483867075486, "n_trades": 185}
target_fdr=0.25: {"cagr": 0.14205080180011276, "ann_vol": 0.1761555853415231, "sharpe": 0.8423705405898171, "sharpe_excess": 0.8413234575789821, "max_drawdown": -0.21192760459716264, "total_return": 1.8908500391650591, "turnover": 6.648525605117857, "n_trades": 170}
target_fdr=0.35: {"cagr": 0.1471685952943571, "ann_vol": 0.17287835546958263, "sharpe": 0.8809265333729853, "sharpe_excess": 0.879770699557298, "max_drawdown": -0.19797319184575646, "total_return": 1.996020373622435, "turnover": 6.5133163272476615, "n_trades": 195}
friction_multiplier=2.0: {"cagr": 0.138364213886917, "ann_vol": 0.174600100066941, "sharpe": 0.8297923057768005, "sharpe_excess": 0.8287407090898926, "max_drawdown": -0.20008078847269162, "total_return": 1.8171060771271046, "turnover": 6.643171848310002, "n_trades": 185}
LOOKAHEAD_CHECK: signal window ends at close t, fill at open t+1; market bars only, distributions applied after fills; adjacent price ratios for splits; IS targets and daily results match their full-run prefix.
IS: {"cagr": 0.14215244437822117, "ann_vol": 0.17456543388358756, "sharpe": 0.8489627151970948, "sharpe_excess": 0.8478789000770911, "max_drawdown": -0.19936657423073934, "total_return": 1.8929069234993694, "turnover": 6.646483867075486, "n_trades": 185}
BENCHMARK_SPY_IS: {"cagr": 0.13536259480474455, "ann_vol": 0.16513577230311083, "sharpe": 0.8515769818263937, "sharpe_excess": 0.850540652849649, "max_drawdown": -0.2713170030935491, "total_return": 1.7582846352347015, "turnover": 0.12506160028228192, "n_trades": 1}
TRACKING_ERROR_IS: 0.05808556
OOS: {"cagr": 0.1346706753814435, "ann_vol": 0.19840616244903558, "sharpe": 0.7364204770203553, "sharpe_excess": 0.623552116140785, "max_drawdown": -0.390666020749317, "total_return": 2.1082937467317318, "turnover": 6.114591811684501, "n_trades": 299}
BENCHMARK_SPY_OOS: {"cagr": 0.13244075587593773, "ann_vol": 0.16208933629091626, "sharpe": 0.8487518065416535, "sharpe_excess": 0.7106649515328283, "max_drawdown": -0.3000242171647677, "total_return": 2.0538896188780154, "turnover": 0.0, "n_trades": 0}
TRACKING_ERROR_OOS: 0.05493465
FULL: {"cagr": 0.13818847024689096, "ann_vol": 0.18753346806136403, "sharpe": 0.784363292071285, "sharpe_excess": 0.7208085084005703, "max_drawdown": -0.3906660207493169, "total_return": 7.99200450018999, "turnover": 6.3651134673340435, "n_trades": 484}
BENCHMARK_SPY_FULL: {"cagr": 0.1338160068086922, "ann_vol": 0.16351214005945533, "sharpe": 0.8501583345850231, "sharpe_excess": 0.7772832920105943, "max_drawdown": -0.30002421716476746, "total_return": 7.423496813453946, "turnover": 0.05890413072229087, "n_trades": 1}
TRACKING_ERROR_FULL: 0.05643401
BACKTEST_STATUS: 已回测
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "969_fdr_controlled_portfolio_optimization_fo", "data_range": {"price_start": "2008-06-02", "start": "2009-01-02", "is_end": "2016-12-30", "oos_start": "2017-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.14215244437822117, "ann_vol": 0.17456543388358756, "sharpe": 0.8489627151970948, "sharpe_excess": 0.8478789000770911, "max_drawdown": -0.19936657423073934, "total_return": 1.8929069234993694, "turnover": 6.646483867075486, "n_trades": 185}, "oos": {"cagr": 0.1346706753814435, "ann_vol": 0.19840616244903558, "sharpe": 0.7364204770203553, "sharpe_excess": 0.623552116140785, "max_drawdown": -0.390666020749317, "total_return": 2.1082937467317318, "turnover": 6.114591811684501, "n_trades": 299}, "full": {"cagr": 0.13818847024689096, "ann_vol": 0.18753346806136403, "sharpe": 0.784363292071285, "sharpe_excess": 0.7208085084005703, "max_drawdown": -0.3906660207493169, "total_return": 7.99200450018999, "turnover": 6.3651134673340435, "n_trades": 484}, "benchmark": {"cagr": 0.1338160068086922, "ann_vol": 0.16351214005945533, "sharpe": 0.8501583345850231, "sharpe_excess": 0.7772832920105943, "max_drawdown": -0.30002421716476746, "total_return": 7.423496813453946, "turnover": 0.05890413072229087, "n_trades": 1}}
```
