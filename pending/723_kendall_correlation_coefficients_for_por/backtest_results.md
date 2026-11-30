# backtest_results — 723_kendall_correlation_coefficients_for_por

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C281；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/723_kendall_correlation_coefficients_for_por && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:29:20 CET；耗时：14s；退出码：0
- 日志路径：/workspace/investment-system/strategies/723_kendall_correlation_coefficients_for_por/logs/run_20261127_192920.log
- 日志 sha256：8f0feabcb4cba280e5233ed34b0fc80cd498c378ec627533b848a275b3054dfc
- 全样本 n_trades：2759
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:23:31+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-normalized OHLC; forward total-return indices with ex-date distributions reinvested at the open
ROBUSTNESS: IS only
Kendall ICVC, 45 sessions: {"cagr": 0.038964054483565214, "ann_vol": 0.032245099697967655, "sharpe": 1.2016348103918135, "sharpe_excess": 1.1789865148619698, "max_drawdown": -0.05784728788632543, "total_return": 0.3570834474911788, "turnover": 5.23252329574571, "n_trades": 1561}
Kendall ICVC, 75 sessions: {"cagr": 0.03922927068291959, "ann_vol": 0.031256388545559066, "sharpe": 1.2468075331597508, "sharpe_excess": 1.222377239085692, "max_drawdown": -0.0622141963815489, "total_return": 0.35985317277182927, "turnover": 3.83625855220847, "n_trades": 1456}
Pearson ICVC: {"cagr": 0.0399065000622425, "ann_vol": 0.031403783102478496, "sharpe": 1.2618493605515984, "sharpe_excess": 1.2376719868969097, "max_drawdown": -0.05924759254685874, "total_return": 0.366948112317794, "turnover": 4.377716155415142, "n_trades": 1456}
Kendall ICVC, 2x cost and slippage: {"cagr": 0.036036142974926966, "ann_vol": 0.03164924479552101, "sharpe": 1.134474593313763, "sharpe_excess": 1.1114037823439173, "max_drawdown": -0.06015677956476617, "total_return": 0.32683285373863913, "turnover": 4.329614626141928, "n_trades": 1470}
DEFAULT IS: {"cagr": 0.04053327539598173, "ann_vol": 0.031590678384760346, "sharpe": 1.273646755173211, "sharpe_excess": 1.2493571055859132, "max_drawdown": -0.059615919835720455, "total_return": 0.373543306755719, "turnover": 4.330565803893689, "n_trades": 1470}
DEFAULT OOS: {"cagr": 0.030702190652525774, "ann_vol": 0.042188116773205074, "sharpe": 0.7379983566168296, "sharpe_excess": 0.16237756962750113, "max_drawdown": -0.12391741724025351, "total_return": 0.27293144060282626, "turnover": 3.1016917718444605, "n_trades": 1289}
DEFAULT FULL: {"cagr": 0.035608510294647955, "ann_vol": 0.03726186620383976, "sharpe": 0.9577438853774672, "sharpe_excess": 0.6237288272153123, "max_drawdown": -0.12391741724025351, "total_return": 0.748426460198909, "turnover": 3.716434174059942, "n_trades": 2759}
BENCHMARK IS: {"cagr": 0.08120996784204682, "ann_vol": 0.10160984694504323, "sharpe": 0.8193955808456779, "sharpe_excess": 0.8132591049455706, "max_drawdown": -0.13599323101145655, "total_return": 0.8658496096725667, "turnover": 0.4420373925038657, "n_trades": 2688}
BENCHMARK OOS: {"cagr": 0.09034094334152143, "ann_vol": 0.12587116796851813, "sharpe": 0.7505141024974255, "sharpe_excess": 0.5574547472997526, "max_drawdown": -0.2612205037259815, "total_return": 0.99412914244093, "turnover": 0.35789239848992876, "n_trades": 2688}
BENCHMARK FULL: {"cagr": 0.08576358790768324, "ann_vol": 0.11436588859216029, "sharpe": 0.7769850657275283, "sharpe_excess": 0.6682096348494437, "max_drawdown": -0.2612205037259817, "total_return": 2.720745082060065, "turnover": 0.3999858062806979, "n_trades": 5376}
PARAM_COMBOS_TRIED: 5
BACKTEST_STATUS: 已回测
RESULTS_JSON: {"strategy": "723_ kendall_correlation_coefficients_for_por", "data_range": {"data_start": "2009-01-02", "start": "2010-01-04", "is_end": "2017-12-29", "oos_start": "2018-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.04053327539598173, "ann_vol": 0.031590678384760346, "sharpe": 1.273646755173211, "sharpe_excess": 1.2493571055859132, "max_drawdown": -0.059615919835720455, "total_return": 0.373543306755719, "turnover": 4.330565803893689, "n_trades": 1470}, "oos": {"cagr": 0.030702190652525774, "ann_vol": 0.042188116773205074, "sharpe": 0.7379983566168296, "sharpe_excess": 0.16237756962750113, "max_drawdown": -0.12391741724025351, "total_return": 0.27293144060282626, "turnover": 3.1016917718444605, "n_trades": 1289}, "full": {"cagr": 0.035608510294647955, "ann_vol": 0.03726186620383976, "sharpe": 0.9577438853774672, "sharpe_excess": 0.6237288272153123, "max_drawdown": -0.12391741724025351, "total_return": 0.748426460198909, "turnover": 3.716434174059942, "n_trades": 2759}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.08576358790768324, "ann_vol": 0.11436588859216029, "sharpe": 0.7769850657275283, "sharpe_excess": 0.6682096348494437, "max_drawdown": -0.2612205037259817, "total_return": 2.720745082060065, "turnover": 0.3999858062806979, "n_trades": 5376, "is": {"cagr": 0.08120996784204682, "ann_vol": 0.10160984694504323, "sharpe": 0.8193955808456779, "sharpe_excess": 0.8132591049455706, "max_drawdown": -0.13599323101145655, "total_return": 0.8658496096725667, "turnover": 0.4420373925038657, "n_trades": 2688}, "oos": {"cagr": 0.09034094334152143, "ann_vol": 0.12587116796851813, "sharpe": 0.7505141024974255, "sharpe_excess": 0.5574547472997526, "max_drawdown": -0.2612205037259815, "total_return": 0.99412914244093, "turnover": 0.35789239848992876, "n_trades": 2688}, "full": {"cagr": 0.08576358790768324, "ann_vol": 0.11436588859216029, "sharpe": 0.7769850657275283, "sharpe_excess": 0.6682096348494437, "max_drawdown": -0.2612205037259817, "total_return": 2.720745082060065, "turnover": 0.3999858062806979, "n_trades": 5376}}}
```
