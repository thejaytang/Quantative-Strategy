# backtest_results — 1154_local_and_global_balance_in_financial_co

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C616；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1154_local_and_global_balance_in_financial_co && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:56:24 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1154_local_and_global_balance_in_financial_co/logs/run_20261129_155624.log
- 日志 sha256：f20a677f14b10192239d8a104a98b720c1f307fe78d0fd4616b4a6e9d4318f75
- 全样本 n_trades：4155
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:54:24+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open and Close, yfinance auto_adjust=False; ex-date distributions incorporated separately
ROBUSTNESS (IS only)
  global_balance_low {"global_balance_min": 0.7}: {"cagr": 0.06355483856313038, "ann_vol": 0.11997314458321208, "sharpe": 0.573606160898971, "sharpe_excess": 0.5573089284566215, "max_drawdown": -0.2001402133191198, "total_return": 0.795199602221166, "turnover": 12.369116215265732, "n_trades": 2176} concentration_rebalances=104
  global_balance_high {"global_balance_min": 0.8}: {"cagr": 0.06519514646994717, "ann_vol": 0.1189358248111998, "sharpe": 0.5905285129758164, "sharpe_excess": 0.5739482865107415, "max_drawdown": -0.2001402133191198, "total_return": 0.8216643271205899, "turnover": 11.74737326843298, "n_trades": 2278} concentration_rebalances=95
  local_gap_low {"local_gap_min": 0.2}: {"cagr": 0.05104949319412211, "ann_vol": 0.12698332670285561, "sharpe": 0.45581132257662793, "sharpe_excess": 0.4418531054778526, "max_drawdown": -0.29666489725773126, "total_return": 0.6044799026065588, "turnover": 14.533989701542115, "n_trades": 2020} concentration_rebalances=122
  local_gap_high {"local_gap_min": 0.3}: {"cagr": 0.05610567366724961, "ann_vol": 0.11560439186342182, "sharpe": 0.5300972663222235, "sharpe_excess": 0.5141824520454263, "max_drawdown": -0.28957733863562785, "total_return": 0.679291125599849, "turnover": 10.5230135783411, "n_trades": 2386} concentration_rebalances=82
  longer_window {"lookback_sessions": 90}: {"cagr": 0.00944559102571163, "ann_vol": 0.13526019069171014, "sharpe": 0.13746105581394139, "sharpe_excess": 0.12692575695297414, "max_drawdown": -0.40888318289397907, "total_return": 0.09338093061454567, "turnover": 11.257972879488062, "n_trades": 2173} concentration_rebalances=101
  double_execution_charges {"cost_bps": 10.0, "slippage_bps": 10.0}: {"cagr": 0.05318055586693782, "ann_vol": 0.12014125966966989, "sharpe": 0.49137002359138593, "sharpe_excess": 0.475956434051666, "max_drawdown": -0.20297448958288622, "total_return": 0.6356395795886136, "turnover": 12.32564863319818, "n_trades": 2220} concentration_rebalances=101
CONCENTRATION_REBALANCES: IS=101 OOS=80 FULL=181
IS: {"cagr": 0.0662443560644772, "ann_vol": 0.11969585404987068, "sharpe": 0.5957609596980838, "sharpe_excess": 0.5792105180210567, "max_drawdown": -0.2001402133191198, "total_return": 0.8387747782054691, "turnover": 12.3381493249607, "n_trades": 2220}
BENCHMARK IS: {"cagr": 0.05167835955976119, "ann_vol": 0.11059292223155062, "sharpe": 0.5109098125801067, "sharpe_excess": 0.49476471312851544, "max_drawdown": -0.289684733986188, "total_return": 0.6136192613695992, "turnover": 0.5683829278431508, "n_trades": 3120}
OOS: {"cagr": 0.02989545102283442, "ann_vol": 0.1069257913949655, "sharpe": 0.32900651761053124, "sharpe_excess": 0.10188244318436157, "max_drawdown": -0.2113475145003204, "total_return": 0.2650022182346041, "turnover": 12.692953075692355, "n_trades": 1935}
BENCHMARK OOS: {"cagr": 0.06022728536036337, "ann_vol": 0.09379709292471072, "sharpe": 0.6706023265610845, "sharpe_excess": 0.41155875512985624, "max_drawdown": -0.19040226510231395, "total_return": 0.5947325776794166, "turnover": 0.43327171406483184, "n_trades": 2613}
FULL: {"cagr": 0.04948985823188057, "ann_vol": 0.11403512887556215, "sharpe": 0.48065611246821593, "sharpe_excess": 0.3750457390391149, "max_drawdown": -0.2113475145003202, "total_return": 1.326054173263766, "turnover": 12.500163480891981, "n_trades": 4155}
BENCHMARK FULL: {"cagr": 0.055573473037835, "ann_vol": 0.103251704011575, "sharpe": 0.5755287080504395, "sharpe_excess": 0.45868619845584274, "max_drawdown": -0.289684733986188, "total_return": 1.5732912040770946, "turnover": 0.5066870488903353, "n_trades": 5733}
PARAM_COMBOS_TRIED: 7
STATUS: 已回测
REVIEW: 待审
RESULTS_JSON: {"strategy": "1154_ local_and_global_balance_in_financial_co", "data_range": ["2008-07-01", "2025-12-31"], "is": {"cagr": 0.0662443560644772, "ann_vol": 0.11969585404987068, "sharpe": 0.5957609596980838, "sharpe_excess": 0.5792105180210567, "max_drawdown": -0.2001402133191198, "total_return": 0.8387747782054691, "turnover": 12.3381493249607, "n_trades": 2220}, "oos": {"cagr": 0.02989545102283442, "ann_vol": 0.1069257913949655, "sharpe": 0.32900651761053124, "sharpe_excess": 0.10188244318436157, "max_drawdown": -0.2113475145003204, "total_return": 0.2650022182346041, "turnover": 12.692953075692355, "n_trades": 1935}, "full": {"cagr": 0.04948985823188057, "ann_vol": 0.11403512887556215, "sharpe": 0.48065611246821593, "sharpe_excess": 0.3750457390391149, "max_drawdown": -0.2113475145003202, "total_return": 1.326054173263766, "turnover": 12.500163480891981, "n_trades": 4155}, "benchmark": {"name": "same_universe_equal_weight", "cagr": 0.055573473037835, "ann_vol": 0.103251704011575, "sharpe": 0.5755287080504395, "sharpe_excess": 0.45868619845584274, "max_drawdown": -0.289684733986188, "total_return": 1.5732912040770946, "turnover": 0.5066870488903353, "n_trades": 5733}}
```
