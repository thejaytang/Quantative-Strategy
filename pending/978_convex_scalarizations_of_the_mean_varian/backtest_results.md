# backtest_results — 978_convex_scalarizations_of_the_mean_varian

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C388；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/978_convex_scalarizations_of_the_mean_varian && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:24:01 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/978_convex_scalarizations_of_the_mean_varian/logs/run_20261128_162401.log
- 日志 sha256：160f0c977d5df6630800740d863049498df665ffb262260d6fe14a192c491bd6
- 全样本 n_trades：731
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:19:20+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date distributions
ROBUSTNESS (IS ONLY)
IS skew_weight=0.025 {"cagr": 0.07421673064819401, "ann_vol": 0.04942832026347522, "sharpe": 1.4733110172538888, "sharpe_excess": 1.4604839701518963, "max_drawdown": -0.0593710602239379, "total_return": 0.7715978930999101, "turnover": 1.3694278804643507, "n_trades": 338}
IS skew_weight=0.075 {"cagr": 0.07446328207365815, "ann_vol": 0.04918686286183456, "sharpe": 1.484968104407251, "sharpe_excess": 1.4720786826722871, "max_drawdown": -0.05873659596319769, "total_return": 0.7748485586967946, "turnover": 1.3638309794948706, "n_trades": 332}
IS friction_x2 {"cagr": 0.07362785092351687, "ann_vol": 0.04930332939674045, "sharpe": 1.4657957063219949, "sharpe_excess": 1.452987538496535, "max_drawdown": -0.05925654995297769, "total_return": 0.763854856054581, "turnover": 1.3632296888149382, "n_trades": 335}
IS mean_variance_only {"cagr": 0.08100128938509221, "ann_vol": 0.05762867603123036, "sharpe": 1.3805714555052033, "sharpe_excess": 1.3697363690488702, "max_drawdown": -0.06430432604677905, "total_return": 0.8629748960556634, "turnover": 2.403834529827168, "n_trades": 342}
OFFICIAL IS {"cagr": 0.07435882496767943, "ann_vol": 0.049296682072946005, "sharpe": 1.4797970833528011, "sharpe_excess": 1.4669384455271417, "max_drawdown": -0.05904839111118754, "total_return": 0.7734707039791993, "turnover": 1.3633496067078947, "n_trades": 335}
BENCHMARK EQUAL_WEIGHT IS {"cagr": 0.07022947368631982, "ann_vol": 0.0793764810692944, "sharpe": 0.8948786271329381, "sharpe_excess": 0.8872644371731667, "max_drawdown": -0.11824318746337203, "total_return": 0.7197461315846561, "turnover": 0.438399221231816, "n_trades": 672}
OFFICIAL OOS {"cagr": 0.048007813136220934, "ann_vol": 0.07049057522609041, "sharpe": 0.7004985412104497, "sharpe_excess": 0.3560894898131529, "max_drawdown": -0.16132002838276482, "total_return": 0.45382490869308323, "turnover": 1.3256894094014402, "n_trades": 396}
BENCHMARK EQUAL_WEIGHT OOS {"cagr": 0.09393575600652682, "ann_vol": 0.10330823659295241, "sharpe": 0.9209266354908644, "sharpe_excess": 0.6856422302884954, "max_drawdown": -0.1910440271714582, "total_return": 1.0472029322856455, "turnover": 0.3305049830820623, "n_trades": 672}
OFFICIAL FULL {"cagr": 0.06110807158039022, "ann_vol": 0.06081564493403182, "sharpe": 1.005821335767428, "sharpe_excess": 0.8017094354761564, "max_drawdown": -0.16132002838276538, "total_return": 1.5783158842823748, "turnover": 1.3445288669506184, "n_trades": 731}
BENCHMARK EQUAL_WEIGHT FULL {"cagr": 0.08201180211046322, "ann_vol": 0.09210857267461603, "sharpe": 0.9019770729235899, "sharpe_excess": 0.7669744238807653, "max_drawdown": -0.19104402717145985, "total_return": 2.520669323366997, "turnover": 0.38447891484037594, "n_trades": 1344}
LOOKAHEAD_CHECK signal lag: windows end at month-end close; size and fill at the configured later open.
LOOKAHEAD_CHECK availability: ETF bars and ex-date events enter close estimates; BIL only enters evaluation.
LOOKAHEAD_CHECK adjustment: split-only price ratios and explicit distributions; fill-day close only marks the result.
LOOKAHEAD_CHECK IS/OOS: sensitivity uses IS data only; OOS uses rolling windows and fixed default coefficients.
PARAM_COMBOS_TRIED: 5
ELAPSED_SECONDS: 2.59
STATUS: 已回测 / pending review
RESULTS_JSON: {"strategy": "978_ convex_scalarizations_of_the_mean_varian", "data_range": {"start": "2010-01-04", "is_end": "2017-12-29", "oos_start": "2018-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.07435882496767943, "ann_vol": 0.049296682072946005, "sharpe": 1.4797970833528011, "sharpe_excess": 1.4669384455271417, "max_drawdown": -0.05904839111118754, "total_return": 0.7734707039791993, "turnover": 1.3633496067078947, "n_trades": 335}, "oos": {"cagr": 0.048007813136220934, "ann_vol": 0.07049057522609041, "sharpe": 0.7004985412104497, "sharpe_excess": 0.3560894898131529, "max_drawdown": -0.16132002838276482, "total_return": 0.45382490869308323, "turnover": 1.3256894094014402, "n_trades": 396}, "full": {"cagr": 0.06110807158039022, "ann_vol": 0.06081564493403182, "sharpe": 1.005821335767428, "sharpe_excess": 0.8017094354761564, "max_drawdown": -0.16132002838276538, "total_return": 1.5783158842823748, "turnover": 1.3445288669506184, "n_trades": 731}, "benchmark": {"name": "monthly equal weight (same ETF universe)", "cagr": 0.08201180211046322, "ann_vol": 0.09210857267461603, "sharpe": 0.9019770729235899, "sharpe_excess": 0.7669744238807653, "max_drawdown": -0.19104402717145985, "total_return": 2.520669323366997, "turnover": 0.38447891484037594, "n_trades": 1344}}
```
