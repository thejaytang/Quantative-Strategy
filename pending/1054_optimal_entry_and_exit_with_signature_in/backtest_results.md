# backtest_results — 1054_optimal_entry_and_exit_with_signature_in

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C492；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1054_optimal_entry_and_exit_with_signature_in && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:50:23 CET；耗时：31s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1054_optimal_entry_and_exit_with_signature_in/logs/run_20261129_105023.log
- 日志 sha256：aa0448718911bee86fa74ce87550b701bd6fdbcd82219db613ac5d332e924f62
- 全样本 n_trades：3176
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:45:00+00:00
PRICE_ADJUSTMENT: Yahoo Adj Close total return for signals/BIL; Yahoo split-adjusted Open/Close for fills/marks with separate ex-date distributions
ROBUSTNESS (IS only)
  horizon_sessions=16: {"cagr": -0.019606907247695204, "ann_vol": 0.024377579639070054, "sharpe": -0.800045839886857, "sharpe_excess": -1.5626896922445421, "max_drawdown": -0.12140533842153778, "total_return": -0.0984542324013532, "turnover": 24.416661764346358, "n_trades": 1482}
  horizon_sessions=24: {"cagr": -0.022392835387255783, "ann_vol": 0.02388055493340691, "sharpe": -0.936382047526363, "sharpe_excess": -1.7124889546637139, "max_drawdown": -0.13592478272730601, "total_return": -0.11178297434616968, "turnover": 20.68297992684721, "n_trades": 1254}
  threshold=0.04: {"cagr": -0.029483827066350998, "ann_vol": 0.024350299430468045, "sharpe": -1.2167885951974007, "sharpe_excess": -1.9780752956796515, "max_drawdown": -0.15467689745539437, "total_return": -0.14499061009016023, "turnover": 23.45780257043906, "n_trades": 1422}
  threshold=0.06: {"cagr": -0.02118006801482253, "ann_vol": 0.023416813622753534, "sharpe": -0.9024277579607156, "sharpe_excess": -1.693290947654738, "max_drawdown": -0.11642699983301397, "total_return": -0.10600045493901578, "turnover": 21.53472343512428, "n_trades": 1306}
  commission and slippage x2: {"cagr": -0.04430858707259078, "ann_vol": 0.02345014541075979, "sharpe": -1.9206948351172861, "sharpe_excess": -2.7027449600811884, "max_drawdown": -0.21709240770477145, "total_return": -0.21117574182681798, "turnover": 22.15761445155996, "n_trades": 1352}
IS completed pair round trips: 343; OOS: 450
Benchmark: 100-session rolling spread bands, 0.1 standard deviations (full period)
IS: {"cagr": -0.020610541410182037, "ann_vol": 0.02374966904564091, "sharpe": -0.8649557154580081, "sharpe_excess": -1.645762145171439, "max_drawdown": -0.11573782761061702, "total_return": -0.1032744430820921, "turnover": 22.661276838418388, "n_trades": 1378}
OOS: {"cagr": -0.08260350224110513, "ann_vol": 0.023531810796278783, "sharpe": -3.651412257902361, "sharpe_excess": -5.544389944736227, "max_drawdown": -0.14351177841946827, "total_return": -0.14004666273270228, "turnover": 84.92351237351646, "n_trades": 1798}
FULL: {"cagr": -0.03652665759241991, "ann_vol": 0.023755773285733337, "sharpe": -1.5543608269010945, "sharpe_excess": -2.600226034672485, "max_drawdown": -0.23999124234226266, "total_return": -0.22885786471556913, "turnover": 38.2622119923833, "n_trades": 3176}
BENCHMARK: {"cagr": -0.002857135670898403, "ann_vol": 0.02444322643116306, "sharpe": -0.1048397077977192, "sharpe_excess": -1.1312704006283962, "max_drawdown": -0.08241119077886061, "total_return": -0.019784819271829845, "turnover": 8.049824385953967, "n_trades": 624}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1054_optimal_entry_and_exit_with_signature_in", "data_range": {"start": "2019-01-02", "end": "2025-12-31", "oos_start": "2024-04-01"}, "is": {"cagr": -0.020610541410182037, "ann_vol": 0.02374966904564091, "sharpe": -0.8649557154580081, "sharpe_excess": -1.645762145171439, "max_drawdown": -0.11573782761061702, "total_return": -0.1032744430820921, "turnover": 22.661276838418388, "n_trades": 1378}, "oos": {"cagr": -0.08260350224110513, "ann_vol": 0.023531810796278783, "sharpe": -3.651412257902361, "sharpe_excess": -5.544389944736227, "max_drawdown": -0.14351177841946827, "total_return": -0.14004666273270228, "turnover": 84.92351237351646, "n_trades": 1798}, "full": {"cagr": -0.03652665759241991, "ann_vol": 0.023755773285733337, "sharpe": -1.5543608269010945, "sharpe_excess": -2.600226034672485, "max_drawdown": -0.23999124234226266, "total_return": -0.22885786471556913, "turnover": 38.2622119923833, "n_trades": 3176}, "benchmark": {"cagr": -0.002857135670898403, "ann_vol": 0.02444322643116306, "sharpe": -0.1048397077977192, "sharpe_excess": -1.1312704006283962, "max_drawdown": -0.08241119077886061, "total_return": -0.019784819271829845, "turnover": 8.049824385953967, "n_trades": 624}}
```
