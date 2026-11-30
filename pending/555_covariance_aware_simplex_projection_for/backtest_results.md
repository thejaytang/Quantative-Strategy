# backtest_results — 555_covariance_aware_simplex_projection_for

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C172；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/555_covariance_aware_simplex_projection_for && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:14:00 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/555_covariance_aware_simplex_projection_for/logs/run_20261127_101400.log
- 日志 sha256：a947a34d30b0bdd7e74bd4c196541ab8999bbfacf5138bc781bf5f888eb79eb6
- 全样本 n_trades：946
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:11:07+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return adjusted close
SHARPE_EXCESS_PROXY: BIL daily adjusted-close return
IS: {"cagr": 0.05536910838139697, "ann_vol": 0.17585139513901946, "sharpe": 0.39457122431272784, "sharpe_excess": 0.3015332159804177, "max_drawdown": -0.26422267620838247, "total_return": 0.24002877261074573, "turnover": 6.194303407015062, "n_trades": 772}
OOS: {"cagr": 0.26645917246716677, "ann_vol": 0.09268247890946439, "sharpe": 2.596107487345425, "sharpe_excess": 2.054137450994872, "max_drawdown": -0.0472822479763686, "total_return": 0.2417721848615555, "turnover": 1.2481885229481073, "n_trades": 174}
FULL: {"cagr": 0.09192269225113447, "ann_vol": 0.16358617142212978, "sharpe": 0.619620455500276, "sharpe_excess": 0.48030497358505414, "max_drawdown": -0.26422267620838247, "total_return": 0.53983323825604, "turnover": 7.442491929963171, "n_trades": 946}
BENCHMARK SPY IS: {"cagr": 0.11707131262518478, "ann_vol": 0.22616035504609516, "sharpe": 0.6032309029205097, "sharpe_excess": 0.5308961137950428, "max_drawdown": -0.3371726378600284, "total_return": 0.5557578504115523, "turnover": 1.0, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.3086635740460739, "ann_vol": 0.12391546627734508, "sharpe": 2.2337998571154913, "sharpe_excess": 1.823232999362992, "max_drawdown": -0.08405617321056469, "total_return": 0.27965337481484, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.15058545812264845, "ann_vol": 0.21085163761112174, "sharpe": 0.7713524220199514, "sharpe_excess": 0.6632245254168484, "max_drawdown": -0.3371726378600284, "total_return": 0.9908307836738235, "turnover": 1.0, "n_trades": 1}
ROBUSTNESS (IS only, official specification fixed)
  default: {"cagr": 0.05536910838139697, "ann_vol": 0.17585139513901946, "sharpe": 0.39457122431272784, "sharpe_excess": 0.3015332159804177, "max_drawdown": -0.26422267620838247, "total_return": 0.24002877261074573, "turnover": 6.194303407015062, "n_trades": 772}
  lookback_210: {"cagr": 0.07177121438712963, "ann_vol": 0.17478579742657796, "sharpe": 0.48410992211319803, "sharpe_excess": 0.3905150936924203, "max_drawdown": -0.2606295205159117, "total_return": 0.31877118380688607, "turnover": 7.3017862151689386, "n_trades": 781}
  lookback_294: {"cagr": 0.04587415838447151, "ann_vol": 0.17578772341974153, "sharpe": 0.3432894839065201, "sharpe_excess": 0.25023398149413195, "max_drawdown": -0.27230314304702086, "total_return": 0.19608799488293727, "turnover": 5.38888552482123, "n_trades": 765}
  cardinality_12: {"cagr": 0.05805011590799469, "ann_vol": 0.1747791523076315, "sharpe": 0.4104424578757969, "sharpe_excess": 0.31684895516621936, "max_drawdown": -0.2663076063899684, "total_return": 0.25265207590394323, "turnover": 6.142099965863622, "n_trades": 612}
  cardinality_18: {"cagr": 0.06653588032744961, "ann_vol": 0.17643663838346216, "sharpe": 0.453486653433619, "sharpe_excess": 0.3607416627452757, "max_drawdown": -0.26724594895701725, "total_return": 0.29324216098094613, "turnover": 6.012248004201549, "n_trades": 917}
  higher_friction: {"cagr": 0.05291390573025079, "ann_vol": 0.17588084016919753, "sharpe": 0.3812913103379273, "sharpe_excess": 0.28827380247896, "max_drawdown": -0.26434673854802915, "total_return": 0.22855251272974053, "turnover": 6.194303407015062, "n_trades": 772}
  euclidean_projection: {"cagr": 0.07704695085516788, "ann_vol": 0.17768664618805655, "sharpe": 0.5067976044153536, "sharpe_excess": 0.41465172993638655, "max_drawdown": -0.26614634734353126, "total_return": 0.34487745041782936, "turnover": 5.178373934572005, "n_trades": 772}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "555_covariance_aware_simplex_projection_for", "data_range": {"start": "2020-01-02", "end": "2024-11-29"}, "is": {"cagr": 0.05536910838139697, "ann_vol": 0.17585139513901946, "sharpe": 0.39457122431272784, "sharpe_excess": 0.3015332159804177, "max_drawdown": -0.26422267620838247, "total_return": 0.24002877261074573, "turnover": 6.194303407015062, "n_trades": 772}, "oos": {"cagr": 0.26645917246716677, "ann_vol": 0.09268247890946439, "sharpe": 2.596107487345425, "sharpe_excess": 2.054137450994872, "max_drawdown": -0.0472822479763686, "total_return": 0.2417721848615555, "turnover": 1.2481885229481073, "n_trades": 174}, "full": {"cagr": 0.09192269225113447, "ann_vol": 0.16358617142212978, "sharpe": 0.619620455500276, "sharpe_excess": 0.48030497358505414, "max_drawdown": -0.26422267620838247, "total_return": 0.53983323825604, "turnover": 7.442491929963171, "n_trades": 946}, "benchmark": {"name": "SPY", "cagr": 0.15058545812264845, "ann_vol": 0.21085163761112174, "sharpe": 0.7713524220199514, "sharpe_excess": 0.6632245254168484, "max_drawdown": -0.3371726378600284, "total_return": 0.9908307836738235, "turnover": 1.0, "n_trades": 1, "is": {"cagr": 0.11707131262518478, "ann_vol": 0.22616035504609516, "sharpe": 0.6032309029205097, "sharpe_excess": 0.5308961137950428, "max_drawdown": -0.3371726378600284, "total_return": 0.5557578504115523, "turnover": 1.0, "n_trades": 1}, "oos": {"cagr": 0.3086635740460739, "ann_vol": 0.12391546627734508, "sharpe": 2.2337998571154913, "sharpe_excess": 1.823232999362992, "max_drawdown": -0.08405617321056469, "total_return": 0.27965337481484, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.15058545812264845, "ann_vol": 0.21085163761112174, "sharpe": 0.7713524220199514, "sharpe_excess": 0.6632245254168484, "max_drawdown": -0.3371726378600284, "total_return": 0.9908307836738235, "turnover": 1.0, "n_trades": 1}}}
```
