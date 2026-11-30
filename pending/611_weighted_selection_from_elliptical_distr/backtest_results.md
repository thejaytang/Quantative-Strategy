# backtest_results — 611_weighted_selection_from_elliptical_distr

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C205；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/611_weighted_selection_from_elliptical_distr && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:29:34 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/611_weighted_selection_from_elliptical_distr/logs/run_20261127_182934.log
- 日志 sha256：18f87939faa8a620cb06b1b299cb9941c6d7ddf17702e62b4bd7ebfae18a634b
- 全样本 n_trades：1734
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:22:54+00:00
PRICE_ADJUSTMENT: yfinance split-normalized OHLC with forward ex-date total-return scaling
ROBUSTNESS IS lookback_sessions=189 {"cagr": 0.020528416671558913, "ann_vol": 0.071261000795282, "sharpe": 0.3208412497061904, "sharpe_excess": 0.28292706816481555, "max_drawdown": -0.1326191537687399, "total_return": 0.17614464728467905, "turnover": 8.062423928962799, "n_trades": 916}
ROBUSTNESS IS lookback_sessions=315 {"cagr": 0.03292124831206178, "ann_vol": 0.07613218873970329, "sharpe": 0.4635864549170821, "sharpe_excess": 0.4278723032281464, "max_drawdown": -0.11211639090385694, "total_return": 0.2951330983794491, "turnover": 5.701020714119479, "n_trades": 920}
ROBUSTNESS IS kernel_bandwidth=1.1 {"cagr": 0.024734769801215695, "ann_vol": 0.07397963047709158, "sharpe": 0.3673101105307047, "sharpe_excess": 0.33046171243494576, "max_drawdown": -0.1275341604515715, "total_return": 0.21541150307642742, "turnover": 7.593512381866219, "n_trades": 934}
ROBUSTNESS IS kernel_bandwidth=1.9 {"cagr": 0.034088822254065176, "ann_vol": 0.07470605123398624, "sharpe": 0.4861135244734336, "sharpe_excess": 0.449369176823778, "max_drawdown": -0.10902253735805523, "total_return": 0.3068678469457431, "turnover": 6.760923341471982, "n_trades": 939}
ROBUSTNESS IS friction_x3 {"cagr": 0.01831855419735784, "ann_vol": 0.07396949132535813, "sharpe": 0.28243485710017424, "sharpe_excess": 0.24567995921303223, "max_drawdown": -0.13196009681549103, "total_return": 0.15596349006139265, "turnover": 6.93941913784694, "n_trades": 934}
STRATEGY IS: {"cagr": 0.032539739207044116, "ann_vol": 0.07348303057499204, "sharpe": 0.4725662502534742, "sharpe_excess": 0.4353633256472011, "max_drawdown": -0.11616440656374882, "total_return": 0.2913187580881025, "turnover": 6.954632709458728, "n_trades": 934}
STRATEGY OOS: {"cagr": 0.026540639757184792, "ann_vol": 0.0880064426814373, "sharpe": 0.34177788282046967, "sharpe_excess": 0.05443217185013323, "max_drawdown": -0.26937191970558805, "total_return": 0.20074961944292902, "turnover": 9.479376111428904, "n_trades": 800}
STRATEGY FULL: {"cagr": 0.029736233218249364, "ann_vol": 0.08057516646711187, "sharpe": 0.40406189694397454, "sharpe_excess": 0.23962316252303692, "max_drawdown": -0.2693719197055908, "total_return": 0.5505505073537886, "turnover": 8.132667806878535, "n_trades": 1734}
BENCHMARK SPY IS: {"cagr": 0.11094561515138501, "ann_vol": 0.14501645811396874, "sharpe": 0.7983322830379019, "sharpe_excess": 0.7791074660575652, "max_drawdown": -0.19348907078015165, "total_return": 1.3164189586553636, "turnover": 0.1251233855607613, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.1722366022053501, "ann_vol": 0.19775763939912472, "sharpe": 0.9029496676711228, "sharpe_excess": 0.7749497860863026, "max_drawdown": -0.33717263923504426, "total_return": 2.0339712691843164, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.13913441746064548, "ann_vol": 0.17164149143636234, "sharpe": 0.8451959241372825, "sharpe_excess": 0.7677875586383766, "max_drawdown": -0.33717263923504404, "total_return": 6.027948567954199, "turnover": 0.06674131806687482, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RUN_STATUS: 已回测，确有交易
RESULTS_JSON: {"strategy": "611_weighted_selection_from_elliptical_distr", "data_range": {"start": "2011-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.032539739207044116, "ann_vol": 0.07348303057499204, "sharpe": 0.4725662502534742, "sharpe_excess": 0.4353633256472011, "max_drawdown": -0.11616440656374882, "total_return": 0.2913187580881025, "turnover": 6.954632709458728, "n_trades": 934}, "oos": {"cagr": 0.026540639757184792, "ann_vol": 0.0880064426814373, "sharpe": 0.34177788282046967, "sharpe_excess": 0.05443217185013323, "max_drawdown": -0.26937191970558805, "total_return": 0.20074961944292902, "turnover": 9.479376111428904, "n_trades": 800}, "full": {"cagr": 0.029736233218249364, "ann_vol": 0.08057516646711187, "sharpe": 0.40406189694397454, "sharpe_excess": 0.23962316252303692, "max_drawdown": -0.2693719197055908, "total_return": 0.5505505073537886, "turnover": 8.132667806878535, "n_trades": 1734}, "benchmark": {"name": "SPY", "is": {"cagr": 0.11094561515138501, "ann_vol": 0.14501645811396874, "sharpe": 0.7983322830379019, "sharpe_excess": 0.7791074660575652, "max_drawdown": -0.19348907078015165, "total_return": 1.3164189586553636, "turnover": 0.1251233855607613, "n_trades": 1}, "oos": {"cagr": 0.1722366022053501, "ann_vol": 0.19775763939912472, "sharpe": 0.9029496676711228, "sharpe_excess": 0.7749497860863026, "max_drawdown": -0.33717263923504426, "total_return": 2.0339712691843164, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13913441746064548, "ann_vol": 0.17164149143636234, "sharpe": 0.8451959241372825, "sharpe_excess": 0.7677875586383766, "max_drawdown": -0.33717263923504404, "total_return": 6.027948567954199, "turnover": 0.06674131806687482, "n_trades": 1}}}
```
