# backtest_results — 1039_momentum_integrated_multi_task_stock_rec

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C470；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1039_momentum_integrated_multi_task_stock_rec && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:45:40 CET；耗时：65s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1039_momentum_integrated_multi_task_stock_rec/logs/run_20261129_104540.log
- 日志 sha256：4d2226ca9102e576191c048a8edc736b830d7c3a2993192bd6d09f6214535d79
- 全样本 n_trades：1371
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:41:48+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus forward ex-date cash reinvestment at the open
YAHOO_COVERAGE: 58/79 symbols
YAHOO_NO_BARS: 600001.SS, 600002.SS, 600003.SS, 600005.SS, 600013.SS, 600014.SS, 600024.SS, 600032.SS, 600034.SS, 000003.SZ, 000004.SZ, 000005.SZ, 000013.SZ, 000015.SZ, 000016.SZ, 000018.SZ, 000022.SZ, 000023.SZ, 000024.SZ, 000033.SZ, 000038.SZ
ROBUSTNESS (IS ONLY)
ROBUSTNESS_IS momentum_3_5: {"cagr": 0.1877841216362628, "ann_vol": 0.4334394325240031, "sharpe": 0.6166048368636983, "sharpe_excess": 0.6126152839765848, "max_drawdown": -0.457571531016717, "total_return": 0.39549984165904606, "turnover": 17.935893814609077, "n_trades": 423}
ROBUSTNESS_IS momentum_5_7: {"cagr": 0.29434544989530287, "ann_vol": 0.41758610859433776, "sharpe": 0.8293864219535492, "sharpe_excess": 0.8252451901143506, "max_drawdown": -0.4311125328095814, "total_return": 0.6481096572750997, "turnover": 18.437964778396353, "n_trades": 431}
ROBUSTNESS_IS return_head_only: {"cagr": 0.313085055324805, "ann_vol": 0.44336720440119604, "sharpe": 0.8392515286517841, "sharpe_excess": 0.8353462806717061, "max_drawdown": -0.4410013677018144, "total_return": 0.6946306589839641, "turnover": 17.284297912115473, "n_trades": 412}
ROBUSTNESS_IS double_commission_slippage: {"cagr": 0.1836860599608614, "ann_vol": 0.42770039956059663, "sharpe": 0.6111644484578438, "sharpe_excess": 0.6071223714562684, "max_drawdown": -0.47373138225202915, "total_return": 0.3861911680858756, "turnover": 18.56043753392538, "n_trades": 423}
FIT_CUTOFF_CLOSES: {"2015Q1": "2014-12-31", "2015Q2": "2015-03-31", "2015Q3": "2015-06-30", "2015Q4": "2015-09-30", "2016Q1": "2015-12-31", "2016Q2": "2016-03-31", "2016Q3": "2016-06-30", "2016Q4": "2016-09-30", "oos": "2016-12-30"}
IS: {"cagr": 0.22851436417091553, "ann_vol": 0.4268447976444985, "sharpe": 0.698595312064175, "sharpe_excess": 0.694544527434186, "max_drawdown": -0.46904698632843456, "total_return": 0.48965446168330407, "turnover": 18.597334066042595, "n_trades": 423}
BENCHMARK_IS: {"cagr": -0.02449724455751856, "ann_vol": 0.3496188904501755, "sharpe": 0.1056143934103284, "sharpe_excess": 0.10067382339827526, "max_drawdown": -0.45450324413207066, "total_return": -0.04689465373426971, "turnover": 0.5153627171885736, "n_trades": 1}
OOS: {"cagr": -0.10967793010423721, "ann_vol": 0.2353611316211205, "sharpe": -0.37527177632517605, "sharpe_excess": -0.4306228530869428, "max_drawdown": -0.5528458177067042, "total_return": -0.3611541058754466, "turnover": 19.27268005876021, "n_trades": 948}
BENCHMARK_OOS: {"cagr": 0.14286814466968534, "ann_vol": 0.1978724668460276, "sharpe": 0.7740303750648397, "sharpe_excess": 0.7081193657060152, "max_drawdown": -0.3129127530217969, "total_return": 0.6737837601815577, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": -0.008515626576233948, "ann_vol": 0.3127523823680484, "sharpe": 0.1306698739307733, "sharpe_excess": 0.10108471917938512, "max_drawdown": -0.6647320906417156, "total_return": -0.04834036348930293, "turnover": 19.04694797352309, "n_trades": 1371}
BENCHMARK_FULL: {"cagr": 0.08395382897971504, "ann_vol": 0.25859207812770096, "sharpe": 0.442041042992712, "sharpe_excess": 0.40625667506313135, "max_drawdown": -0.45450324413207066, "total_return": 0.5952922503218003, "turnover": 0.17225822327946846, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
RUN_STATUS: 已回测 (pending review)
RESULTS_JSON: {"strategy": "1039_momentum_integrated_multi_task_stock_rec", "data_range": {"start": "2015-01-05", "end": "2020-12-31"}, "is": {"cagr": 0.22851436417091553, "ann_vol": 0.4268447976444985, "sharpe": 0.698595312064175, "sharpe_excess": 0.694544527434186, "max_drawdown": -0.46904698632843456, "total_return": 0.48965446168330407, "turnover": 18.597334066042595, "n_trades": 423}, "oos": {"cagr": -0.10967793010423721, "ann_vol": 0.2353611316211205, "sharpe": -0.37527177632517605, "sharpe_excess": -0.4306228530869428, "max_drawdown": -0.5528458177067042, "total_return": -0.3611541058754466, "turnover": 19.27268005876021, "n_trades": 948}, "full": {"cagr": -0.008515626576233948, "ann_vol": 0.3127523823680484, "sharpe": 0.1306698739307733, "sharpe_excess": 0.10108471917938512, "max_drawdown": -0.6647320906417156, "total_return": -0.04834036348930293, "turnover": 19.04694797352309, "n_trades": 1371}, "benchmark": {"name": "510300.SS", "is": {"cagr": -0.02449724455751856, "ann_vol": 0.3496188904501755, "sharpe": 0.1056143934103284, "sharpe_excess": 0.10067382339827526, "max_drawdown": -0.45450324413207066, "total_return": -0.04689465373426971, "turnover": 0.5153627171885736, "n_trades": 1}, "oos": {"cagr": 0.14286814466968534, "ann_vol": 0.1978724668460276, "sharpe": 0.7740303750648397, "sharpe_excess": 0.7081193657060152, "max_drawdown": -0.3129127530217969, "total_return": 0.6737837601815577, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.08395382897971504, "ann_vol": 0.25859207812770096, "sharpe": 0.442041042992712, "sharpe_excess": 0.40625667506313135, "max_drawdown": -0.45450324413207066, "total_return": 0.5952922503218003, "turnover": 0.17225822327946846, "n_trades": 1}}}
```
