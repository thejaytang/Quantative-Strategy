# backtest_results — 779_asset_pre_selection_for_a_cardinality_co

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C316；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/779_asset_pre_selection_for_a_cardinality_co && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:52:31 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/779_asset_pre_selection_for_a_cardinality_co/logs/run_20261127_195231.log
- 日志 sha256：0ffb4cbbe6ae175d7272cfe8f892df3498dde6ad07ac2859e87ee7809ba90a18
- 全样本 n_trades：420
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:44:59+00:00
PRICE_ADJUSTMENT: yfinance split-normalized Open/Close; ex-date cash distributions
OFFICIAL_PARAMETERS: {"model": {"lookback_sessions": 756, "rebalance_months": 3, "cardinality": 10, "min_weight": 0.001, "mean_penalty": 5.0, "enhancement_annual": 0.0}, "execution": {"lag_sessions": 1, "cost_bps": 2.0, "slippage_bps": 3.0, "distribution_cash_lag_sessions": 20}}
ROBUSTNESS: IS only through 2020-12-31; official parameters fixed in config.yaml
{"variant": {"label": "cardinality_8", "model": {"cardinality": 8}}, "is": {"cagr": 0.15048854786827515, "ann_vol": 0.1907765712977969, "sharpe": 0.8310038877247237, "sharpe_excess": 0.7795206840085261, "max_drawdown": -0.3438706469375644, "total_return": 1.0145122079003568, "turnover": 0.694623892602984, "n_trades": 167}, "tracking_error": 0.02024139499261979}
{"variant": {"label": "cardinality_12", "model": {"cardinality": 12}}, "is": {"cagr": 0.152311326170135, "ann_vol": 0.19134925376765605, "sharpe": 0.8373813351343605, "sharpe_excess": 0.7860520221905116, "max_drawdown": -0.34816810159505573, "total_return": 1.0305085773792473, "turnover": 0.46324830420855306, "n_trades": 257}, "tracking_error": 0.020293973262514833}
{"variant": {"label": "double_friction", "execution": {"cost_bps": 4.0, "slippage_bps": 6.0}}, "is": {"cagr": 0.15179967657959792, "ann_vol": 0.19134903425318409, "sharpe": 0.8350590187900008, "sharpe_excess": 0.7837326050652909, "max_drawdown": -0.34822791697950894, "total_return": 1.0260082145449134, "turnover": 0.4575608612961988, "n_trades": 205}, "tracking_error": 0.020134306642992324}
{"variant": {"label": "target_enhancement_5pct", "model": {"enhancement_annual": 0.05}}, "is": {"cagr": 0.1525510634761349, "ann_vol": 0.19124841090866007, "sharpe": 0.8388025480902261, "sharpe_excess": 0.7874454054810685, "max_drawdown": -0.34642434145423884, "total_return": 1.0326200056765722, "turnover": 0.4503261369431473, "n_trades": 213}, "tracking_error": 0.01847072235375842}
IS {"cagr": 0.15206253459581887, "ann_vol": 0.19134666046840393, "sharpe": 0.8362600940504342, "sharpe_excess": 0.7849330616197873, "max_drawdown": -0.348228030702621, "total_return": 1.0283192610951928, "turnover": 0.4576775468726139, "n_trades": 205}
IS_TRACKING_ERROR: 0.02012438
BENCHMARK_IS SPY {"cagr": 0.1550631106311826, "ann_vol": 0.18852312742544108, "sharpe": 0.8597202653595445, "sharpe_excess": 0.807570211085329, "max_drawdown": -0.3369981365621446, "total_return": 1.0548500460921915, "turnover": 0.20015885623510724, "n_trades": 1}
OOS {"cagr": 0.14398881978320088, "ann_vol": 0.16397246429174106, "sharpe": 0.9024668275021761, "sharpe_excess": 0.7154260298566818, "max_drawdown": -0.19857328518890638, "total_return": 0.9541132893721005, "turnover": 0.37317371131951393, "n_trades": 215}
OOS_TRACKING_ERROR: 0.02523199
BENCHMARK_OOS SPY {"cagr": 0.14401354816628986, "ann_vol": 0.17115496998391896, "sharpe": 0.8716299189164761, "sharpe_excess": 0.6925388231112253, "max_drawdown": -0.24497244199288182, "total_return": 0.9543236602142711, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.1480250026782819, "ann_vol": 0.17817268907346315, "sharpe": 0.8643705095156926, "sharpe_excess": 0.7508297603433031, "max_drawdown": -0.348228030702621, "total_return": 2.963565623195492, "turnover": 0.41549285569554933, "n_trades": 420}
FULL_TRACKING_ERROR: 0.02281749
BENCHMARK_FULL SPY {"cagr": 0.1495338434557807, "ann_vol": 0.18002703527955433, "sharpe": 0.8645408723143788, "sharpe_excess": 0.7521811054901234, "max_drawdown": -0.3369981365621446, "total_return": 3.015842063270343, "turnover": 0.10023866348448687, "n_trades": 1}
CURRENT_SPEC_COMBOS_TRIED: 5
PRIOR_METHOD_COMBOS_TRIED: 5
PARAM_COMBOS_TRIED: 10
已回测
RESULTS_JSON: {"strategy": "779_ asset_pre_selection_for_a_cardinality_co", "data_range": ["2016-01-04", "2025-12-31"], "is": {"cagr": 0.15206253459581887, "ann_vol": 0.19134666046840393, "sharpe": 0.8362600940504342, "sharpe_excess": 0.7849330616197873, "max_drawdown": -0.348228030702621, "total_return": 1.0283192610951928, "turnover": 0.4576775468726139, "n_trades": 205}, "oos": {"cagr": 0.14398881978320088, "ann_vol": 0.16397246429174106, "sharpe": 0.9024668275021761, "sharpe_excess": 0.7154260298566818, "max_drawdown": -0.19857328518890638, "total_return": 0.9541132893721005, "turnover": 0.37317371131951393, "n_trades": 215}, "full": {"cagr": 0.1480250026782819, "ann_vol": 0.17817268907346315, "sharpe": 0.8643705095156926, "sharpe_excess": 0.7508297603433031, "max_drawdown": -0.348228030702621, "total_return": 2.963565623195492, "turnover": 0.41549285569554933, "n_trades": 420}, "benchmark": {"symbol": "SPY", "cagr": 0.1495338434557807, "ann_vol": 0.18002703527955433, "sharpe": 0.8645408723143788, "sharpe_excess": 0.7521811054901234, "max_drawdown": -0.3369981365621446, "total_return": 3.015842063270343, "turnover": 0.10023866348448687, "n_trades": 1}}
```
