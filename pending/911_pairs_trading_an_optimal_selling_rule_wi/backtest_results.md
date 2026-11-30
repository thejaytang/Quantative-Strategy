# backtest_results — 911_pairs_trading_an_optimal_selling_rule_wi

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C334；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/911_pairs_trading_an_optimal_selling_rule_wi && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:56:33 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/911_pairs_trading_an_optimal_selling_rule_wi/logs/run_20261128_055633.log
- 日志 sha256：5e6075a3ad02bafa0724c928575594e8b37cffeb1df39319e94e532e92c92b93
- 全样本 n_trades：44
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:45:13+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, normalized from first close; ex-date cash distributions
ROBUSTNESS (IS ONLY)
entry_z=1.75: {"cagr": 0.00796760333454305, "ann_vol": 0.025342393039512322, "sharpe": 0.325817355659703, "sharpe_excess": 0.24990044420385563, "max_drawdown": -0.08715936405384184, "total_return": 0.07400298356011303, "turnover": 0.7254937887838955, "n_trades": 26, "entries": 7, "paper_exits": 2, "risk_exits": 4, "denied_fills": 0}
entry_z=2.25: {"cagr": 0.003543091846096358, "ann_vol": 0.019192941689403362, "sharpe": 0.1938578053485114, "sharpe_excess": 0.09836432395206071, "max_drawdown": -0.05942275598662827, "total_return": 0.03232901982473391, "turnover": 0.49097007146687616, "n_trades": 18, "entries": 5, "paper_exits": 2, "risk_exits": 2, "denied_fills": 0}
execution_cost_x2.0: {"cagr": 0.00794787895185256, "ann_vol": 0.02533663416071678, "sharpe": 0.32511341492133994, "sharpe_excess": 0.2491175329087941, "max_drawdown": -0.0882022705669877, "total_return": 0.07381393240443601, "turnover": 0.7249321548279045, "n_trades": 26, "entries": 7, "paper_exits": 2, "risk_exits": 4, "denied_fills": 0}
permission_seed=335: {"cagr": -0.004228619773385844, "ann_vol": 0.03261759677530346, "sharpe": -0.11359934016802373, "sharpe_excess": -0.1638237035105075, "max_drawdown": -0.10792082980795714, "total_return": -0.03740397851874533, "turnover": 0.8550599475684829, "n_trades": 30, "entries": 8, "paper_exits": 1, "risk_exits": 6, "denied_fills": 0}
IS: {"cagr": 0.008675032513689063, "ann_vol": 0.025288956194391858, "sharpe": 0.3541962672728576, "sharpe_excess": 0.27720336344830654, "max_drawdown": -0.08715936405384095, "total_return": 0.08080302811467432, "turnover": 0.7247657672280098, "n_trades": 26}
OOS: {"cagr": -0.0027039858133289796, "ann_vol": 0.03843837310098409, "sharpe": -0.051028098071407055, "sharpe_excess": -0.632943020019802, "max_drawdown": -0.12201318473301737, "total_return": -0.024011393069564457, "turnover": 0.5198906490878978, "n_trades": 18}
FULL: {"cagr": 0.002975667324728093, "ann_vol": 0.03252601693218988, "sharpe": 0.10772716231799903, "sharpe_excess": -0.2597966260809657, "max_drawdown": -0.12201318473301725, "total_return": 0.05485144177583812, "turnover": 0.6224412988612769, "n_trades": 44}
BENCHMARK: {"ticker": "SPY", "is": {"cagr": 0.062149013569877676, "ann_vol": 0.20386322124780257, "sharpe": 0.39757132784419896, "sharpe_excess": 0.38683324301610666, "max_drawdown": -0.5170939322004786, "total_return": 0.7201453289771262, "turnover": 0.1110490511398078, "n_trades": 1}, "oos": {"cagr": 0.1315227328555737, "ann_vol": 0.16095490500909435, "sharpe": 0.8485490578822231, "sharpe_excess": 0.7095138635034829, "max_drawdown": -0.2978906913878082, "total_return": 2.0317393100057948, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.09624897201632265, "ann_vol": 0.1836779778948882, "sharpe": 0.5922511898196137, "sharpe_excess": 0.5248409261449579, "max_drawdown": -0.5170939322004786, "total_return": 4.215032212782746, "turnover": 0.05558582444997665, "n_trades": 1}}
EXECUTIONS: {"entries": 11, "paper_exits": 4, "risk_exits": 7, "denied_fills": 0}
PARAM_COMBOS_TRIED: 5
STATUS: 已回测
RESULTS_JSON: {"strategy": "911_ pairs_trading_an_optimal_selling_rule_wi", "data_range": {"start": "2008-01-02", "is_end": "2016-12-30", "oos_start": "2017-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.008675032513689063, "ann_vol": 0.025288956194391858, "sharpe": 0.3541962672728576, "sharpe_excess": 0.27720336344830654, "max_drawdown": -0.08715936405384095, "total_return": 0.08080302811467432, "turnover": 0.7247657672280098, "n_trades": 26}, "oos": {"cagr": -0.0027039858133289796, "ann_vol": 0.03843837310098409, "sharpe": -0.051028098071407055, "sharpe_excess": -0.632943020019802, "max_drawdown": -0.12201318473301737, "total_return": -0.024011393069564457, "turnover": 0.5198906490878978, "n_trades": 18}, "full": {"cagr": 0.002975667324728093, "ann_vol": 0.03252601693218988, "sharpe": 0.10772716231799903, "sharpe_excess": -0.2597966260809657, "max_drawdown": -0.12201318473301725, "total_return": 0.05485144177583812, "turnover": 0.6224412988612769, "n_trades": 44}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.062149013569877676, "ann_vol": 0.20386322124780257, "sharpe": 0.39757132784419896, "sharpe_excess": 0.38683324301610666, "max_drawdown": -0.5170939322004786, "total_return": 0.7201453289771262, "turnover": 0.1110490511398078, "n_trades": 1}, "oos": {"cagr": 0.1315227328555737, "ann_vol": 0.16095490500909435, "sharpe": 0.8485490578822231, "sharpe_excess": 0.7095138635034829, "max_drawdown": -0.2978906913878082, "total_return": 2.0317393100057948, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.09624897201632265, "ann_vol": 0.1836779778948882, "sharpe": 0.5922511898196137, "sharpe_excess": 0.5248409261449579, "max_drawdown": -0.5170939322004786, "total_return": 4.215032212782746, "turnover": 0.05558582444997665, "n_trades": 1}}}
```
