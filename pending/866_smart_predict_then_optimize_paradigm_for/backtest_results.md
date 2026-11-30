# backtest_results — 866_smart_predict_then_optimize_paradigm_for

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C536；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/866_smart_predict_then_optimize_paradigm_for && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:36:57 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/866_smart_predict_then_optimize_paradigm_for/logs/run_20261128_043657.log
- 日志 sha256：665bb141a0e0f635ebbd2b5e33bbe3e54156fddd8450ecee53167529d9ef0adf
- 全样本 n_trades：529
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:27:57+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC
ROBUSTNESS IS training_sessions_231: {"cagr": 0.033780907495756685, "ann_vol": 0.1558686899608539, "sharpe": 0.2923661880310841, "sharpe_excess": 0.228922951294031, "max_drawdown": -0.3477667694542075, "total_return": 0.18039679999043834, "turnover": 4.00943261703217, "n_trades": 284}
ROBUSTNESS IS training_sessions_273: {"cagr": 0.014608929383512326, "ann_vol": 0.1529403141354487, "sharpe": 0.17259653668267716, "sharpe_excess": 0.10797130746553643, "max_drawdown": -0.3546460523847552, "total_return": 0.0750865068993456, "turnover": 4.441514634474847, "n_trades": 289}
ROBUSTNESS IS higher_cost: {"cagr": 0.002583460560716677, "ann_vol": 0.14708330265969996, "sharpe": 0.09241503859373501, "sharpe_excess": 0.02526256418186622, "max_drawdown": -0.3228495116874526, "total_return": 0.012963475254375467, "turnover": 2.8071091170713496, "n_trades": 300}
ROBUSTNESS IS least_squares: {"cagr": -0.020001154537711563, "ann_vol": 0.14835478736337077, "sharpe": -0.06070013533264213, "sharpe_excess": -0.1271870156148879, "max_drawdown": -0.3432573721521509, "total_return": -0.09593957480382975, "turnover": 3.3176314314459816, "n_trades": 273}
IS: {"cagr": 0.015453403151939327, "ann_vol": 0.1574473070262536, "sharpe": 0.17739169048473813, "sharpe_excess": 0.11462035690377248, "max_drawdown": -0.3476128487579804, "total_return": 0.079560883133037, "turnover": 4.146583591463372, "n_trades": 292}
OOS: {"cagr": 0.06725204731936607, "ann_vol": 0.11785284795513494, "sharpe": 0.6113197246791986, "sharpe_excess": 0.37340271069260345, "max_drawdown": -0.19777205019126853, "total_return": 0.2963774692570027, "turnover": 2.798919229115317, "n_trades": 237}
FULL: {"cagr": 0.038139421911217, "ann_vol": 0.14121764491439603, "sharpe": 0.3365143224987695, "sharpe_excess": 0.20938141882142394, "max_drawdown": -0.3476128487579804, "total_return": 0.39951840558486795, "turnover": 3.5480848357586465, "n_trades": 529}
BENCHMARK SPY: {"is": {"cagr": 0.1528449817085007, "ann_vol": 0.1886307870598504, "sharpe": 0.8491414657486375, "sharpe_excess": 0.7967397149012293, "max_drawdown": -0.3371727036119301, "total_return": 1.0340626341010544, "turnover": 0.19928170018289632, "n_trades": 1}, "oos": {"cagr": 0.13547344290283503, "ann_vol": 0.16483809268823535, "sharpe": 0.8533756271741513, "sharpe_excess": 0.6832013926278259, "max_drawdown": -0.2449638204750687, "total_return": 0.6597820203731748, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14509770209280526, "ann_vol": 0.17841918692016495, "sharpe": 0.8491903666790799, "sharpe_excess": 0.7485594823647203, "max_drawdown": -0.3371727036119301, "total_return": 2.376100588393856, "turnover": 0.1107805474282296, "n_trades": 1}}
LOOK_AHEAD_CHECK: signal uses published closes and fills at a lagged open; labels mature by signal; split/dividend-adjusted prices enter as ratios; IS robustness uses only IS prices; rolling OOS fits use fixed settings.
PARAM_COMBOS_TRIED: 5
已回测 · 待审查
RESULTS_JSON: {"strategy": "866_smart_predict_then_optimize_paradigm_for", "data_range": {"start": "2016-01-05", "end": "2024-12-31"}, "is": {"cagr": 0.015453403151939327, "ann_vol": 0.1574473070262536, "sharpe": 0.17739169048473813, "sharpe_excess": 0.11462035690377248, "max_drawdown": -0.3476128487579804, "total_return": 0.079560883133037, "turnover": 4.146583591463372, "n_trades": 292}, "oos": {"cagr": 0.06725204731936607, "ann_vol": 0.11785284795513494, "sharpe": 0.6113197246791986, "sharpe_excess": 0.37340271069260345, "max_drawdown": -0.19777205019126853, "total_return": 0.2963774692570027, "turnover": 2.798919229115317, "n_trades": 237}, "full": {"cagr": 0.038139421911217, "ann_vol": 0.14121764491439603, "sharpe": 0.3365143224987695, "sharpe_excess": 0.20938141882142394, "max_drawdown": -0.3476128487579804, "total_return": 0.39951840558486795, "turnover": 3.5480848357586465, "n_trades": 529}, "benchmark": {"ticker": "SPY", "cagr": 0.14509770209280526, "ann_vol": 0.17841918692016495, "sharpe": 0.8491903666790799, "sharpe_excess": 0.7485594823647203, "max_drawdown": -0.3371727036119301, "total_return": 2.376100588393856, "turnover": 0.1107805474282296, "n_trades": 1, "is": {"cagr": 0.1528449817085007, "ann_vol": 0.1886307870598504, "sharpe": 0.8491414657486375, "sharpe_excess": 0.7967397149012293, "max_drawdown": -0.3371727036119301, "total_return": 1.0340626341010544, "turnover": 0.19928170018289632, "n_trades": 1}, "oos": {"cagr": 0.13547344290283503, "ann_vol": 0.16483809268823535, "sharpe": 0.8533756271741513, "sharpe_excess": 0.6832013926278259, "max_drawdown": -0.2449638204750687, "total_return": 0.6597820203731748, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14509770209280526, "ann_vol": 0.17841918692016495, "sharpe": 0.8491903666790799, "sharpe_excess": 0.7485594823647203, "max_drawdown": -0.3371727036119301, "total_return": 2.376100588393856, "turnover": 0.1107805474282296, "n_trades": 1}}}
```
