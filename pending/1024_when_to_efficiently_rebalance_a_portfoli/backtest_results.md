# backtest_results — 1024_when_to_efficiently_rebalance_a_portfoli

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C449；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1024_when_to_efficiently_rebalance_a_portfoli && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 03:11:49 CET；耗时：0s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1024_when_to_efficiently_rebalance_a_portfoli/logs/run_20261129_031149.log
- 日志 sha256：3e808ff6ba4ebba3d834e5e61d581bd7e9f4eb505e2ab894a153623b8cfed14f
- 全样本 n_trades：186
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T02:09:25.077878+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close (yfinance auto_adjust=False); distributions reinvested at the ex-date open for prior positions
ROBUSTNESS (IS ONLY)
ellipsoid_radius=0.025: {"cagr": 0.10007824894137207, "ann_vol": 0.08631894315549125, "sharpe": 1.148335690729999, "sharpe_excess": 1.1362732863462621, "max_drawdown": -0.1555700015919267, "total_return": 1.3567800981720524, "turnover": 2.6247261703657454, "n_trades": 132} tracking_error=0.001930 rebalance_days=44
ellipsoid_radius=0.035: {"cagr": 0.10053869356293532, "ann_vol": 0.08638120009612041, "sharpe": 1.1524167420991671, "sharpe_excess": 1.1403785463146554, "max_drawdown": -0.15575726993677286, "total_return": 1.3656611965294938, "turnover": 2.2393574135064793, "n_trades": 72} tracking_error=0.002551 rebalance_days=24
lookback_sessions=20: {"cagr": 0.09998654531250173, "ann_vol": 0.08639056290998982, "sharpe": 1.1464903591295108, "sharpe_excess": 1.134437007144151, "max_drawdown": -0.15640306347448685, "total_return": 1.3550148528133095, "turnover": 2.33018462270252, "n_trades": 96} tracking_error=0.002258 rebalance_days=32
lookback_sessions=45: {"cagr": 0.10005206118324272, "ann_vol": 0.08641635394952872, "sharpe": 1.1468630933037454, "sharpe_excess": 1.1348222964297925, "max_drawdown": -0.15603463993171796, "total_return": 1.356275878043557, "turnover": 2.3344754513547685, "n_trades": 93} tracking_error=0.002225 rebalance_days=31
cost_and_slippage_multiplier=2.0: {"cagr": 0.09994070023726498, "ann_vol": 0.08644385146388138, "sharpe": 1.1453531398351566, "sharpe_excess": 1.1333356127514789, "max_drawdown": -0.15683981973853067, "total_return": 1.3541328005072404, "turnover": 2.355621139608565, "n_trades": 96} tracking_error=0.002277 rebalance_days=32
BENCHMARK: same target weights with monthly rebalancing
STRATEGY IS: {"cagr": 0.1000848660392768, "ann_vol": 0.08644930211986591, "sharpe": 1.1468028485627986, "sharpe_excess": 1.1347842002591273, "max_drawdown": -0.15679523409533624, "total_return": 1.3569075192116613, "turnover": 2.3560388308470874, "n_trades": 96} tracking_error=0.002224 rebalance_days=32
BENCHMARK IS: {"cagr": 0.10050802808955805, "ann_vol": 0.08577893853263006, "sharpe": 1.1595758560186755, "sharpe_excess": 1.1473643855027669, "max_drawdown": -0.15643835417878504, "total_return": 1.365068794911116, "turnover": 3.2495827622472246, "n_trades": 324} tracking_error=0.003114 rebalance_days=108
STRATEGY OOS: {"cagr": 0.10144890408113083, "ann_vol": 0.1099169435735122, "sharpe": 0.9342362492058521, "sharpe_excess": 0.7132043710429999, "max_drawdown": -0.1921973899431847, "total_return": 1.1621320529143722, "turnover": 1.3982810692117034, "n_trades": 90} tracking_error=0.002569 rebalance_days=30
BENCHMARK OOS: {"cagr": 0.10086379317146266, "ann_vol": 0.10786307723859676, "sharpe": 0.9450278521624165, "sharpe_excess": 0.7198014295497484, "max_drawdown": -0.19325134849592784, "total_return": 1.1529832870971233, "turnover": 1.9035810899372363, "n_trades": 288} tracking_error=0.005371 rebalance_days=96
STRATEGY FULL: {"cagr": 0.10072616170075555, "ann_vol": 0.09817552297643285, "sharpe": 1.0268238552696853, "sharpe_excess": 0.9052828614440511, "max_drawdown": -0.19219738994318514, "total_return": 4.095945293042412, "turnover": 3.754319900058791, "n_trades": 186} tracking_error=0.002392 rebalance_days=62
BENCHMARK FULL: {"cagr": 0.10067532985152661, "ann_vol": 0.09678314645372449, "sharpe": 1.039717640516946, "sharpe_excess": 0.9163939109908859, "max_drawdown": -0.19325134849592718, "total_return": 4.091953588278602, "turnover": 5.153163852184461, "n_trades": 612} tracking_error=0.004324 rebalance_days=204
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1024_ when_to_efficiently_rebalance_a_portfoli", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.1000848660392768, "ann_vol": 0.08644930211986591, "sharpe": 1.1468028485627986, "sharpe_excess": 1.1347842002591273, "max_drawdown": -0.15679523409533624, "total_return": 1.3569075192116613, "turnover": 2.3560388308470874, "n_trades": 96}, "oos": {"cagr": 0.10144890408113083, "ann_vol": 0.1099169435735122, "sharpe": 0.9342362492058521, "sharpe_excess": 0.7132043710429999, "max_drawdown": -0.1921973899431847, "total_return": 1.1621320529143722, "turnover": 1.3982810692117034, "n_trades": 90}, "full": {"cagr": 0.10072616170075555, "ann_vol": 0.09817552297643285, "sharpe": 1.0268238552696853, "sharpe_excess": 0.9052828614440511, "max_drawdown": -0.19219738994318514, "total_return": 4.095945293042412, "turnover": 3.754319900058791, "n_trades": 186}, "benchmark": {"cagr": 0.10067532985152661, "ann_vol": 0.09678314645372449, "sharpe": 1.039717640516946, "sharpe_excess": 0.9163939109908859, "max_drawdown": -0.19325134849592718, "total_return": 4.091953588278602, "turnover": 5.153163852184461, "n_trades": 612}}
```
