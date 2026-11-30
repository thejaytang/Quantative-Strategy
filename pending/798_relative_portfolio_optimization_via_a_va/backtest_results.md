# backtest_results — 798_relative_portfolio_optimization_via_a_va

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C330；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/798_relative_portfolio_optimization_via_a_va && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 20:00:59 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/798_relative_portfolio_optimization_via_a_va/logs/run_20261127_200059.log
- 日志 sha256：b8617c9fa5e49fb6524aa153dc498dfe502404e17ea201a6cc4c4518c555e028
- 全样本 n_trades：375
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:59:10.152077+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC with distributions reinvested at the ex-date open
SPLIT_EVENTS: {"SPY": 0, "QQQ": 0, "AGG": 0, "BIL": 1}
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.11164491576618985, "ann_vol": 0.1421065399302003, "sharpe": 0.8161660913017846, "sharpe_excess": 0.7990412171195661, "max_drawdown": -0.1637399831838814, "total_return": 1.5880052551985329, "turnover": 3.442155482171979, "n_trades": 207}
benchmark_fraction=0.975: {"cagr": 0.11489711650920142, "ann_vol": 0.15009119091643072, "sharpe": 0.800006666215373, "sharpe_excess": 0.7838147499634159, "max_drawdown": -0.17291450619413307, "total_return": 1.6568275833575958, "turnover": 3.322617964100458, "n_trades": 188, "signals": 108, "constrained_signals": 70, "max_training_failure_rate": 0.04741379310344827}
benchmark_fraction=0.985: {"cagr": 0.10577573124054096, "ann_vol": 0.13173723003862406, "sharpe": 0.8293976689964263, "sharpe_excess": 0.8109027302343718, "max_drawdown": -0.15174243654280584, "total_return": 1.4678022696451332, "turnover": 3.6145929323668886, "n_trades": 247, "signals": 108, "constrained_signals": 88, "max_training_failure_rate": 0.04741379310344827}
confidence=0.925: {"cagr": 0.11329334176814898, "ann_vol": 0.14939940836289484, "sharpe": 0.793355535932591, "sharpe_excess": 0.7770856511336937, "max_drawdown": -0.1869506480266867, "total_return": 1.6226882482182816, "turnover": 3.2378832101231807, "n_trades": 189, "signals": 108, "constrained_signals": 74, "max_training_failure_rate": 0.07327586206896551}
confidence=0.975: {"cagr": 0.10621959181453255, "ann_vol": 0.13253726271747565, "sharpe": 0.8282346848743204, "sharpe_excess": 0.8098547065354041, "max_drawdown": -0.15603220661295047, "total_return": 1.4767160468140692, "turnover": 3.0016131220899784, "n_trades": 261, "signals": 108, "constrained_signals": 101, "max_training_failure_rate": 0.021551724137931036}
commission_and_slippage_x2: {"cagr": 0.10973278244929063, "ann_vol": 0.1421273086426231, "sharpe": 0.8039498578424805, "sharpe_excess": 0.7868419952263818, "max_drawdown": -0.16457501777675598, "total_return": 1.5482849436837394, "turnover": 3.441312171627075, "n_trades": 207}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: close signal uses a 1-session lag; sizing uses the fill open; no release-lag inputs; split-consistent quotes with forward ex-date distributions; fixed model and exact IS prefix match against physically truncated data
OFFICIAL_CONSTRAINT: {"signals": 192, "constrained_signals": 143, "max_training_failure_rate": 0.04741379310344827}
BENCHMARK_WEIGHTS: {"SPY": 0.6, "QQQ": 0.0, "AGG": 0.4}
IS: {"cagr": 0.11164491576618985, "ann_vol": 0.1421065399302003, "sharpe": 0.8161660913017846, "sharpe_excess": 0.7990412171195661, "max_drawdown": -0.1637399831838814, "total_return": 1.5880052551985329, "turnover": 3.442155482171979, "n_trades": 207}
BENCHMARK_IS: {"cagr": 0.08328766362763318, "ann_vol": 0.08605933713188864, "sharpe": 0.9728090846188534, "sharpe_excess": 0.9437933515052555, "max_drawdown": -0.11109735985747349, "total_return": 1.051836203361832, "turnover": 0.28176819468691133, "n_trades": 216}
OOS: {"cagr": 0.1292844170193106, "ann_vol": 0.17102290928949046, "sharpe": 0.7968281502826211, "sharpe_excess": 0.6488650808764967, "max_drawdown": -0.24104053362697742, "total_return": 1.3376807432012363, "turnover": 4.5954246956489095, "n_trades": 168}
BENCHMARK_OOS: {"cagr": 0.11209840009863092, "ann_vol": 0.12355790959788021, "sharpe": 0.9219924600357607, "sharpe_excess": 0.7171908539218067, "max_drawdown": -0.21605940964304382, "total_return": 1.1002455815181262, "turnover": 0.21680673497692537, "n_trades": 168}
FULL: {"cagr": 0.11932584862949125, "ann_vol": 0.15539830385060185, "sharpe": 0.8034730505225837, "sharpe_excess": 0.7234834365601822, "max_drawdown": -0.24104053362697808, "total_return": 5.0499300483811895, "turnover": 3.946567464209603, "n_trades": 375}
BENCHMARK_FULL: {"cagr": 0.0957957876542006, "ann_vol": 0.10412533529198617, "sharpe": 0.9308793145612996, "sharpe_excess": 0.8113233874449558, "max_drawdown": -0.21605940964304393, "total_return": 3.3093599201096, "turnover": 0.25335562781574444, "n_trades": 384}
RESULTS_JSON: {"strategy": "798_ relative_portfolio_optimization_via_a_va", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.11164491576618985, "ann_vol": 0.1421065399302003, "sharpe": 0.8161660913017846, "sharpe_excess": 0.7990412171195661, "max_drawdown": -0.1637399831838814, "total_return": 1.5880052551985329, "turnover": 3.442155482171979, "n_trades": 207}, "oos": {"cagr": 0.1292844170193106, "ann_vol": 0.17102290928949046, "sharpe": 0.7968281502826211, "sharpe_excess": 0.6488650808764967, "max_drawdown": -0.24104053362697742, "total_return": 1.3376807432012363, "turnover": 4.5954246956489095, "n_trades": 168}, "full": {"cagr": 0.11932584862949125, "ann_vol": 0.15539830385060185, "sharpe": 0.8034730505225837, "sharpe_excess": 0.7234834365601822, "max_drawdown": -0.24104053362697808, "total_return": 5.0499300483811895, "turnover": 3.946567464209603, "n_trades": 375}, "benchmark": {"cagr": 0.0957957876542006, "ann_vol": 0.10412533529198617, "sharpe": 0.9308793145612996, "sharpe_excess": 0.8113233874449558, "max_drawdown": -0.21605940964304393, "total_return": 3.3093599201096, "turnover": 0.25335562781574444, "n_trades": 384}}
```
