# backtest_results — 933_fdr_controlled_portfolio_optimization_fo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C366；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/933_fdr_controlled_portfolio_optimization_fo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 13:11:53 CET；耗时：28s；退出码：0
- 日志路径：/workspace/investment-system/strategies/933_fdr_controlled_portfolio_optimization_fo/logs/run_20261128_131153.log
- 日志 sha256：431b23c93dcf3ca0d172dbd6888a6b8792706c28c7d3f7dc63bdd0caa237eeb6
- 全样本 n_trades：417
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/933_fdr_controlled_portfolio_optimization_fo/strategy.py:115: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  raw = pd.read_csv(source, header=[0, 1], index_col=0, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-28T12:11:08+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; ex-date distributions reinvested at the open
ROBUSTNESS (IS ONLY)
target_fdr=0.25 {"cagr": 0.11396296560505137, "ann_vol": 0.15382441122215074, "sharpe": 0.7788283850056512, "sharpe_excess": 0.7484579932976754, "max_drawdown": -0.19722014035869007, "total_return": 1.6368947404515688, "turnover": 6.953930070839622, "n_trades": 218, "tracking_error_ann": 0.0935257212216612, "active_return_ann": -0.014297588681504521, "mean_stock_count": 3.4752650176678443, "empty_signals": 3, "missing_open_rebalances": 0}
target_fdr=0.35 {"cagr": 0.1248250290952937, "ann_vol": 0.14864082942823778, "sharpe": 0.8659914429742838, "sharpe_excess": 0.8346866761519116, "max_drawdown": -0.19964180086919392, "total_return": 1.8770928053437097, "turnover": 6.854535267871416, "n_trades": 255, "tracking_error_ann": 0.08553316928800848, "active_return_ann": -0.005378720086643352, "mean_stock_count": 4.026060070671378, "empty_signals": 2, "missing_open_rebalances": 0}
cost_and_slippage_multiplier=2 {"cagr": 0.1233292387568048, "ann_vol": 0.14959462499529655, "sharpe": 0.852498732053102, "sharpe_excess": 0.8213089851982834, "max_drawdown": -0.20124108114002215, "total_return": 1.8429018675955757, "turnover": 6.676216140308839, "n_trades": 244, "tracking_error_ann": 0.08544585261965237, "active_return_ann": -0.006571178317647776, "mean_stock_count": 3.9730565371024733, "empty_signals": 3, "missing_open_rebalances": 0}
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.1308682985929288, "ann_vol": 0.1495144459149903, "sharpe": 0.8976312107648129, "sharpe_excess": 0.8664127521095033, "max_drawdown": -0.19964196098390552, "total_return": 2.0189815418648878, "turnover": 6.682328197861874, "n_trades": 244}
IS TRACKING: {"tracking_error_ann": 0.08518884525662751, "active_return_ann": 0.00010842666540549249, "mean_stock_count": 3.9730565371024733, "empty_signals": 3, "missing_open_rebalances": 0}
OOS: {"cagr": 0.10369270792846375, "ann_vol": 0.2412685927557819, "sharpe": 0.5305643120966181, "sharpe_excess": 0.4220160705623749, "max_drawdown": -0.3856237517864667, "total_return": 0.8047161692524882, "turnover": 7.573310773443866, "n_trades": 173}
OOS TRACKING: {"tracking_error_ann": 0.14059713982015135, "active_return_ann": -0.0336660629236362, "mean_stock_count": 3.792440318302387, "empty_signals": 0, "missing_open_rebalances": 0}
FULL: {"cagr": 0.11992445363584947, "ann_vol": 0.19151436545660752, "sharpe": 0.6878336074388396, "sharpe_excess": 0.6184937554819739, "max_drawdown": -0.3856237517864669, "total_return": 4.448404803278383, "turnover": 7.038532260422225, "n_trades": 417}
FULL TRACKING: {"tracking_error_ann": 0.11070602237422936, "active_return_ann": -0.013394205969874166, "mean_stock_count": 3.90084835630965, "empty_signals": 3, "missing_open_rebalances": 0}
BENCHMARK SPY: {"cagr": 0.13919532847000338, "ann_vol": 0.1716416407026556, "sharpe": 0.8455070823382514, "sharpe_excess": 0.7681153591692316, "max_drawdown": -0.3372273754869104, "total_return": 6.033575643361464, "turnover": 0.06680805938494168, "n_trades": 1}
LOOKAHEAD_CHECK: positive session lag; open-only sizing; ex-date distributions; IS-only inputs match the IS prefix of the continuous run
RESULTS_JSON: {"strategy": "933_fdr_controlled_portfolio_optimization_fo", "data_range": "2011-01-03 to 2025-12-31", "is": {"cagr": 0.1308682985929288, "ann_vol": 0.1495144459149903, "sharpe": 0.8976312107648129, "sharpe_excess": 0.8664127521095033, "max_drawdown": -0.19964196098390552, "total_return": 2.0189815418648878, "turnover": 6.682328197861874, "n_trades": 244}, "oos": {"cagr": 0.10369270792846375, "ann_vol": 0.2412685927557819, "sharpe": 0.5305643120966181, "sharpe_excess": 0.4220160705623749, "max_drawdown": -0.3856237517864667, "total_return": 0.8047161692524882, "turnover": 7.573310773443866, "n_trades": 173}, "full": {"cagr": 0.11992445363584947, "ann_vol": 0.19151436545660752, "sharpe": 0.6878336074388396, "sharpe_excess": 0.6184937554819739, "max_drawdown": -0.3856237517864669, "total_return": 4.448404803278383, "turnover": 7.038532260422225, "n_trades": 417}, "benchmark": {"cagr": 0.13919532847000338, "ann_vol": 0.1716416407026556, "sharpe": 0.8455070823382514, "sharpe_excess": 0.7681153591692316, "max_drawdown": -0.3372273754869104, "total_return": 6.033575643361464, "turnover": 0.06680805938494168, "n_trades": 1}}
```
