# backtest_results — 1112_volts_a_volatility_based_trading_system

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C572；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1112_volts_a_volatility_based_trading_system && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:19:32 CET；耗时：8s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1112_volts_a_volatility_based_trading_system/logs/run_20261129_151932.log
- 日志 sha256：d0ef133fa2d4a750cb884194c1154d3b904d7b38322ea2cd4c81b53cd06d3370
- 全样本 n_trades：327
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:17:44+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, total-return OHLC
ROBUSTNESS (IS only):
  default: {"cagr": 0.05455732845400818, "ann_vol": 0.12427413838167391, "sharpe": 0.48967425438720596, "sharpe_excess": 0.0799019736631993, "max_drawdown": -0.11064079886137324, "total_return": 0.0731704614310571, "turnover": 11.767611831996751, "n_trades": 165}
  volatility_window=16: {"cagr": 0.02543270467282821, "ann_vol": 0.12466202093665817, "sharpe": 0.2639567293508227, "sharpe_excess": -0.14450887260175768, "max_drawdown": -0.09810702067785526, "total_return": 0.033950157287315985, "turnover": 12.1702724733605, "n_trades": 168}
  volatility_window=26: {"cagr": 0.009163761602872134, "ann_vol": 0.12725516597844894, "sharpe": 0.13550730513350864, "sharpe_excess": -0.264675172826523, "max_drawdown": -0.10501258196226193, "total_return": 0.012200331127684372, "turnover": 13.529463473181018, "n_trades": 165}
  granger_lag=4: {"cagr": -0.03143984639202635, "ann_vol": 0.1100265189955228, "sharpe": -0.2352189613803399, "sharpe_excess": -0.6981176473853595, "max_drawdown": -0.09610292937720533, "total_return": -0.04157709498427242, "turnover": 12.672695823574504, "n_trades": 145}
  granger_lag=6: {"cagr": 0.05857093930206703, "ann_vol": 0.12368358266045745, "sharpe": 0.5222253306863153, "sharpe_excess": 0.11045943446455374, "max_drawdown": -0.10576302325065345, "total_return": 0.07860358939103196, "turnover": 13.153078565621051, "n_trades": 169}
  costs_x2: {"cagr": 0.04226042414773934, "ann_vol": 0.12415118023496104, "sharpe": 0.39554543290509914, "sharpe_excess": -0.014619659718335176, "max_drawdown": -0.11313487395361332, "total_return": 0.05656688667586596, "turnover": 11.767200427207241, "n_trades": 165}
PARAM_COMBOS_TRIED: 6
IS_PREFIX_CHECK: matching signals and daily results with OOS bars removed
IS: {"cagr": 0.05455732845400818, "ann_vol": 0.12427413838167391, "sharpe": 0.48967425438720596, "sharpe_excess": 0.0799019736631993, "max_drawdown": -0.11064079886137324, "total_return": 0.0731704614310571, "turnover": 11.767611831996751, "n_trades": 165}
OOS: {"cagr": -0.004201654065761895, "ann_vol": 0.13821439313914688, "sharpe": 0.0387920975889883, "sharpe_excess": -0.24040515152722394, "max_drawdown": -0.1404189943876507, "total_return": -0.007938210675778823, "turnover": 10.17886255398487, "n_trades": 162}
FULL: {"cagr": 0.019632538138842248, "ann_vol": 0.13265199738946024, "sharpe": 0.21300534081096584, "sharpe_excess": -0.11634206111410181, "max_drawdown": -0.1404189943876506, "total_return": 0.06465140821719673, "turnover": 10.834319460553813, "n_trades": 327}
BENCHMARK SPY: {"cagr": 0.16682989986530705, "ann_vol": 0.15708933298099245, "sharpe": 1.060662705502732, "sharpe_excess": 0.7817650706069442, "max_drawdown": -0.187552240078954, "total_return": 0.6440431596577192, "turnover": 0.310034727751163, "n_trades": 1}
RESULTS_JSON: {"strategy": "1112_volts_a_volatility_based_trading_system", "data_range": ["2023-09-01", "2026-11-25"], "is": {"cagr": 0.05455732845400818, "ann_vol": 0.12427413838167391, "sharpe": 0.48967425438720596, "sharpe_excess": 0.0799019736631993, "max_drawdown": -0.11064079886137324, "total_return": 0.0731704614310571, "turnover": 11.767611831996751, "n_trades": 165}, "oos": {"cagr": -0.004201654065761895, "ann_vol": 0.13821439313914688, "sharpe": 0.0387920975889883, "sharpe_excess": -0.24040515152722394, "max_drawdown": -0.1404189943876507, "total_return": -0.007938210675778823, "turnover": 10.17886255398487, "n_trades": 162}, "full": {"cagr": 0.019632538138842248, "ann_vol": 0.13265199738946024, "sharpe": 0.21300534081096584, "sharpe_excess": -0.11634206111410181, "max_drawdown": -0.1404189943876506, "total_return": 0.06465140821719673, "turnover": 10.834319460553813, "n_trades": 327}, "benchmark": {"cagr": 0.16682989986530705, "ann_vol": 0.15708933298099245, "sharpe": 1.060662705502732, "sharpe_excess": 0.7817650706069442, "max_drawdown": -0.187552240078954, "total_return": 0.6440431596577192, "turnover": 0.310034727751163, "n_trades": 1}}
```
