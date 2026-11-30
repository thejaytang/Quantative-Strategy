# backtest_results — 960_portfolio_optimization_under_transaction

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C376；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/960_portfolio_optimization_under_transaction && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 15:17:56 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/960_portfolio_optimization_under_transaction/logs/run_20261128_151756.log
- 日志 sha256：bf0cde5abbbb0b5952aee05251933ac769ade84a5846d8431a55d18c3684105c
- 全样本 n_trades：702
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
ROBUSTNESS IS lookback_210: {"cagr": 0.04601971436768304, "ann_vol": 0.11593822894738641, "sharpe": 0.4464326628297756, "sharpe_excess": 0.4305632845508992, "max_drawdown": -0.2993354196473694, "total_return": 0.49915125832717266, "turnover": 5.221265472671954, "n_trades": 302}
ROBUSTNESS IS lookback_294: {"cagr": 0.06123718366925557, "ann_vol": 0.1261887718151781, "sharpe": 0.5344885726436008, "sharpe_excess": 0.5197114262637551, "max_drawdown": -0.19721186944297975, "total_return": 0.7072395298825664, "turnover": 4.419739358129515, "n_trades": 331}
ROBUSTNESS IS risk_aversion_1_75: {"cagr": 0.06084307044155768, "ann_vol": 0.12392810485084835, "sharpe": 0.538980690422348, "sharpe_excess": 0.5238363475583947, "max_drawdown": -0.19635854533810282, "total_return": 0.7015422508891971, "turnover": 5.161211704881485, "n_trades": 327}
ROBUSTNESS IS risk_aversion_2_25: {"cagr": 0.056423866025472114, "ann_vol": 0.11986155054209878, "sharpe": 0.5182902761482864, "sharpe_excess": 0.5027138436120719, "max_drawdown": -0.2045895152894649, "total_return": 0.6388059009661973, "turnover": 4.76985140137485, "n_trades": 374}
ROBUSTNESS IS double_friction: {"cagr": 0.055018969184170485, "ann_vol": 0.12174050860805992, "sharpe": 0.5012164815297379, "sharpe_excess": 0.4858987598216107, "max_drawdown": -0.20394101851195767, "total_return": 0.6192969350889574, "turnover": 4.8166442578390205, "n_trades": 333}
ROBUSTNESS IS no_band: {"cagr": 0.0572028905329085, "ann_vol": 0.12194769790035423, "sharpe": 0.5175384389088469, "sharpe_excess": 0.5022163076367697, "max_drawdown": -0.20203782912683665, "total_return": 0.6497135497030568, "turnover": 6.037404132475351, "n_trades": 411}
DATA_FETCHED_AT: 2026-11-28T12:49:35+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close (auto_adjust=False), ex-date distributions reinvested at the open
SECOND_ORDER_BAND_SESSIONS: 497
IS: {"cagr": 0.05830670392037174, "ann_vol": 0.12178651948810128, "sharpe": 0.5266339943436827, "sharpe_excess": 0.5112667772169825, "max_drawdown": -0.20036131336958218, "total_return": 0.6652792827677134, "turnover": 5.033230910818112, "n_trades": 348}
BENCHMARK SPY BUY_AND_HOLD IS: {"cagr": 0.0702428067106946, "ann_vol": 0.2132004492349217, "sharpe": 0.4250197746359551, "sharpe_excess": 0.4146658931977292, "max_drawdown": -0.5244220707420835, "total_return": 0.8421317096563437, "turnover": 0.11104183262771736, "n_trades": 1}
OOS: {"cagr": 0.08645669417107849, "ann_vol": 0.12985208753987204, "sharpe": 0.7059013466620672, "sharpe_excess": 0.5337349872054568, "max_drawdown": -0.2380067957808516, "total_return": 1.1095301114781768, "turnover": 4.5927664277707425, "n_trades": 354}
BENCHMARK SPY BUY_AND_HOLD OOS: {"cagr": 0.1501730146769742, "ann_vol": 0.18481310733502943, "sharpe": 0.8520820863900198, "sharpe_excess": 0.7309996879012369, "max_drawdown": -0.3372273754869102, "total_return": 2.5236546429915085, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.07229146863260483, "ann_vol": 0.12586855045510706, "sharpe": 0.6187776679746173, "sharpe_excess": 0.5226430092427011, "max_drawdown": -0.23800679578085215, "total_return": 2.512956791019278, "turnover": 4.812965173896476, "n_trades": 702}
BENCHMARK SPY BUY_AND_HOLD FULL: {"cagr": 0.10949442553382283, "ann_vol": 0.19951702012721212, "sharpe": 0.6215422872795218, "sharpe_excess": 0.5594885948094179, "max_drawdown": -0.5244220707420835, "total_return": 5.491035951732525, "turnover": 0.05551247206803147, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "960_portfolio_optimization_under_transaction", "data_range": {"start": "2008-01-02", "is_end": "2016-12-30", "oos_start": "2017-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.05830670392037174, "ann_vol": 0.12178651948810128, "sharpe": 0.5266339943436827, "sharpe_excess": 0.5112667772169825, "max_drawdown": -0.20036131336958218, "total_return": 0.6652792827677134, "turnover": 5.033230910818112, "n_trades": 348}, "oos": {"cagr": 0.08645669417107849, "ann_vol": 0.12985208753987204, "sharpe": 0.7059013466620672, "sharpe_excess": 0.5337349872054568, "max_drawdown": -0.2380067957808516, "total_return": 1.1095301114781768, "turnover": 4.5927664277707425, "n_trades": 354}, "full": {"cagr": 0.07229146863260483, "ann_vol": 0.12586855045510706, "sharpe": 0.6187776679746173, "sharpe_excess": 0.5226430092427011, "max_drawdown": -0.23800679578085215, "total_return": 2.512956791019278, "turnover": 4.812965173896476, "n_trades": 702}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.0702428067106946, "ann_vol": 0.2132004492349217, "sharpe": 0.4250197746359551, "sharpe_excess": 0.4146658931977292, "max_drawdown": -0.5244220707420835, "total_return": 0.8421317096563437, "turnover": 0.11104183262771736, "n_trades": 1}, "oos": {"cagr": 0.1501730146769742, "ann_vol": 0.18481310733502943, "sharpe": 0.8520820863900198, "sharpe_excess": 0.7309996879012369, "max_drawdown": -0.3372273754869102, "total_return": 2.5236546429915085, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.10949442553382283, "ann_vol": 0.19951702012721212, "sharpe": 0.6215422872795218, "sharpe_excess": 0.5594885948094179, "max_drawdown": -0.5244220707420835, "total_return": 5.491035951732525, "turnover": 0.05551247206803147, "n_trades": 1}}}
```
