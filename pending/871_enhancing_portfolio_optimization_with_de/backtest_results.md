# backtest_results — 871_enhancing_portfolio_optimization_with_de

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C542；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/871_enhancing_portfolio_optimization_with_de && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:40:55 CET；耗时：36s；退出码：0
- 日志路径：/workspace/investment-system/strategies/871_enhancing_portfolio_optimization_with_de/logs/run_20261128_044055.log
- 日志 sha256：3a41d3090c20b54cff38948d4f7cabe860a496721f5bd36c72e5be0b4e102c72
- 全样本 n_trades：15088
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:38:30+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close (auto_adjust=False), explicit ex-date distributions
ROBUSTNESS IS lookback_sessions=420: {"cagr": 0.04178854926283404, "ann_vol": 0.07151331488375486, "sharpe": 0.6082990630549363, "sharpe_excess": 0.5424743664929987, "max_drawdown": -0.12048643954661076, "total_return": 0.4445547309298752, "turnover": 12.289630647069098, "n_trades": 9056}
ROBUSTNESS IS lookback_sessions=588: {"cagr": 0.04978114333868122, "ann_vol": 0.05580232705176436, "sharpe": 0.8985858883489941, "sharpe_excess": 0.8137953777796891, "max_drawdown": -0.08374388076682004, "total_return": 0.5472268964850373, "turnover": 10.138668488952876, "n_trades": 9056}
ROBUSTNESS IS slippage_bps=9.0: {"cagr": 0.04302830800022783, "ann_vol": 0.07473746228098145, "sharpe": 0.6011301259341437, "sharpe_excess": 0.5381004879635745, "max_drawdown": -0.1337269553239896, "total_return": 0.4600725786274569, "turnover": 9.754073964814232, "n_trades": 9056}
IS: {"cagr": 0.048125026411351524, "ann_vol": 0.0747429178817243, "sharpe": 0.6663197824850475, "sharpe_excess": 0.6031790919477935, "max_drawdown": -0.13138224255829511, "total_return": 0.5254353301327006, "turnover": 9.758876122234046, "n_trades": 9056}
BENCHMARK equal-weight IS: {"cagr": 0.030082511728899197, "ann_vol": 0.061036297343956054, "sharpe": 0.5161591559363369, "sharpe_excess": 0.4394064314869442, "max_drawdown": -0.17889847758732091, "total_return": 0.3051000555040091, "turnover": 1.0923735716756504, "n_trades": 9056}
OOS: {"cagr": 0.03137463123362094, "ann_vol": 0.09294763939296637, "sharpe": 0.37935182131516043, "sharpe_excess": 0.09798734469608618, "max_drawdown": -0.21298919413548745, "total_return": 0.20305562937166965, "turnover": 25.949545675691223, "n_trades": 6032}
BENCHMARK equal-weight OOS: {"cagr": 0.06879660867238191, "ann_vol": 0.0875426335783095, "sharpe": 0.8039927466362943, "sharpe_excess": 0.5047944553414244, "max_drawdown": -0.16938843455878738, "total_return": 0.4890584682143604, "turnover": 1.278214527321541, "n_trades": 6032}
FULL: {"cagr": 0.041396026776515216, "ann_vol": 0.08249360207624822, "sharpe": 0.5332369620838671, "sharpe_excess": 0.37229789441722355, "max_drawdown": -0.21298919413548723, "total_return": 0.8351835611585896, "turnover": 16.231710079448632, "n_trades": 15088}
BENCHMARK equal-weight FULL: {"cagr": 0.045388785644702834, "ann_vol": 0.0727992620290122, "sharpe": 0.6462686026452963, "sharpe_excess": 0.463872871844166, "max_drawdown": -0.17889847758732091, "total_return": 0.9433702895152649, "turnover": 1.166670539097178, "n_trades": 15088}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "871_enhancing_portfolio_optimization_with_de", "data_range": ["2011-01-03", "2025-12-31"], "is": {"cagr": 0.048125026411351524, "ann_vol": 0.0747429178817243, "sharpe": 0.6663197824850475, "sharpe_excess": 0.6031790919477935, "max_drawdown": -0.13138224255829511, "total_return": 0.5254353301327006, "turnover": 9.758876122234046, "n_trades": 9056}, "oos": {"cagr": 0.03137463123362094, "ann_vol": 0.09294763939296637, "sharpe": 0.37935182131516043, "sharpe_excess": 0.09798734469608618, "max_drawdown": -0.21298919413548745, "total_return": 0.20305562937166965, "turnover": 25.949545675691223, "n_trades": 6032}, "full": {"cagr": 0.041396026776515216, "ann_vol": 0.08249360207624822, "sharpe": 0.5332369620838671, "sharpe_excess": 0.37229789441722355, "max_drawdown": -0.21298919413548723, "total_return": 0.8351835611585896, "turnover": 16.231710079448632, "n_trades": 15088}, "benchmark": {"cagr": 0.045388785644702834, "ann_vol": 0.0727992620290122, "sharpe": 0.6462686026452963, "sharpe_excess": 0.463872871844166, "max_drawdown": -0.17889847758732091, "total_return": 0.9433702895152649, "turnover": 1.166670539097178, "n_trades": 15088}}
```
