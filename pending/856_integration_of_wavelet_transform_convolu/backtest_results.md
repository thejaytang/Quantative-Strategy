# backtest_results — 856_integration_of_wavelet_transform_convolu

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C520；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/856_integration_of_wavelet_transform_convolu && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:28:16 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/856_integration_of_wavelet_transform_convolu/logs/run_20261128_042816.log
- 日志 sha256：475559fe4e97e2d592a072662c729b9c3fe8fd249d7212a4937d269d3b5ad0dc
- 全样本 n_trades：455
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:22:40+00:00
PRICE_ADJUSTMENT: Yahoo split-restated OHLC with distributions reinvested at ex-date open
IS: {"cagr": 0.2280480927518307, "ann_vol": 0.23201357909551168, "sharpe": 1.0018231367738522, "sharpe_excess": 0.9767516547957794, "max_drawdown": -0.38317624901357483, "total_return": 4.168552956505723, "turnover": 6.540218571407501, "n_trades": 359}
BENCHMARK_IS (initially equal-weight buy and hold): {"cagr": 0.28862767678045365, "ann_vol": 0.22975924863558267, "sharpe": 1.2191481089199394, "sharpe_excess": 1.1937806540461495, "max_drawdown": -0.3003325893370866, "total_return": 6.59595921837862, "turnover": 0.12493709764181216, "n_trades": 4}
OOS: {"cagr": 0.07316327953659663, "ann_vol": 0.2793853667583526, "sharpe": 0.39257801628298145, "sharpe_excess": 0.3052654960499328, "max_drawdown": -0.33985393137967423, "total_return": 0.15103420216559438, "turnover": 6.359347062894774, "n_trades": 96}
BENCHMARK_OOS (initially equal-weight buy and hold): {"cagr": 0.02261978120723085, "ann_vol": 0.2948766598846685, "sharpe": 0.22308029619708514, "sharpe_excess": 0.14028419096605346, "max_drawdown": -0.377593341134039, "total_return": 0.0455655897489855, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.19546819696066864, "ann_vol": 0.24216203337622694, "sharpe": 0.8587376148620744, "sharpe_excess": 0.8194627933494719, "max_drawdown": -0.38317624901357483, "total_return": 4.949181228642185, "turnover": 6.504144873642944, "n_trades": 455}
BENCHMARK_FULL (initially equal-weight buy and hold): {"cagr": 0.23055393441131034, "ann_vol": 0.244131444537726, "sharpe": 0.9722790587643702, "sharpe_excess": 0.9332514026469484, "max_drawdown": -0.37759334113403853, "total_return": 6.94207357987328, "turnover": 0.10001917034098193, "n_trades": 4}
ROBUSTNESS (IS only)
smoothing_sessions=11: {"cagr": 0.2510173636644699, "ann_vol": 0.23132439937855595, "sharpe": 1.0843025764219825, "sharpe_excess": 1.0591613862367844, "max_drawdown": -0.3831762490135745, "total_return": 4.994055157878177, "turnover": 6.394068896817031, "n_trades": 360}
smoothing_sessions=19: {"cagr": 0.2450783894019697, "ann_vol": 0.2308282721393911, "sharpe": 1.0655013022172528, "sharpe_excess": 1.0403137485923244, "max_drawdown": -0.38317624901357505, "total_return": 4.770265510778274, "turnover": 6.463525467163619, "n_trades": 362}
ridge_alpha=12.5: {"cagr": 0.19611520126307358, "ann_vol": 0.22645244937085654, "sharpe": 0.9044007556744976, "sharpe_excess": 0.8786534568793288, "max_drawdown": -0.3831762490135745, "total_return": 3.1867348299705025, "turnover": 6.287045180778409, "n_trades": 358}
ridge_alpha=50.0: {"cagr": 0.25189386366811206, "ann_vol": 0.23248432298763927, "sharpe": 1.0830477691522313, "sharpe_excess": 1.0580321506788282, "max_drawdown": -0.3831762490135743, "total_return": 5.027717814757187, "turnover": 6.495920967058634, "n_trades": 358}
cost_and_slippage_multiplier=2.0: {"cagr": 0.22003933664838926, "ann_vol": 0.2320659608859986, "sharpe": 0.9734441224145431, "sharpe_excess": 0.9483845521534179, "max_drawdown": -0.3843514132040814, "total_return": 3.905100550414316, "turnover": 6.536420643785837, "n_trades": 359}
PARAM_COMBOS_TRIED: 6
STATUS: 已回测
RESULTS_JSON: {"strategy": "856_ integration_of_wavelet_transform_convolu", "data_range": {"start": "2013-10-01", "end": "2023-09-29"}, "is": {"cagr": 0.2280480927518307, "ann_vol": 0.23201357909551168, "sharpe": 1.0018231367738522, "sharpe_excess": 0.9767516547957794, "max_drawdown": -0.38317624901357483, "total_return": 4.168552956505723, "turnover": 6.540218571407501, "n_trades": 359}, "oos": {"cagr": 0.07316327953659663, "ann_vol": 0.2793853667583526, "sharpe": 0.39257801628298145, "sharpe_excess": 0.3052654960499328, "max_drawdown": -0.33985393137967423, "total_return": 0.15103420216559438, "turnover": 6.359347062894774, "n_trades": 96}, "full": {"cagr": 0.19546819696066864, "ann_vol": 0.24216203337622694, "sharpe": 0.8587376148620744, "sharpe_excess": 0.8194627933494719, "max_drawdown": -0.38317624901357483, "total_return": 4.949181228642185, "turnover": 6.504144873642944, "n_trades": 455}, "benchmark": {"cagr": 0.23055393441131034, "ann_vol": 0.244131444537726, "sharpe": 0.9722790587643702, "sharpe_excess": 0.9332514026469484, "max_drawdown": -0.37759334113403853, "total_return": 6.94207357987328, "turnover": 0.10001917034098193, "n_trades": 4}}
```
