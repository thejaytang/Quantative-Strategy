# backtest_results — 610_weighted_selection_from_elliptical_distr

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C205；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/610_weighted_selection_from_elliptical_distr && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:27:29 CET；耗时：176s；退出码：0
- 日志路径：/workspace/investment-system/strategies/610_weighted_selection_from_elliptical_distr/logs/run_20261127_182729.log
- 日志 sha256：044a2744b976f6d3adeacbac514ac1e74bc41513bbbcd7b9db0b141ad55196b1
- 全样本 n_trades：1068
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/610_weighted_selection_from_elliptical_distr/strategy.py:79: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(handle, index_col=0, parse_dates=True, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-27T17:20:58.712466+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted open and close
WARMUP_AND_DATA: 2008-01-02 through 2025-12-31
ROBUSTNESS (IS only, one change at a time)
IS default: {"cagr": 0.05988295121936349, "ann_vol": 0.08972764867236148, "sharpe": 0.6931590793150865, "sharpe_excess": 0.687451550791438, "max_drawdown": -0.1322242356128771, "total_return": 0.5913384687360714, "turnover": 7.497623167371359, "n_trades": 535}
IS bandwidth=0.8 semideviation_cap=0.1: {"cagr": 0.05293898523466001, "ann_vol": 0.0892908156906259, "sharpe": 0.6224825060291463, "sharpe_excess": 0.6167211658003854, "max_drawdown": -0.1322242356128781, "total_return": 0.5099373973246728, "turnover": 8.013717777077108, "n_trades": 549}
IS bandwidth=1.2 semideviation_cap=0.1: {"cagr": 0.0628137295918354, "ann_vol": 0.08958784201519154, "sharpe": 0.7249306743023192, "sharpe_excess": 0.7192427251829071, "max_drawdown": -0.13222423561287688, "total_return": 0.6268304112488885, "turnover": 7.2803123346253535, "n_trades": 533}
IS bandwidth=1 semideviation_cap=0.08: {"cagr": 0.060012703655458965, "ann_vol": 0.08966872227898516, "sharpe": 0.6949206498141528, "sharpe_excess": 0.6892074263496137, "max_drawdown": -0.132224235612876, "total_return": 0.5928953273835071, "turnover": 7.499853291122514, "n_trades": 542}
IS bandwidth=1 semideviation_cap=0.12: {"cagr": 0.05988295121936349, "ann_vol": 0.08972764867236148, "sharpe": 0.6931590793150865, "sharpe_excess": 0.687451550791438, "max_drawdown": -0.1322242356128771, "total_return": 0.5913384687360714, "turnover": 7.497623167371359, "n_trades": 535}
IS cost=15bps slippage=15bps: {"cagr": 0.04409967527934122, "ann_vol": 0.0901021932762733, "sharpe": 0.5241045395061171, "sharpe_excess": 0.5185016679564431, "max_drawdown": -0.14535573345757735, "total_return": 0.41160298149134245, "turnover": 7.489990412463744, "n_trades": 535}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: month-end close signal, open after 1 session(s), opening-value sizing
LOOK_AHEAD_CHECK: ETF observations only, training outcomes end by the signal open, no macro revisions
LOOK_AHEAD_CHECK: per-symbol adjusted price ratios, matching open and close adjustment basis
LOOK_AHEAD_CHECK: truncated IS replay matches full-run IS exactly, alternatives run on IS only
BENCHMARK_WEIGHTS: {"SPY": 0.6, "IEF": 0.4}
IS: {"cagr": 0.05988295121936349, "ann_vol": 0.08972764867236148, "sharpe": 0.6931590793150865, "sharpe_excess": 0.687451550791438, "max_drawdown": -0.1322242356128771, "total_return": 0.5913384687360714, "turnover": 7.497623167371359, "n_trades": 535}
OOS: {"cagr": 0.06464522794200578, "ann_vol": 0.11253718885779436, "sharpe": 0.613092882292149, "sharpe_excess": 0.39722756197326814, "max_drawdown": -0.23969942578744696, "total_return": 0.6485400952888993, "turnover": 6.92844787787685, "n_trades": 533}
FULL: {"cagr": 0.06226023736752295, "ann_vol": 0.10175538973977286, "sharpe": 0.6446238589013418, "sharpe_excess": 0.5228267378946997, "max_drawdown": -0.23969942578744652, "total_return": 1.6233852708870469, "turnover": 7.21317696777557, "n_trades": 1068}
BENCHMARK: {"cagr": 0.09721175216853717, "ann_vol": 0.0981808023445462, "sharpe": 0.9942160087144445, "sharpe_excess": 0.8674295916815009, "max_drawdown": -0.21210159308196752, "total_return": 3.3991436998996436, "turnover": 0.27705757197700864, "n_trades": 384}
STATUS: 已回测，待审查
RESULTS_JSON: {"strategy": "610_weighted_selection_from_elliptical_distr", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.05988295121936349, "ann_vol": 0.08972764867236148, "sharpe": 0.6931590793150865, "sharpe_excess": 0.687451550791438, "max_drawdown": -0.1322242356128771, "total_return": 0.5913384687360714, "turnover": 7.497623167371359, "n_trades": 535}, "oos": {"cagr": 0.06464522794200578, "ann_vol": 0.11253718885779436, "sharpe": 0.613092882292149, "sharpe_excess": 0.39722756197326814, "max_drawdown": -0.23969942578744696, "total_return": 0.6485400952888993, "turnover": 6.92844787787685, "n_trades": 533}, "full": {"cagr": 0.06226023736752295, "ann_vol": 0.10175538973977286, "sharpe": 0.6446238589013418, "sharpe_excess": 0.5228267378946997, "max_drawdown": -0.23969942578744652, "total_return": 1.6233852708870469, "turnover": 7.21317696777557, "n_trades": 1068}, "benchmark": {"cagr": 0.09721175216853717, "ann_vol": 0.0981808023445462, "sharpe": 0.9942160087144445, "sharpe_excess": 0.8674295916815009, "max_drawdown": -0.21210159308196752, "total_return": 3.3991436998996436, "turnover": 0.27705757197700864, "n_trades": 384}}
```
