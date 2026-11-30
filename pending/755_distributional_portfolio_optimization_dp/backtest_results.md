# backtest_results — 755_distributional_portfolio_optimization_dp

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C302；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/755_distributional_portfolio_optimization_dp && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:42:04 CET；耗时：26s；退出码：0
- 日志路径：/workspace/investment-system/strategies/755_distributional_portfolio_optimization_dp/logs/run_20261127_194204.log
- 日志 sha256：3049df71c1b639f3231ee802c367fb2429cd6d7e7f0b901d1d1194fa8cd0219c
- 全样本 n_trades：1440
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:37:44+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close, ex-date cash distributions
ROBUSTNESS (IS only)
ROBUSTNESS_IS lookback_231: {"cagr": 0.08200660249931135, "ann_vol": 0.14138149390240146, "sharpe": 0.6282369983969802, "sharpe_excess": 0.48314241363095334, "max_drawdown": -0.17907405785597985, "total_return": 0.2655585251684527, "turnover": 2.1818762744276192, "n_trades": 878}
ROBUSTNESS_IS lookback_273: {"cagr": 0.08315471753448533, "ann_vol": 0.14123602921181352, "sharpe": 0.6362513640434132, "sharpe_excess": 0.4909804598953261, "max_drawdown": -0.1738205641741305, "total_return": 0.26957541727733947, "turnover": 1.9448228757047343, "n_trades": 884}
ROBUSTNESS_IS radius_scale_0.75: {"cagr": 0.07789085271506502, "ann_vol": 0.14114879691789825, "sharpe": 0.6020394279137752, "sharpe_excess": 0.4567021265683424, "max_drawdown": -0.16256178948501954, "total_return": 0.2512283158650874, "turnover": 2.6385493541534646, "n_trades": 837}
ROBUSTNESS_IS radius_scale_1.25: {"cagr": 0.08515379084552932, "ann_vol": 0.14134184358018198, "sharpe": 0.6489264442493448, "sharpe_excess": 0.5037548958265895, "max_drawdown": -0.17512863525406552, "total_return": 0.2765897713257204, "turnover": 1.6547723620279198, "n_trades": 893}
ROBUSTNESS_IS radius_scale_0: {"cagr": 0.038534679848724274, "ann_vol": 0.21907820388321803, "sharpe": 0.28225662510574423, "sharpe_excess": 0.18868240159536742, "max_drawdown": -0.2205572472700814, "total_return": 0.11961194296964495, "turnover": 8.276279613470663, "n_trades": 129}
ROBUSTNESS_IS higher_cost: {"cagr": 0.08033164889089606, "ann_vol": 0.14085353825570732, "sharpe": 0.6190635011481762, "sharpe_excess": 0.4734088876791554, "max_drawdown": -0.17118169201276345, "total_return": 0.25971357142565754, "turnover": 2.0449488002586422, "n_trades": 878}
PARAM_COMBOS_TRIED: 7
LOOK_AHEAD_CHECK: lagged close signals, timed universe source, ex-date adjustments, IS-only variations
已回测
IS: {"cagr": 0.08254360104398106, "ann_vol": 0.14084680816699782, "sharpe": 0.6336121181431126, "sharpe_excess": 0.4879452592062, "max_drawdown": -0.17019476448728588, "total_return": 0.26743625932360127, "turnover": 2.0454299861136107, "n_trades": 878}
BENCHMARK IS: {"cagr": 0.09828839838779158, "ann_vol": 0.14854313204493855, "sharpe": 0.7054897927107912, "sharpe_excess": 0.5673258455089056, "max_drawdown": -0.19793516652273457, "total_return": 0.32331875922377873, "turnover": 0.856035274090131, "n_trades": 900}
OOS: {"cagr": 0.1644916053599348, "ann_vol": 0.144313092318192, "sharpe": 1.1274329718257845, "sharpe_excess": 0.8095456352367214, "max_drawdown": -0.17045964255586576, "total_return": 0.3544027673943193, "turnover": 2.107031393879473, "n_trades": 562}
BENCHMARK OOS: {"cagr": 0.16832926266688397, "ann_vol": 0.13504919716587332, "sharpe": 1.2195495918916432, "sharpe_excess": 0.8799295219326098, "max_drawdown": -0.153393484165406, "total_return": 0.3633089212800662, "turnover": 0.57107934245407, "n_trades": 600}
FULL: {"cagr": 0.11460704358785034, "ann_vol": 0.14220426345664497, "sharpe": 0.8341991949367034, "sharpe_excess": 0.6186536423500305, "max_drawdown": -0.17045964255586532, "total_return": 0.7166191771237975, "turnover": 2.070070549219955, "n_trades": 1440}
BENCHMARK FULL: {"cagr": 0.1257862483443839, "ann_vol": 0.14325504193349065, "sharpe": 0.8987961166235915, "sharpe_excess": 0.6848191323647912, "max_drawdown": -0.19793516652273457, "total_return": 0.8040922701470361, "turnover": 0.7420529014357067, "n_trades": 1500}
RESULTS_JSON: {"strategy": "755_distributional_portfolio_optimization_dp", "data_range": {"start": "2021-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.08254360104398106, "ann_vol": 0.14084680816699782, "sharpe": 0.6336121181431126, "sharpe_excess": 0.4879452592062, "max_drawdown": -0.17019476448728588, "total_return": 0.26743625932360127, "turnover": 2.0454299861136107, "n_trades": 878}, "oos": {"cagr": 0.1644916053599348, "ann_vol": 0.144313092318192, "sharpe": 1.1274329718257845, "sharpe_excess": 0.8095456352367214, "max_drawdown": -0.17045964255586576, "total_return": 0.3544027673943193, "turnover": 2.107031393879473, "n_trades": 562}, "full": {"cagr": 0.11460704358785034, "ann_vol": 0.14220426345664497, "sharpe": 0.8341991949367034, "sharpe_excess": 0.6186536423500305, "max_drawdown": -0.17045964255586532, "total_return": 0.7166191771237975, "turnover": 2.070070549219955, "n_trades": 1440}, "benchmark": {"name": "monthly_equal_weight", "is": {"cagr": 0.09828839838779158, "ann_vol": 0.14854313204493855, "sharpe": 0.7054897927107912, "sharpe_excess": 0.5673258455089056, "max_drawdown": -0.19793516652273457, "total_return": 0.32331875922377873, "turnover": 0.856035274090131, "n_trades": 900}, "oos": {"cagr": 0.16832926266688397, "ann_vol": 0.13504919716587332, "sharpe": 1.2195495918916432, "sharpe_excess": 0.8799295219326098, "max_drawdown": -0.153393484165406, "total_return": 0.3633089212800662, "turnover": 0.57107934245407, "n_trades": 600}, "full": {"cagr": 0.1257862483443839, "ann_vol": 0.14325504193349065, "sharpe": 0.8987961166235915, "sharpe_excess": 0.6848191323647912, "max_drawdown": -0.19793516652273457, "total_return": 0.8040922701470361, "turnover": 0.7420529014357067, "n_trades": 1500}}}
```
