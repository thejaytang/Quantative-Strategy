# backtest_results — 966_robust_portfolio_selection_under_recover

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C382；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/966_robust_portfolio_selection_under_recover && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 15:17:02 CET；耗时：17s；退出码：0
- 日志路径：/workspace/investment-system/strategies/966_robust_portfolio_selection_under_recover/logs/run_20261128_151702.log
- 日志 sha256：594dca422f4a4ea95f520a41a82bc2fc4559984a4c0f90ab50ad4230917058fd
- 全样本 n_trades：629
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T12:50:39.178077+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False), with dividends and capital gains reinvested at the ex-date open in synthetic total-return units
ROBUSTNESS (IS ONLY)
lookback_210: {"cagr": 0.05294525336706157, "ann_vol": 0.03522147180393661, "sharpe": 1.4825269338282399, "sharpe_excess": 1.331653676293828, "max_drawdown": -0.05542418164572693, "total_return": 0.5097000926846629, "turnover": 1.127560162256164, "n_trades": 363}
lookback_294: {"cagr": 0.05163453343912261, "ann_vol": 0.03485965404128692, "sharpe": 1.4618118175074695, "sharpe_excess": 1.309292563708907, "max_drawdown": -0.053062082548282374, "total_return": 0.49476063092880174, "turnover": 0.8680134480378608, "n_trades": 344}
box_020: {"cagr": 0.05069482483302967, "ann_vol": 0.03518258742109342, "sharpe": 1.4233009861381174, "sharpe_excess": 1.2727594026789673, "max_drawdown": -0.059826200613444236, "total_return": 0.4841296685779686, "turnover": 1.1380607695481377, "n_trades": 355}
box_040: {"cagr": 0.05190253492256325, "ann_vol": 0.03498146635408966, "sharpe": 1.4641275598874615, "sharpe_excess": 1.312530404926203, "max_drawdown": -0.056349841426104, "total_return": 0.4978047242370216, "turnover": 1.0609462019215812, "n_trades": 352}
higher_friction: {"cagr": 0.04931753664640248, "ann_vol": 0.035268060440963665, "sharpe": 1.382738139885588, "sharpe_excess": 1.232787775349479, "max_drawdown": -0.060338050712914204, "total_return": 0.4686678643843518, "turnover": 1.0814593633520602, "n_trades": 353}
full_recovery_only: {"cagr": 0.05118138957190754, "ann_vol": 0.03520511612204939, "sharpe": 1.43556664642709, "sharpe_excess": 1.2852602437609035, "max_drawdown": -0.05993583762349319, "total_return": 0.48962590891976077, "turnover": 1.0584435882778476, "n_trades": 350}
IS strategy: {"cagr": 0.0510214357815304, "ann_vol": 0.03522290746010005, "sharpe": 1.4305381576450598, "sharpe_excess": 1.2803027281795791, "max_drawdown": -0.05993583762349319, "total_return": 0.4878171080337925, "turnover": 1.081956657309501, "n_trades": 353}
IS benchmark: {"cagr": 0.09904638859002812, "ann_vol": 0.07428856200367234, "sharpe": 1.3086959542550138, "sharpe_excess": 1.2365759162589036, "max_drawdown": -0.1121802816211821, "total_return": 1.1255784591170093, "turnover": 0.28919699649894703, "n_trades": 192}
OOS strategy: {"cagr": 0.011845696727166066, "ann_vol": 0.08220099006308465, "sharpe": 0.18444931567024286, "sharpe_excess": -0.1336379416608531, "max_drawdown": -0.22048377588329982, "total_return": 0.07301194068771899, "turnover": 1.1742751870167802, "n_trades": 276}
OOS benchmark: {"cagr": 0.09492964689276917, "ann_vol": 0.13108051466410808, "sharpe": 0.7576594772743007, "sharpe_excess": 0.5580294112390783, "max_drawdown": -0.2163894181474454, "total_return": 0.7206483116148679, "turnover": 0.20575759122089943, "n_trades": 144}
FULL strategy: {"cagr": 0.034055828626896156, "ann_vol": 0.06003220006503171, "sharpe": 0.5879621525020211, "sharpe_excess": 0.35115875263832647, "max_drawdown": -0.22048377588329837, "total_return": 0.5964455224797378, "turnover": 1.1215067546954602, "n_trades": 629}
FULL benchmark: {"cagr": 0.0972808472942932, "ann_vol": 0.10252804670067885, "sharpe": 0.95698604045394, "sharpe_excess": 0.8179468628197424, "max_drawdown": -0.21638941814744528, "total_return": 2.6573729868846305, "turnover": 0.2534507967377834, "n_trades": 336}
BENCHMARK_WEIGHTS: {"SPY": 0.6, "BND": 0.4}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "966_robust_portfolio_selection_under_recover", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.0510214357815304, "ann_vol": 0.03522290746010005, "sharpe": 1.4305381576450598, "sharpe_excess": 1.2803027281795791, "max_drawdown": -0.05993583762349319, "total_return": 0.4878171080337925, "turnover": 1.081956657309501, "n_trades": 353}, "oos": {"cagr": 0.011845696727166066, "ann_vol": 0.08220099006308465, "sharpe": 0.18444931567024286, "sharpe_excess": -0.1336379416608531, "max_drawdown": -0.22048377588329982, "total_return": 0.07301194068771899, "turnover": 1.1742751870167802, "n_trades": 276}, "full": {"cagr": 0.034055828626896156, "ann_vol": 0.06003220006503171, "sharpe": 0.5879621525020211, "sharpe_excess": 0.35115875263832647, "max_drawdown": -0.22048377588329837, "total_return": 0.5964455224797378, "turnover": 1.1215067546954602, "n_trades": 629}, "benchmark": {"cagr": 0.0972808472942932, "ann_vol": 0.10252804670067885, "sharpe": 0.95698604045394, "sharpe_excess": 0.8179468628197424, "max_drawdown": -0.21638941814744528, "total_return": 2.6573729868846305, "turnover": 0.2534507967377834, "n_trades": 336}}
```
