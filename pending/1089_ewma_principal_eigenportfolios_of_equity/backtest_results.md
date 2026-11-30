# backtest_results — 1089_ewma_principal_eigenportfolios_of_equity

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C549；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1089_ewma_principal_eigenportfolios_of_equity && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:44:01 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1089_ewma_principal_eigenportfolios_of_equity/logs/run_20261129_144401.log
- 日志 sha256：54683d341abb9365b011f2d0047a24a96ed52b5700c416c3a2887fc5fae63127
- 全样本 n_trades：4576
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:30:44+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split/dividend-adjusted OHLC (total-return)
ROBUSTNESS (IS only)
{"volatility_half_life": 45}: {"cagr": 0.15457479801315877, "ann_vol": 0.20573911830470584, "sharpe": 0.8022962796545201, "sharpe_excess": 0.7536349148195287, "max_drawdown": -0.3560569462493226, "total_return": 0.7759902916855757, "turnover": 0.9404346080884648, "n_trades": 2112}
{"volatility_half_life": 75}: {"cagr": 0.15573754769152348, "ann_vol": 0.2056344912495532, "sharpe": 0.8074883311113007, "sharpe_excess": 0.7588087835561705, "max_drawdown": -0.35652610140461344, "total_return": 0.7831482440335692, "turnover": 0.840854932614336, "n_trades": 2112}
{"matrix_half_life": 189}: {"cagr": 0.15401856804553854, "ann_vol": 0.20593920777954902, "sharpe": 0.7993689233063552, "sharpe_excess": 0.7507559297100691, "max_drawdown": -0.35714674240439026, "total_return": 0.7725737368948806, "turnover": 0.8855932654053693, "n_trades": 2111}
{"matrix_half_life": 315}: {"cagr": 0.15629990164420512, "ann_vol": 0.20540254849238623, "sharpe": 0.8105418197708268, "sharpe_excess": 0.7618061445293637, "max_drawdown": -0.3553743199257663, "total_return": 0.786617876338666, "turnover": 0.866654382430129, "n_trades": 2112}
{"cost_bps": 10, "slippage_bps": 10}: {"cagr": 0.15430584720153245, "ann_vol": 0.20564483341695494, "sharpe": 0.8014313665851643, "sharpe_excess": 0.7527512446132205, "max_drawdown": -0.3563015572228365, "total_return": 0.7743376878686953, "turnover": 0.870808089243463, "n_trades": 2112}
STRATEGY IS: {"cagr": 0.15530973987114843, "ann_vol": 0.20566052314437178, "sharpe": 0.8056146838745363, "sharpe_excess": 0.7569380956593355, "max_drawdown": -0.3562509338386324, "total_return": 0.7805121247976485, "turnover": 0.871679681547846, "n_trades": 2112}
STRATEGY OOS: {"cagr": 0.09639091352182216, "ann_vol": 0.1355817128781562, "sharpe": 0.7465800932238278, "sharpe_excess": 0.4647958182846997, "max_drawdown": -0.17032850191166918, "total_return": 0.5291272236394827, "turnover": 0.6799329242192571, "n_trades": 2464}
STRATEGY FULL: {"cagr": 0.12334925086308098, "ann_vol": 0.17166673649263006, "sharpe": 0.7638978921841723, "sharpe_excess": 0.6175121500866769, "max_drawdown": -0.3562509338386324, "total_return": 1.7226295620482697, "turnover": 0.7689140231270402, "n_trades": 4576}
BENCHMARK SPY IS: {"cagr": 0.17281298039590082, "ann_vol": 0.20812795198824893, "sharpe": 0.8708435639368282, "sharpe_excess": 0.8226900154964518, "max_drawdown": -0.33717291816250655, "total_return": 0.8907771212547608, "turnover": 0.24999826390094518, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.12375894663486818, "ann_vol": 0.17468430013338218, "sharpe": 0.7551630838984287, "sharpe_excess": 0.5363484831884318, "max_drawdown": -0.24496375241215032, "total_return": 0.713407508774474, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.14626224377750066, "ann_vol": 0.19089501955039487, "sharpe": 0.8109577527094786, "sharpe_excess": 0.6792344453179145, "max_drawdown": -0.33717291816250655, "total_return": 2.2396717169768934, "turnover": 0.1160130192388257, "n_trades": 1}
BENCHMARK RSP IS: {"cagr": 0.1444641456515514, "ann_vol": 0.2244535051616044, "sharpe": 0.7143247608065258, "sharpe_excess": 0.6696924810607604, "max_drawdown": -0.3904131284074995, "total_return": 0.7146528960545888, "turnover": 0.24999826390094518, "n_trades": 1}
BENCHMARK RSP OOS: {"cagr": 0.08715441045861057, "ann_vol": 0.16331945819248603, "sharpe": 0.5932754032000811, "sharpe_excess": 0.3592694294501651, "max_drawdown": -0.21384406013983548, "total_return": 0.4705741117293863, "turnover": 0.0, "n_trades": 0}
BENCHMARK RSP FULL: {"cagr": 0.11338342333109448, "ann_vol": 0.19406189640013735, "sharpe": 0.6509920461530766, "sharpe_excess": 0.5214432072423238, "max_drawdown": -0.3904131284074995, "total_return": 1.5215241595396947, "turnover": 0.1160130192388257, "n_trades": 1}
MISSED_REBALANCES: 0
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1089_ewma_principal_eigenportfolios_of_equity", "data_range": {"start": "2018-01-03", "end": "2026-08-21"}, "is": {"cagr": 0.15530973987114843, "ann_vol": 0.20566052314437178, "sharpe": 0.8056146838745363, "sharpe_excess": 0.7569380956593355, "max_drawdown": -0.3562509338386324, "total_return": 0.7805121247976485, "turnover": 0.871679681547846, "n_trades": 2112}, "oos": {"cagr": 0.09639091352182216, "ann_vol": 0.1355817128781562, "sharpe": 0.7465800932238278, "sharpe_excess": 0.4647958182846997, "max_drawdown": -0.17032850191166918, "total_return": 0.5291272236394827, "turnover": 0.6799329242192571, "n_trades": 2464}, "full": {"cagr": 0.12334925086308098, "ann_vol": 0.17166673649263006, "sharpe": 0.7638978921841723, "sharpe_excess": 0.6175121500866769, "max_drawdown": -0.3562509338386324, "total_return": 1.7226295620482697, "turnover": 0.7689140231270402, "n_trades": 4576}, "benchmark": {"cagr": 0.14626224377750066, "ann_vol": 0.19089501955039487, "sharpe": 0.8109577527094786, "sharpe_excess": 0.6792344453179145, "max_drawdown": -0.33717291816250655, "total_return": 2.2396717169768934, "turnover": 0.1160130192388257, "n_trades": 1}}
```
