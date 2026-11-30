# backtest_results — 890_portfolio_construction_using_black_litte

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C239；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/890_portfolio_construction_using_black_litte && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:19:43 CET；耗时：19s；退出码：0
- 日志路径：/workspace/investment-system/strategies/890_portfolio_construction_using_black_litte/logs/run_20261128_051943.log
- 日志 sha256：d5c87dfbf47e4f5803f53f8f307888a7a39d097c4473001fc3b00de870906642
- 全样本 n_trades：1267
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:17:31+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-normalized OHLC; ex-date distributions enter total returns and simulation cash
ROBUSTNESS (IS only)
  Ridge penalty 0.25: {"cagr": 0.04184622988997977, "ann_vol": 0.15776301895597158, "sharpe": 0.3388521970696452, "sharpe_excess": 0.23606901038198386, "max_drawdown": -0.24691461630586464, "total_return": 0.1659849439869454, "turnover": 17.840894108699747, "n_trades": 867}
  Ridge penalty 1: {"cagr": 0.03431763591180759, "ann_vol": 0.1591812899076924, "sharpe": 0.2916819231340929, "sharpe_excess": 0.18978571467376248, "max_drawdown": -0.2482843313284746, "total_return": 0.13473404816422407, "turnover": 14.426857342067192, "n_trades": 801}
  Markowitz prior only: {"cagr": 0.009431678197601379, "ann_vol": 0.16661380772693907, "sharpe": 0.1397277057408021, "sharpe_excess": 0.04233244286529629, "max_drawdown": -0.2835876436810535, "total_return": 0.03579141760267035, "turnover": 10.196152241229415, "n_trades": 511}
  Friction x2: {"cagr": 0.0314968224515888, "ann_vol": 0.15810293878277024, "sharpe": 0.27530870180195, "sharpe_excess": 0.172718780719483, "max_drawdown": -0.25733308049571846, "total_return": 0.12318465167732429, "turnover": 16.075111024174955, "n_trades": 831}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: completed signal close precedes fill open; open-based sizing; spot ETF bars and ex-date cash flows; split-normalized price ratios; matured forward labels; fixed specification with IS-only variants and sequential OOS refits.
IS: {"cagr": 0.039824400731970355, "ann_vol": 0.15804076358334912, "sharpe": 0.3262383005104272, "sharpe_excess": 0.2236219634190691, "max_drawdown": -0.24002257517207792, "total_return": 0.15753122488250604, "turnover": 16.078266502319895, "n_trades": 831}
OOS: {"cagr": 0.17757221371483256, "ann_vol": 0.1565923511418237, "sharpe": 1.1226020951091304, "sharpe_excess": 0.8300742293048222, "max_drawdown": -0.15797657099612172, "total_return": 0.3848786038530094, "turnover": 17.746160713385002, "n_trades": 436}
FULL: {"cagr": 0.08571654263685091, "ann_vol": 0.15752931339274664, "sharpe": 0.6010810482411674, "sharpe_excess": 0.43300546849094435, "max_drawdown": -0.24002257517207792, "total_return": 0.6030402266315549, "turnover": 16.657300315566566, "n_trades": 1267}
BENCHMARK SPY IS: {"cagr": 0.20458887843493923, "ann_vol": 0.18116834767882256, "sharpe": 1.1183355286107604, "sharpe_excess": 1.0288422629282215, "max_drawdown": -0.2390990464406454, "total_return": 1.008282922589021, "turnover": 0.2668157446700378, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.20231728449428932, "ann_vol": 0.1551707776130415, "sharpe": 1.2647592647965034, "sharpe_excess": 0.9688103267637835, "max_drawdown": -0.17848069286472945, "total_return": 0.4434545339192715, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.20379977551074546, "ann_vol": 0.17253299865074595, "sharpe": 1.161524770647813, "sharpe_excess": 1.0077698784744233, "max_drawdown": -0.2390990464406454, "total_return": 1.8988650900037833, "turnover": 0.17418676553839263, "n_trades": 1}
STATUS: 已回测
RESULTS_JSON: {"strategy": "890_portfolio_construction_using_black_litte", "data_range": ["2020-04-01", "2025-12-31"], "is": {"cagr": 0.039824400731970355, "ann_vol": 0.15804076358334912, "sharpe": 0.3262383005104272, "sharpe_excess": 0.2236219634190691, "max_drawdown": -0.24002257517207792, "total_return": 0.15753122488250604, "turnover": 16.078266502319895, "n_trades": 831}, "oos": {"cagr": 0.17757221371483256, "ann_vol": 0.1565923511418237, "sharpe": 1.1226020951091304, "sharpe_excess": 0.8300742293048222, "max_drawdown": -0.15797657099612172, "total_return": 0.3848786038530094, "turnover": 17.746160713385002, "n_trades": 436}, "full": {"cagr": 0.08571654263685091, "ann_vol": 0.15752931339274664, "sharpe": 0.6010810482411674, "sharpe_excess": 0.43300546849094435, "max_drawdown": -0.24002257517207792, "total_return": 0.6030402266315549, "turnover": 16.657300315566566, "n_trades": 1267}, "benchmark": {"cagr": 0.20379977551074546, "ann_vol": 0.17253299865074595, "sharpe": 1.161524770647813, "sharpe_excess": 1.0077698784744233, "max_drawdown": -0.2390990464406454, "total_return": 1.8988650900037833, "turnover": 0.17418676553839263, "n_trades": 1}}
```
