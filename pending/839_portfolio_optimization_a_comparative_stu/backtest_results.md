# backtest_results — 839_portfolio_optimization_a_comparative_stu

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C461；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/839_portfolio_optimization_a_comparative_stu && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:10:29 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/839_portfolio_optimization_a_comparative_stu/logs/run_20261128_041029.log
- 日志 sha256：829804e7553e6b61db789a300922db473db3da0cb29b9f3f1d19eee0d4661f61
- 全样本 n_trades：960
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:01:31+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (yfinance auto_adjust=False), cash distributions on ex-date, close-to-close total returns for signals
ROBUSTNESS (IS only)
  lookback_210: {"cagr": 0.1452193399223234, "ann_vol": 0.1944854838188437, "sharpe": 0.7952104678739269, "sharpe_excess": 0.743452430467684, "max_drawdown": -0.341270676753646, "total_return": 0.7201039544710419, "turnover": 8.804785312483656, "n_trades": 480}
  lookback_294: {"cagr": 0.15082041802422874, "ann_vol": 0.1948702527459818, "sharpe": 0.819080522565977, "sharpe_excess": 0.767434195704405, "max_drawdown": -0.34369164861439605, "total_return": 0.7540026065263252, "turnover": 5.925810808510347, "n_trades": 480}
  linkage_single: {"cagr": 0.14516440303799372, "ann_vol": 0.19614122565904635, "sharpe": 0.7898788859526829, "sharpe_excess": 0.7385205586502905, "max_drawdown": -0.3442351190386044, "total_return": 0.7197739203918943, "turnover": 11.607822050241484, "n_trades": 480}
  frictions_x2: {"cagr": 0.1476769114448897, "ann_vol": 0.19413088813032636, "sharpe": 0.8073606938281521, "sharpe_excess": 0.7555098829523283, "max_drawdown": -0.3410921591330379, "total_return": 0.734916506268775, "turnover": 8.721262696187937, "n_trades": 480}
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.1501883807246822, "ann_vol": 0.19411346077197406, "sharpe": 0.8186819084995467, "sharpe_excess": 0.7668270782420489, "max_drawdown": -0.34103821341682306, "total_return": 0.750152545761062, "turnover": 8.730284295666726, "n_trades": 480}
OOS: {"cagr": 0.04388328678743236, "ann_vol": 0.14122134422737073, "sharpe": 0.3747096870314201, "sharpe_excess": 0.10164213241414337, "max_drawdown": -0.17980680952849903, "total_return": 0.18641792338549457, "turnover": 7.088651169754683, "n_trades": 480}
FULL: {"cagr": 0.0958795393140992, "ann_vol": 0.1697958491841837, "sharpe": 0.624566902397879, "sharpe_excess": 0.4814577876937728, "max_drawdown": -0.34103821341682306, "total_return": 1.076412348949681, "turnover": 15.818935465421408, "n_trades": 960}
BENCHMARK: {"name": "mean_variance_max_sharpe", "is": {"cagr": 0.16300497005030823, "ann_vol": 0.234724356905625, "sharpe": 0.7611905980064242, "sharpe_excess": 0.7182578725703352, "max_drawdown": -0.33201592138903124, "total_return": 0.8294741722684202, "turnover": 27.783991777197627, "n_trades": 178}, "oos": {"cagr": 0.10433994265573054, "ann_vol": 0.19154976170048763, "sharpe": 0.6141416947999521, "sharpe_excess": 0.4127537398409585, "max_drawdown": -0.17334334962783915, "total_return": 0.484416959584121, "turnover": 24.917169301891285, "n_trades": 154}, "full": {"cagr": 0.13336584411456687, "ann_vol": 0.21423625464004817, "sharpe": 0.6919006612418975, "sharpe_excess": 0.5784761010750443, "max_drawdown": -0.33201592138903124, "total_return": 1.7157024884363539, "turnover": 52.70116107908892, "n_trades": 332}}
RUN_STATUS: 已回测
RESULTS_JSON: {"strategy": "839_ portfolio_optimization_a_comparative_stu", "data_range": {"start": "2018-01-02", "end": "2025-12-31", "is_end": "2021-12-31", "oos_start": "2022-01-03"}, "is": {"cagr": 0.1501883807246822, "ann_vol": 0.19411346077197406, "sharpe": 0.8186819084995467, "sharpe_excess": 0.7668270782420489, "max_drawdown": -0.34103821341682306, "total_return": 0.750152545761062, "turnover": 8.730284295666726, "n_trades": 480}, "oos": {"cagr": 0.04388328678743236, "ann_vol": 0.14122134422737073, "sharpe": 0.3747096870314201, "sharpe_excess": 0.10164213241414337, "max_drawdown": -0.17980680952849903, "total_return": 0.18641792338549457, "turnover": 7.088651169754683, "n_trades": 480}, "full": {"cagr": 0.0958795393140992, "ann_vol": 0.1697958491841837, "sharpe": 0.624566902397879, "sharpe_excess": 0.4814577876937728, "max_drawdown": -0.34103821341682306, "total_return": 1.076412348949681, "turnover": 15.818935465421408, "n_trades": 960}, "benchmark": {"name": "mean_variance_max_sharpe", "is": {"cagr": 0.16300497005030823, "ann_vol": 0.234724356905625, "sharpe": 0.7611905980064242, "sharpe_excess": 0.7182578725703352, "max_drawdown": -0.33201592138903124, "total_return": 0.8294741722684202, "turnover": 27.783991777197627, "n_trades": 178}, "oos": {"cagr": 0.10433994265573054, "ann_vol": 0.19154976170048763, "sharpe": 0.6141416947999521, "sharpe_excess": 0.4127537398409585, "max_drawdown": -0.17334334962783915, "total_return": 0.484416959584121, "turnover": 24.917169301891285, "n_trades": 154}, "full": {"cagr": 0.13336584411456687, "ann_vol": 0.21423625464004817, "sharpe": 0.6919006612418975, "sharpe_excess": 0.5784761010750443, "max_drawdown": -0.33201592138903124, "total_return": 1.7157024884363539, "turnover": 52.70116107908892, "n_trades": 332}}}
```
