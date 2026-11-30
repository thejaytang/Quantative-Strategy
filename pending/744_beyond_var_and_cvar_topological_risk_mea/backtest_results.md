# backtest_results — 744_beyond_var_and_cvar_topological_risk_mea

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C296；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/744_beyond_var_and_cvar_topological_risk_mea && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:34:57 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/744_beyond_var_and_cvar_topological_risk_mea/logs/run_20261127_193457.log
- 日志 sha256：606af74379087ece2e66e52a7fbc0acacecaafa29a9b23b35753b54f4e90b4d4
- 全样本 n_trades：609
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:30:57+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, forward ex-date total return
ROBUSTNESS: IS only. Variants are fixed diagnostics.
  IS cloud_210 {"cagr": 0.1994600833221547, "ann_vol": 0.22449058138476125, "sharpe": 0.922832479217291, "sharpe_excess": 0.8910948008027304, "max_drawdown": -0.3519465392158041, "total_return": 11.31523904277387, "turnover": 1.0506470448217635, "n_trades": 498}
  IS cloud_294 {"cagr": 0.21261202479325259, "ann_vol": 0.2162127448895303, "sharpe": 0.9999973085093489, "sharpe_excess": 0.967093212425203, "max_drawdown": -0.35194653921580277, "total_return": 13.316172919990168, "turnover": 0.919599918993144, "n_trades": 498}
  IS threshold_85 {"cagr": 0.19372538276018947, "ann_vol": 0.22084676138665923, "sharpe": 0.9126517499246365, "sharpe_excess": 0.8804191163397486, "max_drawdown": -0.351946539215803, "total_return": 10.526789472645916, "turnover": 0.9131330507705469, "n_trades": 498}
  IS threshold_95 {"cagr": 0.21181197115215267, "ann_vol": 0.22788098492421036, "sharpe": 0.9573919977201265, "sharpe_excess": 0.9261524185104292, "max_drawdown": -0.3519465392158042, "total_return": 13.186322215089994, "turnover": 0.7826427136024763, "n_trades": 498}
  IS double_friction {"cagr": 0.19079821058229474, "ann_vol": 0.22215796106728136, "sharpe": 0.8975113066888344, "sharpe_excess": 0.8654607347177196, "max_drawdown": -0.3520623349047908, "total_return": 10.14264041357868, "turnover": 0.7789562240177607, "n_trades": 498}
  IS expected_shortfall_only {"cagr": 0.19468083450621165, "ann_vol": 0.21262479072474222, "sharpe": 0.9433181037605568, "sharpe_excess": 0.9098007366111169, "max_drawdown": -0.3233738963486641, "total_return": 10.654814104578797, "turnover": 1.233340707480269, "n_trades": 498}
IS {"cagr": 0.19125747380048108, "ann_vol": 0.22215912590348583, "sharpe": 0.8992444560871196, "sharpe_excess": 0.8671937167709782, "max_drawdown": -0.35194653921580366, "total_return": 10.202115933358606, "turnover": 0.7792196786818779, "n_trades": 498}
BENCHMARK IS {"cagr": 0.22362132793336897, "ann_vol": 0.23274519098143626, "sharpe": 0.9839163637320489, "sharpe_excess": 0.9533057953939714, "max_drawdown": -0.3519465392158031, "total_return": 15.218700544829197, "turnover": 0.445598469452575, "n_trades": 498}
OOS {"cagr": 0.2288571642401469, "ann_vol": 0.2040331123700879, "sharpe": 1.1118161119661516, "sharpe_excess": 0.8990668987711895, "max_drawdown": -0.2596373247036825, "total_return": 0.880125527953147, "turnover": 1.0720364867051808, "n_trades": 111}
BENCHMARK OOS {"cagr": 0.26431472354531227, "ann_vol": 0.21207205994746528, "sharpe": 1.211737105722099, "sharpe_excess": 1.0070087476131708, "max_drawdown": -0.2596373247036826, "total_return": 1.051316073973279, "turnover": 0.5107454345243803, "n_trades": 111}
FULL {"cagr": 0.19799920027103224, "ann_vol": 0.2189567552146893, "sharpe": 0.9348500963339716, "sharpe_excess": 0.8722390588261747, "max_drawdown": -0.35194653921580366, "total_return": 20.061384133398168, "turnover": 0.8323964784452254, "n_trades": 609}
BENCHMARK FULL {"cagr": 0.23091283749824898, "ann_vol": 0.22910656817808958, "sharpe": 1.0217165040966292, "sharpe_excess": 0.9618586557793964, "max_drawdown": -0.3519465392158031, "total_return": 32.269681126567356, "turnover": 0.4574294402913031, "n_trades": 609}
FILL_AUDIT: monthly_rebalances=203 stress_rebalances=22 min_cash=0.00000000
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "744_beyond_var_and_cvar_topological_risk_mea", "data_range": {"start": "2010-01-04", "end": "2026-11-25"}, "is": {"cagr": 0.19125747380048108, "ann_vol": 0.22215912590348583, "sharpe": 0.8992444560871196, "sharpe_excess": 0.8671937167709782, "max_drawdown": -0.35194653921580366, "total_return": 10.202115933358606, "turnover": 0.7792196786818779, "n_trades": 498}, "oos": {"cagr": 0.2288571642401469, "ann_vol": 0.2040331123700879, "sharpe": 1.1118161119661516, "sharpe_excess": 0.8990668987711895, "max_drawdown": -0.2596373247036825, "total_return": 0.880125527953147, "turnover": 1.0720364867051808, "n_trades": 111}, "full": {"cagr": 0.19799920027103224, "ann_vol": 0.2189567552146893, "sharpe": 0.9348500963339716, "sharpe_excess": 0.8722390588261747, "max_drawdown": -0.35194653921580366, "total_return": 20.061384133398168, "turnover": 0.8323964784452254, "n_trades": 609}, "benchmark": {"name": "Monthly equal weight (AAPL, MSFT, GOOGL)", "is": {"cagr": 0.22362132793336897, "ann_vol": 0.23274519098143626, "sharpe": 0.9839163637320489, "sharpe_excess": 0.9533057953939714, "max_drawdown": -0.3519465392158031, "total_return": 15.218700544829197, "turnover": 0.445598469452575, "n_trades": 498}, "oos": {"cagr": 0.26431472354531227, "ann_vol": 0.21207205994746528, "sharpe": 1.211737105722099, "sharpe_excess": 1.0070087476131708, "max_drawdown": -0.2596373247036826, "total_return": 1.051316073973279, "turnover": 0.5107454345243803, "n_trades": 111}, "full": {"cagr": 0.23091283749824898, "ann_vol": 0.22910656817808958, "sharpe": 1.0217165040966292, "sharpe_excess": 0.9618586557793964, "max_drawdown": -0.3519465392158031, "total_return": 32.269681126567356, "turnover": 0.4574294402913031, "n_trades": 609}}}
```
