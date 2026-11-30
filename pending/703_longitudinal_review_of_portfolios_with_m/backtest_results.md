# backtest_results — 703_longitudinal_review_of_portfolios_with_m

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C270；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/703_longitudinal_review_of_portfolios_with_m && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:16:03 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/703_longitudinal_review_of_portfolios_with_m/logs/run_20261127_191603.log
- 日志 sha256：a02f24d14217e8670a692b988c6a6a489fac239211e50663398c21d67c550f59
- 全样本 n_trades：212
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/703_longitudinal_review_of_portfolios_with_m/strategy.py:67: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(
DATA_FETCHED_AT: 2026-11-27T18:13:17+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close
ROBUSTNESS (IS only)
lookback_sessions=210: {"cagr": -0.016814265686183716, "ann_vol": 0.22630148893874205, "sharpe": 0.038242804859734386, "sharpe_excess": -0.0007107780994261185, "max_drawdown": -0.47298896764427834, "total_return": -0.08116762279398404, "turnover": 1.634987602041892, "n_trades": 100}
lookback_sessions=294: {"cagr": -0.02395188255512548, "ann_vol": 0.22777183345469143, "sharpe": 0.007443788741099636, "sharpe_excess": -0.03125766332541985, "max_drawdown": -0.48377969790474895, "total_return": -0.11398779912785617, "turnover": 1.2526263566977274, "n_trades": 101}
stress_quantile=0.2: {"cagr": -0.012440974030584195, "ann_vol": 0.22926996402231242, "sharpe": 0.060046667420964116, "sharpe_excess": 0.02159748002791714, "max_drawdown": -0.47778811545896116, "total_return": -0.060582894948275845, "turnover": 1.1390886343822635, "n_trades": 78}
stress_quantile=0.3: {"cagr": -0.008466054869863848, "ann_vol": 0.22841607466781835, "sharpe": 0.07697080030654414, "sharpe_excess": 0.03837630905816604, "max_drawdown": -0.47649929214627695, "total_return": -0.04155490505562187, "turnover": 1.397554281915249, "n_trades": 105}
costs_and_slippage_x2: {"cagr": -0.01568947407080712, "ann_vol": 0.22781519487671006, "sharpe": 0.044514566250676214, "sharpe_excess": 0.0058196227930452414, "max_drawdown": -0.47948312407048044, "total_return": -0.07590812097667632, "turnover": 1.411867476783277, "n_trades": 103}
pooled_covariance: {"cagr": -0.020861130171161313, "ann_vol": 0.22728532671497878, "sharpe": 0.02090376372035929, "sharpe_excess": -0.017881129086782695, "max_drawdown": -0.47695539136040177, "total_return": -0.09989303565484131, "turnover": 0.7270891248150267, "n_trades": 56}
IS: {"cagr": -0.012905106143834666, "ann_vol": 0.22773770924777362, "sharpe": 0.056848777821472844, "sharpe_excess": 0.01814030245986907, "max_drawdown": -0.47792393949413037, "total_return": -0.06278485639446918, "turnover": 1.4126539430929455, "n_trades": 103}
BENCHMARK_EQUAL_WEIGHT_IS: {"cagr": 0.052854101986701485, "ann_vol": 0.2706543868536452, "sharpe": 0.3253352548001087, "sharpe_excess": 0.29277851368893004, "max_drawdown": -0.5515734216182131, "total_return": 0.29319328906699016, "turnover": 0.5798128565724673, "n_trades": 180}
OOS: {"cagr": 0.040027190749829744, "ann_vol": 0.28684797872665285, "sharpe": 0.2825058764430857, "sharpe_excess": 0.19128906179547925, "max_drawdown": -0.605110919972287, "total_return": 0.26472939282900376, "turnover": 0.8542223101178474, "n_trades": 109}
BENCHMARK_EQUAL_WEIGHT_OOS: {"cagr": 0.0680846265404853, "ann_vol": 0.33688999327689756, "sharpe": 0.3669049184454139, "sharpe_excess": 0.28921018725585274, "max_drawdown": -0.6504603193848942, "total_return": 0.4831324136211348, "turnover": 0.32961813378802324, "n_trades": 216}
FULL: {"cagr": 0.01561009002504421, "ann_vol": 0.2615884612273148, "sharpe": 0.19140181082251906, "sharpe_excess": 0.12155152934017295, "max_drawdown": -0.6278870050482421, "total_return": 0.18532353952237535, "turnover": 1.1082017006755747, "n_trades": 212}
BENCHMARK_EQUAL_WEIGHT_FULL: {"cagr": 0.061130530661291926, "ann_vol": 0.3084818033747357, "sharpe": 0.34827568153914584, "sharpe_excess": 0.28902201307776726, "max_drawdown": -0.6504603193848946, "total_return": 0.9179768840925766, "turnover": 0.44340879223445523, "n_trades": 396}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "703_ longitudinal_review_of_portfolios_with_m", "data_range": ["2015-01-02", "2025-12-31"], "is": {"cagr": -0.012905106143834666, "ann_vol": 0.22773770924777362, "sharpe": 0.056848777821472844, "sharpe_excess": 0.01814030245986907, "max_drawdown": -0.47792393949413037, "total_return": -0.06278485639446918, "turnover": 1.4126539430929455, "n_trades": 103}, "oos": {"cagr": 0.040027190749829744, "ann_vol": 0.28684797872665285, "sharpe": 0.2825058764430857, "sharpe_excess": 0.19128906179547925, "max_drawdown": -0.605110919972287, "total_return": 0.26472939282900376, "turnover": 0.8542223101178474, "n_trades": 109}, "full": {"cagr": 0.01561009002504421, "ann_vol": 0.2615884612273148, "sharpe": 0.19140181082251906, "sharpe_excess": 0.12155152934017295, "max_drawdown": -0.6278870050482421, "total_return": 0.18532353952237535, "turnover": 1.1082017006755747, "n_trades": 212}, "benchmark": {"cagr": 0.061130530661291926, "ann_vol": 0.3084818033747357, "sharpe": 0.34827568153914584, "sharpe_excess": 0.28902201307776726, "max_drawdown": -0.6504603193848946, "total_return": 0.9179768840925766, "turnover": 0.44340879223445523, "n_trades": 396}}
```
