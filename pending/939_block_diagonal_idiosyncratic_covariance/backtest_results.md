# backtest_results — 939_block_diagonal_idiosyncratic_covariance

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C373；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/939_block_diagonal_idiosyncratic_covariance && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 13:11:53 CET；耗时：37s；退出码：0
- 日志路径：/workspace/investment-system/strategies/939_block_diagonal_idiosyncratic_covariance/logs/run_20261128_131153.log
- 日志 sha256：356caa22b5ffbe8015d2d0f8847b0f89d7d6ae66bb4874fd7461276891548a44
- 全样本 n_trades：1868
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/939_block_diagonal_idiosyncratic_covariance/strategy.py:85: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  table = pd.read_csv(cached, header=[0, 1], index_col=0, parse_dates=True, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-28T12:11:25+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close plus explicit ex-date cash distributions
LOOKAHEAD_CHECK: trailing closes; fills at a later open; ex-date distributions credited at close; split-consistent price units; sensitivity runs stop at the IS boundary.
ROBUSTNESS (IS only)
  pca_3: {"cagr": 0.025739794440674535, "ann_vol": 0.0301931972276687, "sharpe": 0.8568530982359704, "sharpe_excess": 0.7513707618693102, "max_drawdown": -0.06781994829664795, "total_return": 0.19422247135598347, "turnover": 1.0247052785332447, "n_trades": 935}
  pca_5: {"cagr": 0.023902747234623378, "ann_vol": 0.02995446106129769, "sharpe": 0.8035932148894132, "sharpe_excess": 0.6974385069194508, "max_drawdown": -0.0679450373769267, "total_return": 0.179364690615615, "turnover": 0.9251225812564381, "n_trades": 889}
  cutoff_0.8: {"cagr": 0.024463009251274315, "ann_vol": 0.029894993896693117, "sharpe": 0.8234324737464298, "sharpe_excess": 0.7170749179256596, "max_drawdown": -0.06785525156805061, "total_return": 0.1838791298721949, "turnover": 0.9050439108677866, "n_trades": 954}
  cutoff_1.2: {"cagr": 0.02445984309958882, "ann_vol": 0.029888648604935855, "sharpe": 0.8234976525342487, "sharpe_excess": 0.7170929066180634, "max_drawdown": -0.06778007115434825, "total_return": 0.18385357634168265, "turnover": 0.9472543988344014, "n_trades": 955}
  diagonal_residual: {"cagr": 0.025773731572132474, "ann_vol": 0.030235225045222795, "sharpe": 0.8567979448897647, "sharpe_excess": 0.7517137367966602, "max_drawdown": -0.0683552688142568, "total_return": 0.19449845178458447, "turnover": 0.8303852165729676, "n_trades": 975}
BENCHMARK: monthly equal weight in the same ETF universe, net of the same costs
STRATEGY IS: {"cagr": 0.024541780309230488, "ann_vol": 0.029894703077087373, "sharpe": 0.8260125348557972, "sharpe_excess": 0.7195963361091278, "max_drawdown": -0.06775313137097405, "total_return": 0.18451503130480962, "turnover": 0.9432272350811107, "n_trades": 954}
BENCHMARK IS: {"cagr": 0.051695591705823496, "ann_vol": 0.09213134893517894, "sharpe": 0.5932288029451298, "sharpe_excess": 0.5586207777874618, "max_drawdown": -0.16460981960109855, "total_return": 0.42194537682079214, "turnover": 0.4433897927361624, "n_trades": 2520}
STRATEGY OOS: {"cagr": 0.029112945731937234, "ann_vol": 0.05240489040866793, "sharpe": 0.5738663008067545, "sharpe_excess": 0.09138317363688468, "max_drawdown": -0.14180474463494763, "total_return": 0.2219219436230635, "turnover": 1.0297403058822017, "n_trades": 914}
BENCHMARK OOS: {"cagr": 0.10594039466209249, "ann_vol": 0.13343303159456127, "sharpe": 0.8219100896133081, "sharpe_excess": 0.6323220550206854, "max_drawdown": -0.2758478837124039, "total_return": 1.0203559589948386, "turnover": 0.361536464794975, "n_trades": 2520}
STRATEGY FULL: {"cagr": 0.026824819314120063, "ann_vol": 0.04265553235787848, "sharpe": 0.6419659659968647, "sharpe_excess": 0.30854960267641907, "max_drawdown": -0.14180474463494752, "total_return": 0.4473849093027078, "turnover": 0.9864837704816563, "n_trades": 1868}
BENCHMARK FULL: {"cagr": 0.07847699917778517, "ann_vol": 0.11465403337667106, "sharpe": 0.7166120543615919, "sharpe_excess": 0.5924561493523179, "max_drawdown": -0.27584788371240376, "total_return": 1.8728358154250304, "turnover": 0.40246312876556867, "n_trades": 5040}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "939_block_diagonal_idiosyncratic_covariance", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.024541780309230488, "ann_vol": 0.029894703077087373, "sharpe": 0.8260125348557972, "sharpe_excess": 0.7195963361091278, "max_drawdown": -0.06775313137097405, "total_return": 0.18451503130480962, "turnover": 0.9432272350811107, "n_trades": 954}, "oos": {"cagr": 0.029112945731937234, "ann_vol": 0.05240489040866793, "sharpe": 0.5738663008067545, "sharpe_excess": 0.09138317363688468, "max_drawdown": -0.14180474463494763, "total_return": 0.2219219436230635, "turnover": 1.0297403058822017, "n_trades": 914}, "full": {"cagr": 0.026824819314120063, "ann_vol": 0.04265553235787848, "sharpe": 0.6419659659968647, "sharpe_excess": 0.30854960267641907, "max_drawdown": -0.14180474463494752, "total_return": 0.4473849093027078, "turnover": 0.9864837704816563, "n_trades": 1868}, "benchmark": {"cagr": 0.07847699917778517, "ann_vol": 0.11465403337667106, "sharpe": 0.7166120543615919, "sharpe_excess": 0.5924561493523179, "max_drawdown": -0.27584788371240376, "total_return": 1.8728358154250304, "turnover": 0.40246312876556867, "n_trades": 5040}}
```
