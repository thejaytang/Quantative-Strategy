# backtest_results — 596_equilibrium_portfolio_selection_under_ut

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C196；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/596_equilibrium_portfolio_selection_under_ut && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:29:35 CET；耗时：30s；退出码：0
- 日志路径：/workspace/investment-system/strategies/596_equilibrium_portfolio_selection_under_ut/logs/run_20261127_182935.log
- 日志 sha256：4eb5696a5b7f620911d35252db8c57cc58cc891147317994e1f7f4293f8d9aa1
- 全样本 n_trades：530
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:27:57+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return adjusted open and close
ROBUSTNESS: in-sample only, fixed cases, no model selection
{"case": "lower_zeta", "changes": {"zeta": 0.75}, "is": {"cagr": 0.08960975684014838, "ann_vol": 0.11144103481553111, "sharpe": 0.8260293540533107, "sharpe_excess": 0.7607251255125694, "max_drawdown": -0.15266156537700237, "total_return": 0.6723612623267579, "turnover": 2.7528708256257652, "n_trades": 241}}
{"case": "higher_zeta", "changes": {"zeta": 1.25}, "is": {"cagr": 0.08832083219814502, "ann_vol": 0.11059921039046276, "sharpe": 0.8207661709869859, "sharpe_excess": 0.7549700093115507, "max_drawdown": -0.15266156537700182, "total_return": 0.6605422585620984, "turnover": 2.7955762479713466, "n_trades": 240}}
{"case": "lower_gamma", "changes": {"gamma": 0.05}, "is": {"cagr": 0.08916948021996629, "ann_vol": 0.11117743695418185, "sharpe": 0.824087242345705, "sharpe_excess": 0.7586268113019641, "max_drawdown": -0.15266156537700093, "total_return": 0.6683162192974992, "turnover": 2.7722883405954764, "n_trades": 244}}
{"case": "higher_gamma", "changes": {"gamma": 0.15}, "is": {"cagr": 0.08884391597786223, "ann_vol": 0.11102695594600114, "sharpe": 0.822360189067546, "sharpe_excess": 0.7568132582594994, "max_drawdown": -0.1526615653770007, "total_return": 0.6653303417095959, "turnover": 2.788082035910722, "n_trades": 242}}
{"case": "single_period", "changes": {"decision_periods": 1}, "is": {"cagr": 0.08892593652484382, "ann_vol": 0.11109421443409381, "sharpe": 0.8226077878661713, "sharpe_excess": 0.7570995666518534, "max_drawdown": -0.15266156537700182, "total_return": 0.6660821645074089, "turnover": 2.77555446864985, "n_trades": 242}}
{"case": "higher_cost", "changes": {"fee_bps": 10.0, "slippage_bps": 10.0}, "is": {"cagr": 0.08447810011171342, "ann_vol": 0.11114517292247371, "sharpe": 0.785443933548358, "sharpe_excess": 0.719985010839595, "max_drawdown": -0.15361104265225256, "total_return": 0.6257179011577962, "turnover": 2.777498538747617, "n_trades": 242}}
EXECUTION_AUDIT: lag=1 sessions, first_fill=2014-01-03, scheduled_fills=154, min_cash=3.22550146314e-18
LOOKAHEAD_CHECK: lagged open fills, completed scenario intervals, close-observed ETF states, adjusted price ratios, identical IS targets with OOS rows removed
IS: {"cagr": 0.08900942751204255, "ann_vol": 0.11110663247447894, "sharpe": 0.8232184908638394, "sharpe_excess": 0.7577175272142587, "max_drawdown": -0.15266156537699982, "total_return": 0.6668477561618276, "turnover": 2.7789401270898617, "n_trades": 242}
OOS: {"cagr": 0.10866883578056807, "ann_vol": 0.16633472014952727, "sharpe": 0.7042413887907264, "sharpe_excess": 0.5397994718333486, "max_drawdown": -0.34495326449322095, "total_return": 1.0195610230136154, "turnover": 3.0137004551635256, "n_trades": 288}
FULL: {"cagr": 0.09942587613528309, "ann_vol": 0.143150292150608, "sharpe": 0.7343742211639024, "sharpe_excess": 0.6089639238827314, "max_drawdown": -0.3449532644932205, "total_return": 2.3663007596421455, "turnover": 2.9038497903382297, "n_trades": 530}
BENCHMARK: SPY buy and hold from first strategy fill
BENCHMARK_IS: {"cagr": 0.12030955926366516, "ann_vol": 0.1307470406987524, "sharpe": 0.9345684395494369, "sharpe_excess": 0.878986607298227, "max_drawdown": -0.193488962502936, "total_return": 0.975316440601949, "turnover": 0.16680401521093757, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.1493942284337182, "ann_vol": 0.19958295796266257, "sharpe": 0.7978372089755579, "sharpe_excess": 0.6606635503495971, "max_drawdown": -0.3371725882604557, "total_return": 1.5822907145832703, "turnover": 0.0, "n_trades": 0}
BENCHMARK_FULL: {"cagr": 0.1356919095272182, "ann_vol": 0.17083948264846197, "sharpe": 0.8306127815646838, "sharpe_excess": 0.725452307656317, "max_drawdown": -0.3371725882604557, "total_return": 4.100841302930063, "turnover": 0.07805208025054718, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RUN_STATUS: 已回测
RESULTS_JSON: {"strategy": "596_equilibrium_portfolio_selection_under_ut", "data_range": {"start": "2014-01-02", "end": "2026-10-30"}, "is": {"cagr": 0.08900942751204255, "ann_vol": 0.11110663247447894, "sharpe": 0.8232184908638394, "sharpe_excess": 0.7577175272142587, "max_drawdown": -0.15266156537699982, "total_return": 0.6668477561618276, "turnover": 2.7789401270898617, "n_trades": 242}, "oos": {"cagr": 0.10866883578056807, "ann_vol": 0.16633472014952727, "sharpe": 0.7042413887907264, "sharpe_excess": 0.5397994718333486, "max_drawdown": -0.34495326449322095, "total_return": 1.0195610230136154, "turnover": 3.0137004551635256, "n_trades": 288}, "full": {"cagr": 0.09942587613528309, "ann_vol": 0.143150292150608, "sharpe": 0.7343742211639024, "sharpe_excess": 0.6089639238827314, "max_drawdown": -0.3449532644932205, "total_return": 2.3663007596421455, "turnover": 2.9038497903382297, "n_trades": 530}, "benchmark": {"ticker": "SPY", "cagr": 0.1356919095272182, "ann_vol": 0.17083948264846197, "sharpe": 0.8306127815646838, "sharpe_excess": 0.725452307656317, "max_drawdown": -0.3371725882604557, "total_return": 4.100841302930063, "turnover": 0.07805208025054718, "n_trades": 1}}
```
