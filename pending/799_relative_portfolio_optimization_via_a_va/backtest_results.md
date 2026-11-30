# backtest_results — 799_relative_portfolio_optimization_via_a_va

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C330；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/799_relative_portfolio_optimization_via_a_va && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 20:02:10 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/799_relative_portfolio_optimization_via_a_va/logs/run_20261127_200210.log
- 日志 sha256：3e15148f143095e7c11ee3e0293849a59bc7150412892db5bf660c94d82d3205
- 全样本 n_trades：331
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T19:00:17.888173+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized OHLC, forward total return with ex-date open reinvestment of cash distributions
SPLIT_EVENTS: {"SPY": 0, "QQQ": 0, "AGG": 0, "BIL": 1}
ROBUSTNESS (IS ONLY):
  official: {"cagr": 0.12816663658810978, "ann_vol": 0.14746734436463094, "sharpe": 0.8918198574577889, "sharpe_excess": 0.8875235273615625, "max_drawdown": -0.16211019479258182, "total_return": 1.6203694408505318, "turnover": 3.1292285559448083, "n_trades": 153}
  lookback_210: {"cagr": 0.11331367942731885, "ann_vol": 0.14101014663636444, "sharpe": 0.8320471437423969, "sharpe_excess": 0.8277590918138359, "max_drawdown": -0.1739378088779514, "total_return": 1.3571400765510764, "turnover": 4.182884605062458, "n_trades": 136}
  lookback_294: {"cagr": 0.14543808835013694, "ann_vol": 0.14873493274900337, "sharpe": 0.9876777940229563, "sharpe_excess": 0.9833223653893567, "max_drawdown": -0.1555719297286119, "total_return": 1.9584955410471028, "turnover": 2.582298892371661, "n_trades": 152}
  ratio_0_965: {"cagr": 0.1297203260470874, "ann_vol": 0.1515983782002545, "sharpe": 0.8806608770925863, "sharpe_excess": 0.8764765539162814, "max_drawdown": -0.15965679759990836, "total_return": 1.6493353550033096, "turnover": 2.7175867788753902, "n_trades": 119}
  ratio_0_975: {"cagr": 0.127199458679355, "ann_vol": 0.14267910425820415, "sharpe": 0.9108761371647877, "sharpe_excess": 0.9064341783808112, "max_drawdown": -0.1629775772930322, "total_return": 1.6024782912427162, "turnover": 3.315568369133983, "n_trades": 166}
  double_friction: {"cagr": 0.1264023577529656, "ann_vol": 0.1474915894553574, "sharpe": 0.8810812511509031, "sharpe_excess": 0.8767979471747197, "max_drawdown": -0.16214424886851897, "total_return": 1.5878136981453443, "turnover": 3.1283909311286786, "n_trades": 153}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: trailing close scenarios; lagged signal; opening size uses opening prices; daily ETF inputs only; split-normalized quotes and ex-date actions; IS-only trials and identical IS prefix
REALIZED_MONTHLY_SHORTFALLS: {"is": {"completed_intervals": 95, "shortfalls": 6}, "oos": {"completed_intervals": 95, "shortfalls": 10}, "full": {"completed_intervals": 191, "shortfalls": 16}}
MAX_SCENARIO_BREACH_FRACTION: 0.04741379
IS: {"cagr": 0.12816663658810978, "ann_vol": 0.14746734436463094, "sharpe": 0.8918198574577889, "sharpe_excess": 0.8875235273615625, "max_drawdown": -0.16211019479258182, "total_return": 1.6203694408505318, "turnover": 3.1292285559448083, "n_trades": 153}
OOS: {"cagr": 0.11203134532843939, "ann_vol": 0.19187064754998492, "sharpe": 0.64979991384433, "sharpe_excess": 0.5231140833527503, "max_drawdown": -0.2576381910096154, "total_return": 1.3335720377191178, "turnover": 5.365632381687929, "n_trades": 178}
FULL: {"cagr": 0.12007394623165646, "ann_vol": 0.17108332542484428, "sharpe": 0.7487440217855047, "sharpe_excess": 0.6759414547998537, "max_drawdown": -0.2576381910096155, "total_return": 5.1148208556624235, "turnover": 4.246874702458082, "n_trades": 331}
BENCHMARK (60% SPY / 40% AGG): {"is": {"cagr": 0.09731214152754863, "ann_vol": 0.08421664541104615, "sharpe": 1.1450124881130361, "sharpe_excess": 1.1364805777760658, "max_drawdown": -0.09828164058414679, "total_return": 1.0997198580417202, "turnover": 0.2951419971726324, "n_trades": 192}, "oos": {"cagr": 0.09428002426664861, "ann_vol": 0.12083397955189555, "sharpe": 0.8062932912522375, "sharpe_excess": 0.6051572759691372, "max_drawdown": -0.21605940964304293, "total_return": 1.052349937828755, "turnover": 0.2115277006574073, "n_trades": 192}, "full": {"cagr": 0.09579578765420305, "ann_vol": 0.1041253352919859, "sharpe": 0.9308793145613012, "sharpe_excess": 0.8110708705248246, "max_drawdown": -0.2160594096430435, "total_return": 3.3093599201097605, "turnover": 0.25335562781574433, "n_trades": 384}}
STATUS: 已回测，待审核
RESULTS_JSON: {"strategy": "799_ relative_portfolio_optimization_via_a_va", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.12816663658810978, "ann_vol": 0.14746734436463094, "sharpe": 0.8918198574577889, "sharpe_excess": 0.8875235273615625, "max_drawdown": -0.16211019479258182, "total_return": 1.6203694408505318, "turnover": 3.1292285559448083, "n_trades": 153}, "oos": {"cagr": 0.11203134532843939, "ann_vol": 0.19187064754998492, "sharpe": 0.64979991384433, "sharpe_excess": 0.5231140833527503, "max_drawdown": -0.2576381910096154, "total_return": 1.3335720377191178, "turnover": 5.365632381687929, "n_trades": 178}, "full": {"cagr": 0.12007394623165646, "ann_vol": 0.17108332542484428, "sharpe": 0.7487440217855047, "sharpe_excess": 0.6759414547998537, "max_drawdown": -0.2576381910096155, "total_return": 5.1148208556624235, "turnover": 4.246874702458082, "n_trades": 331}, "benchmark": {"name": "60% SPY / 40% AGG", "cagr": 0.09579578765420305, "ann_vol": 0.1041253352919859, "sharpe": 0.9308793145613012, "sharpe_excess": 0.8110708705248246, "max_drawdown": -0.2160594096430435, "total_return": 3.3093599201097605, "turnover": 0.25335562781574433, "n_trades": 384, "is": {"cagr": 0.09731214152754863, "ann_vol": 0.08421664541104615, "sharpe": 1.1450124881130361, "sharpe_excess": 1.1364805777760658, "max_drawdown": -0.09828164058414679, "total_return": 1.0997198580417202, "turnover": 0.2951419971726324, "n_trades": 192}, "oos": {"cagr": 0.09428002426664861, "ann_vol": 0.12083397955189555, "sharpe": 0.8062932912522375, "sharpe_excess": 0.6051572759691372, "max_drawdown": -0.21605940964304293, "total_return": 1.052349937828755, "turnover": 0.2115277006574073, "n_trades": 192}, "full": {"cagr": 0.09579578765420305, "ann_vol": 0.1041253352919859, "sharpe": 0.9308793145613012, "sharpe_excess": 0.8110708705248246, "max_drawdown": -0.2160594096430435, "total_return": 3.3093599201097605, "turnover": 0.25335562781574433, "n_trades": 384}}}
```
