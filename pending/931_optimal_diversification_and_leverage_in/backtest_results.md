# backtest_results — 931_optimal_diversification_and_leverage_in

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C360；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/931_optimal_diversification_and_leverage_in && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:27:17 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/931_optimal_diversification_and_leverage_in/logs/run_20261128_062717.log
- 日志 sha256：84e51a8f31560cd19536278caa59cf9d73ea2f9b2555d304d7d54d581f499d6a
- 全样本 n_trades：647
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:17:19.399405+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, with explicit ex-date distributions
ROBUSTNESS IS lookback_sessions=210: {"cagr": 0.038512430768711026, "ann_vol": 0.10465335953338642, "sharpe": 0.41349596179581855, "sharpe_excess": 0.3903421284853253, "max_drawdown": -0.17033466856873591, "total_return": 0.45833228340141186, "turnover": 39.45505088161643, "n_trades": 408}
ROBUSTNESS IS lookback_sessions=294: {"cagr": 0.03357668533401292, "ann_vol": 0.10521751302296582, "sharpe": 0.36656209021324826, "sharpe_excess": 0.3436197657612247, "max_drawdown": -0.17665820603087867, "total_return": 0.39059089240950096, "turnover": 33.572421522518624, "n_trades": 414}
ROBUSTNESS IS cara_risk_aversion=2.7: {"cagr": 0.04364336285961823, "ann_vol": 0.10431724376418126, "sharpe": 0.4617827607495568, "sharpe_excess": 0.4385882493251059, "max_drawdown": -0.15104729903865144, "total_return": 0.5318868114525159, "turnover": 34.354624877437544, "n_trades": 399}
ROBUSTNESS IS cara_risk_aversion=4.1: {"cagr": 0.04293239465485854, "ann_vol": 0.1015458835728572, "sharpe": 0.46486374450308204, "sharpe_excess": 0.44101679771180646, "max_drawdown": -0.15069409158973757, "total_return": 0.5214994270649862, "turnover": 34.043930702031616, "n_trades": 404}
ROBUSTNESS IS log_utility_variance_penalty=0.75: {"cagr": 0.04307465364340457, "ann_vol": 0.10279933342614453, "sharpe": 0.4617695489578439, "sharpe_excess": 0.43822470108230205, "max_drawdown": -0.1504456015720077, "total_return": 0.5235727720417789, "turnover": 34.15158739678195, "n_trades": 403}
ROBUSTNESS IS log_utility_variance_penalty=1.25: {"cagr": 0.04307465364340457, "ann_vol": 0.10279933342614453, "sharpe": 0.4617695489578439, "sharpe_excess": 0.43822470108230205, "max_drawdown": -0.1504456015720077, "total_return": 0.5235727720417789, "turnover": 34.15158739678195, "n_trades": 403}
ROBUSTNESS IS cost_multiplier=2.0: {"cagr": 0.04022012689464427, "ann_vol": 0.10281693450274404, "sharpe": 0.43505205640768474, "sharpe_excess": 0.41153673856932693, "max_drawdown": -0.1523270204682653, "total_return": 0.4824521902839063, "turnover": 34.129079886508855, "n_trades": 403}
STRATEGY IS: {"cagr": 0.04307465364340457, "ann_vol": 0.10279933342614453, "sharpe": 0.4617695489578439, "sharpe_excess": 0.43822470108230205, "max_drawdown": -0.1504456015720077, "total_return": 0.5235727720417789, "turnover": 34.15158739678195, "n_trades": 403}
BENCHMARK SPY IS: {"cagr": 0.12249159377942553, "ann_vol": 0.1564187895529638, "sharpe": 0.8171690511922868, "sharpe_excess": 0.8008156047676164, "max_drawdown": -0.2713170030935492, "total_return": 2.1698186472356715, "turnover": 0.9992006394884093, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.10665535822223737, "ann_vol": 0.10967604391591161, "sharpe": 0.9789841251784632, "sharpe_excess": 0.7486970605271367, "max_drawdown": -0.17026018893173633, "total_return": 1.0294956676131655, "turnover": 23.939529970875945, "n_trades": 244}
BENCHMARK SPY OOS: {"cagr": 0.1532657051709947, "ann_vol": 0.1717078908176167, "sharpe": 0.9167534006648501, "sharpe_excess": 0.7693665494298246, "max_drawdown": -0.29837444732655327, "total_return": 1.7072143088251153, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.06878971868738626, "ann_vol": 0.10568765471824552, "sharpe": 0.6824357933343466, "sharpe_excess": 0.5705820551501151, "max_drawdown": -0.17026018893173223, "total_return": 2.092084340152193, "turnover": 58.0911173676579, "n_trades": 647}
BENCHMARK SPY FULL: {"cagr": 0.13505749785454824, "ann_vol": 0.1628685458274827, "sharpe": 0.8595959567480957, "sharpe_excess": 0.7864398161489771, "max_drawdown": -0.2983744473265534, "total_return": 7.581378398177147, "turnover": 0.9992006394884093, "n_trades": 1}
PARAM_COMBOS_TRIED: 8
已回测 | 研究用途 | 待审查
RESULTS_JSON: {"strategy": "931_optimal_diversification_and_leverage_in", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.04307465364340457, "ann_vol": 0.10279933342614453, "sharpe": 0.4617695489578439, "sharpe_excess": 0.43822470108230205, "max_drawdown": -0.1504456015720077, "total_return": 0.5235727720417789, "turnover": 34.15158739678195, "n_trades": 403}, "oos": {"cagr": 0.10665535822223737, "ann_vol": 0.10967604391591161, "sharpe": 0.9789841251784632, "sharpe_excess": 0.7486970605271367, "max_drawdown": -0.17026018893173633, "total_return": 1.0294956676131655, "turnover": 23.939529970875945, "n_trades": 244}, "full": {"cagr": 0.06878971868738626, "ann_vol": 0.10568765471824552, "sharpe": 0.6824357933343466, "sharpe_excess": 0.5705820551501151, "max_drawdown": -0.17026018893173223, "total_return": 2.092084340152193, "turnover": 58.0911173676579, "n_trades": 647}, "benchmark": {"name": "SPY", "is": {"cagr": 0.12249159377942553, "ann_vol": 0.1564187895529638, "sharpe": 0.8171690511922868, "sharpe_excess": 0.8008156047676164, "max_drawdown": -0.2713170030935492, "total_return": 2.1698186472356715, "turnover": 0.9992006394884093, "n_trades": 1}, "oos": {"cagr": 0.1532657051709947, "ann_vol": 0.1717078908176167, "sharpe": 0.9167534006648501, "sharpe_excess": 0.7693665494298246, "max_drawdown": -0.29837444732655327, "total_return": 1.7072143088251153, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13505749785454824, "ann_vol": 0.1628685458274827, "sharpe": 0.8595959567480957, "sharpe_excess": 0.7864398161489771, "max_drawdown": -0.2983744473265534, "total_return": 7.581378398177147, "turnover": 0.9992006394884093, "n_trades": 1}}}
```
