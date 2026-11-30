# backtest_results — 1102_non_convex_portfolio_optimization_via_en

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C562；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1102_non_convex_portfolio_optimization_via_en && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:55:22 CET；耗时：14s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1102_non_convex_portfolio_optimization_via_en/logs/run_20261129_145522.log
- 日志 sha256：089e1a25a2e7302f52d8fdf34b2198c75d89b72df2e2f6ebeb0132dfe4f8594a
- 全样本 n_trades：708
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:52:09+00:00
PRICE_ADJUSTMENT: Yahoo Finance via yfinance auto_adjust=True, split- and distribution-adjusted OHLC ratios
ROBUSTNESS (IS only)
cardinality=7 {"cagr": 0.12171679043833938, "ann_vol": 0.17787278037131599, "sharpe": 0.7352237179265191, "sharpe_excess": 0.7095266225232959, "max_drawdown": -0.38187862023389874, "total_return": 3.4431407547644035, "turnover": 4.070715038816265, "n_trades": 542, "tracking_error": 0.03880333533680195}
cardinality=9 {"cagr": 0.1126635203329136, "ann_vol": 0.17782276819577833, "sharpe": 0.689819289145408, "sharpe_excess": 0.6641198011607677, "max_drawdown": -0.39945069697795776, "total_return": 2.99939325675907, "turnover": 2.8618303293992113, "n_trades": 625, "tracking_error": 0.042803283110235506}
coupling_base=0.4 {"cagr": 0.11018327625225721, "ann_vol": 0.18146014325932394, "sharpe": 0.6672782768732587, "sharpe_excess": 0.6421100080496247, "max_drawdown": -0.38648626562842125, "total_return": 2.88517245129321, "turnover": 3.1655705956838567, "n_trades": 572, "tracking_error": 0.04137123434479531}
coupling_base=0.6 {"cagr": 0.10840271139401936, "ann_vol": 0.17831830265302656, "sharpe": 0.666873003763286, "sharpe_excess": 0.64123823688743, "max_drawdown": -0.39683935250580993, "total_return": 2.805038435103406, "turnover": 3.2415962480090803, "n_trades": 576, "tracking_error": 0.04284779145457723}
total_cost_bps=30 {"cagr": 0.10326738148125103, "ann_vol": 0.17795664834402516, "sharpe": 0.6417089912886513, "sharpe_excess": 0.6160600070926772, "max_drawdown": -0.37810934641575167, "total_return": 2.5823881946020033, "turnover": 3.1254695220888356, "n_trades": 570, "tracking_error": 0.04032571840820676}
IS: {"cagr": 0.10845962976949597, "ann_vol": 0.17792450740333324, "sharpe": 0.6681884582534648, "sharpe_excess": 0.6425225909077295, "max_drawdown": -0.37810934641575167, "total_return": 2.8075762524241212, "turnover": 3.127355567538109, "n_trades": 570}
BENCHMARK SPY IS: {"cagr": 0.11996504338793912, "ann_vol": 0.1760956732127548, "sharpe": 0.7319163367098996, "sharpe_excess": 0.7059586826463017, "max_drawdown": -0.3371725225085368, "total_return": 3.3538860175184118, "turnover": 0.07690176227101889, "n_trades": 1}
TRACKING_ERROR IS: 0.04004730
OOS: {"cagr": 0.139601603214206, "ann_vol": 0.14347165000107112, "sharpe": 0.9825088055500322, "sharpe_excess": 0.6560810641788349, "max_drawdown": -0.17851092752097053, "total_return": 0.47692456012736906, "turnover": 3.6462347972183053, "n_trades": 138}
BENCHMARK SPY OOS: {"cagr": 0.23004738833940874, "ann_vol": 0.15343283709838346, "sharpe": 1.4262037775359055, "sharpe_excess": 1.1205711079813672, "max_drawdown": -0.1875522083543728, "total_return": 0.8549755892076343, "turnover": 0.0, "n_trades": 0}
TRACKING_ERROR OOS: 0.05645891
FULL: {"cagr": 0.11421403415446241, "ann_vol": 0.17199558755090608, "sharpe": 0.7152070738454913, "sharpe_excess": 0.6427383200296701, "max_drawdown": -0.37810934641575167, "total_return": 4.623502881762952, "turnover": 3.224323057776555, "n_trades": 708}
BENCHMARK SPY FULL: {"cagr": 0.13976070239317284, "ann_vol": 0.17208354522991845, "sharpe": 0.8466528370585548, "sharpe_excess": 0.7741956686841607, "max_drawdown": -0.3371725225085368, "total_return": 7.076352280689077, "turnover": 0.06253045878498355, "n_trades": 1}
TRACKING_ERROR FULL: 0.04360995
EXECUTION_CHECK: fill_lag=1, vix_lag=1, min_cash=0.000000000000
BACKTEST_STATUS: 已回测（待复核）
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1102_non_convex_portfolio_optimization_via_en", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "is_end": "2022-12-30", "oos_start": "2023-01-03"}, "is": {"cagr": 0.10845962976949597, "ann_vol": 0.17792450740333324, "sharpe": 0.6681884582534648, "sharpe_excess": 0.6425225909077295, "max_drawdown": -0.37810934641575167, "total_return": 2.8075762524241212, "turnover": 3.127355567538109, "n_trades": 570}, "oos": {"cagr": 0.139601603214206, "ann_vol": 0.14347165000107112, "sharpe": 0.9825088055500322, "sharpe_excess": 0.6560810641788349, "max_drawdown": -0.17851092752097053, "total_return": 0.47692456012736906, "turnover": 3.6462347972183053, "n_trades": 138}, "full": {"cagr": 0.11421403415446241, "ann_vol": 0.17199558755090608, "sharpe": 0.7152070738454913, "sharpe_excess": 0.6427383200296701, "max_drawdown": -0.37810934641575167, "total_return": 4.623502881762952, "turnover": 3.224323057776555, "n_trades": 708}, "benchmark": {"cagr": 0.13976070239317284, "ann_vol": 0.17208354522991845, "sharpe": 0.8466528370585548, "sharpe_excess": 0.7741956686841607, "max_drawdown": -0.3371725225085368, "total_return": 7.076352280689077, "turnover": 0.06253045878498355, "n_trades": 1}}
```
