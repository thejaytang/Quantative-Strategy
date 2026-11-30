# backtest_results — 628_a_second_order_transport_scheme_for_dyna

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C217；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/628_a_second_order_transport_scheme_for_dyna && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:46:42 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/628_a_second_order_transport_scheme_for_dyna/logs/run_20261127_184642.log
- 日志 sha256：ce2fce7ffc55614e670a14c2d7523658f7a1e09186e7de70aa7520fdb255997d
- 全样本 n_trades：1626
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:44:17+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC (splits and distributions)
IS_DATES: 2010-01-04 to 2017-12-29
OOS_DATES: 2018-01-02 to 2026-04-30
ROBUSTNESS (IS only)
ROBUSTNESS official: {"cagr": 0.13604398385254712, "ann_vol": 0.14830802682957842, "sharpe": 0.9345480745590059, "sharpe_excess": 0.9300625673015221, "max_drawdown": -0.1925326638505621, "total_return": 1.7701399023746287, "turnover": 1.0484608320253894, "n_trades": 800}
ROBUSTNESS new_target_0_10: {"cagr": 0.1374717461850754, "ann_vol": 0.149625747457909, "sharpe": 0.936030504210763, "sharpe_excess": 0.9315662466131853, "max_drawdown": -0.2003925237196399, "total_return": 1.7980726339987054, "turnover": 0.7582367517476589, "n_trades": 796}
ROBUSTNESS new_target_0_50: {"cagr": 0.13619048975268222, "ann_vol": 0.1474740265523762, "sharpe": 0.9398742038054078, "sharpe_excess": 0.9353435668139469, "max_drawdown": -0.19045143770322637, "total_return": 1.7729948661651456, "turnover": 1.2869293118198417, "n_trades": 803}
ROBUSTNESS risk_weighted_procrustes: {"cagr": 0.1360268291810809, "ann_vol": 0.1483130080367089, "sharpe": 0.9344198502105863, "sharpe_excess": 0.9299352182570634, "max_drawdown": -0.1925267665425946, "total_return": 1.769805777135666, "turnover": 1.049993466057098, "n_trades": 800}
ROBUSTNESS local_refit: {"cagr": 0.13481591884026778, "ann_vol": 0.1469603226479622, "sharpe": 0.9344081497541848, "sharpe_excess": 0.9298470646373507, "max_drawdown": -0.19006540835730246, "total_return": 1.7463095079143747, "turnover": 1.5969105385754214, "n_trades": 802}
ROBUSTNESS higher_slippage: {"cagr": 0.13485344492031892, "ann_vol": 0.14831860985180942, "sharpe": 0.9274191812302649, "sharpe_excess": 0.9229398544701192, "max_drawdown": -0.19268868773699366, "total_return": 1.7470350300632833, "turnover": 1.0483648959319134, "n_trades": 800}
EXECUTION_AUDIT: lag=1 sessions, first_signal_close=2009-12-31, first_fill_open=2010-01-04, minimum_cash=0, rejected_overlaps=0
LOOKAHEAD_CHECK: prior close signals, open-only sizing, daily ETF bars, consistent corporate action adjustment, same IS targets and fills without OOS prices
IS: {"cagr": 0.13604398385254712, "ann_vol": 0.14830802682957842, "sharpe": 0.9345480745590059, "sharpe_excess": 0.9300625673015221, "max_drawdown": -0.1925326638505621, "total_return": 1.7701399023746287, "turnover": 1.0484608320253894, "n_trades": 800}
BENCHMARK SPY IS: {"cagr": 0.13713756483945305, "ann_vol": 0.1462722534073922, "sharpe": 0.9520800578417224, "sharpe_excess": 0.9475140126397227, "max_drawdown": -0.186054687909744, "total_return": 1.7915127218824285, "turnover": 0.06254623488419452, "n_trades": 1}
OOS: {"cagr": 0.1264967147849596, "ann_vol": 0.1857868036004194, "sharpe": 0.7344059972389892, "sharpe_excess": 0.6012974490543374, "max_drawdown": -0.3328205456080734, "total_return": 1.6893405705712432, "turnover": 0.9111167435602701, "n_trades": 826}
BENCHMARK SPY OOS: {"cagr": 0.14413156848028175, "ann_vol": 0.19272883729500603, "sharpe": 0.7954137166521795, "sharpe_excess": 0.6670724804602776, "max_drawdown": -0.3371725882604557, "total_return": 2.059675764177669, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.1311672737136329, "ann_vol": 0.1684373377772079, "sharpe": 0.8163328890924386, "sharpe_excess": 0.739633643679791, "max_drawdown": -0.3328205456080737, "total_return": 6.449849625614415, "turnover": 0.9784508034921466, "n_trades": 1626}
BENCHMARK SPY FULL: {"cagr": 0.1406973424263216, "ann_vol": 0.1715124296443427, "sharpe": 0.8536860418984192, "sharpe_excess": 0.7783489391874509, "max_drawdown": -0.33717258826045593, "total_return": 7.541123820537415, "turnover": 0.0306638019536979, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RUN_STATUS: 已回测
RESULTS_JSON: {"strategy": "628_a_second_order_transport_scheme_for_dyna", "data_range": {"start": "2010-01-04", "end": "2026-04-30"}, "is": {"cagr": 0.13604398385254712, "ann_vol": 0.14830802682957842, "sharpe": 0.9345480745590059, "sharpe_excess": 0.9300625673015221, "max_drawdown": -0.1925326638505621, "total_return": 1.7701399023746287, "turnover": 1.0484608320253894, "n_trades": 800}, "oos": {"cagr": 0.1264967147849596, "ann_vol": 0.1857868036004194, "sharpe": 0.7344059972389892, "sharpe_excess": 0.6012974490543374, "max_drawdown": -0.3328205456080734, "total_return": 1.6893405705712432, "turnover": 0.9111167435602701, "n_trades": 826}, "full": {"cagr": 0.1311672737136329, "ann_vol": 0.1684373377772079, "sharpe": 0.8163328890924386, "sharpe_excess": 0.739633643679791, "max_drawdown": -0.3328205456080737, "total_return": 6.449849625614415, "turnover": 0.9784508034921466, "n_trades": 1626}, "benchmark": {"ticker": "SPY", "cagr": 0.1406973424263216, "ann_vol": 0.1715124296443427, "sharpe": 0.8536860418984192, "sharpe_excess": 0.7783489391874509, "max_drawdown": -0.33717258826045593, "total_return": 7.541123820537415, "turnover": 0.0306638019536979, "n_trades": 1}}
```
