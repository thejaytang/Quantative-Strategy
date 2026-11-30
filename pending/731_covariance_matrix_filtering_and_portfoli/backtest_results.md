# backtest_results — 731_covariance_matrix_filtering_and_portfoli

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C285；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/731_covariance_matrix_filtering_and_portfoli && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:27:16 CET；耗时：12s；退出码：0
- 日志路径：/workspace/investment-system/strategies/731_covariance_matrix_filtering_and_portfoli/logs/run_20261127_192716.log
- 日志 sha256：762c02ec76233e021b43f2613f81abe235f390573328114a0ac29c72b5380bbf
- 全样本 n_trades：921
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/731_covariance_matrix_filtering_and_portfoli/strategy.py:82: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(source, header=[0, 1], index_col=0, float_precision="round_trip")
DATA_FETCHED_AT: 2026-11-27T18:25:21+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return Open and Close
CALIBRATION_RANGE: 2009-12-30 to 2015-12-31
AO_CALIBRATION_PAIRS: 63
ROBUSTNESS: in-sample only
  AO_LOOKBACK_200: {"cagr": 0.037195670444056805, "ann_vol": 0.06500006678149374, "sharpe": 0.5944262041550302, "sharpe_excess": 0.38125794240961436, "max_drawdown": -0.18497342359512992, "total_return": 0.3385475539447078, "turnover": 0.8574981764272372, "n_trades": 766}
  AO_LOOKBACK_280: {"cagr": 0.03804605592463206, "ann_vol": 0.06508924974172862, "sharpe": 0.6062883101330321, "sharpe_excess": 0.3933646454392831, "max_drawdown": -0.18268338598722278, "total_return": 0.34733494726070235, "turnover": 0.753826534095809, "n_trades": 769}
  OVERLAPPING_LEDOIT_WOLF: {"cagr": 0.036836323257696035, "ann_vol": 0.06515182573210383, "sharpe": 0.5878688907068269, "sharpe_excess": 0.375182166092948, "max_drawdown": -0.18335800119909385, "total_return": 0.33484936238594054, "turnover": 0.7848647436454527, "n_trades": 782}
  COSTS_AND_SLIPPAGE_X2: {"cagr": 0.036159114988715046, "ann_vol": 0.0651695220085776, "sharpe": 0.5777030231658297, "sharpe_excess": 0.3650792798368677, "max_drawdown": -0.18539379363810704, "total_return": 0.32790421687423366, "turnover": 0.8006149324792657, "n_trades": 771}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.036740562730976256, "ann_vol": 0.06516614798228051, "sharpe": 0.5863394026575898, "sharpe_excess": 0.3737001048530664, "max_drawdown": -0.18503228228560176, "total_return": 0.33386536045465376, "turnover": 0.8009969219452977, "n_trades": 771}
OOS: {"cagr": 0.07208549948826959, "ann_vol": 0.05456154950384376, "sharpe": 1.3031394974916306, "sharpe_excess": 0.4630019655686281, "max_drawdown": -0.04136668897836293, "total_return": 0.1487325518888769, "turnover": 0.5078643187734212, "n_trades": 150}
FULL: {"cagr": 0.04370394244176423, "ann_vol": 0.06318622385620032, "sharpe": 0.7086573110612373, "sharpe_excess": 0.3883238222558372, "max_drawdown": -0.18503228228560176, "total_return": 0.5322545593912411, "turnover": 0.7424636813755754, "n_trades": 921}
BENCHMARK_IS: {"cagr": 0.0621111296494008, "ann_vol": 0.09874981411512532, "sharpe": 0.6598434797067301, "sharpe_excess": 0.5194511402747414, "max_drawdown": -0.21082584143217742, "total_return": 0.6178724579153321, "turnover": 0.42176332700948477, "n_trades": 1056}
BENCHMARK_OOS: {"cagr": 0.11908219353665261, "ann_vol": 0.08810738899461931, "sharpe": 1.3211647804364548, "sharpe_excess": 0.8005984552626817, "max_drawdown": -0.0813145059496293, "total_return": 0.25122720160915946, "turnover": 0.2456676070615578, "n_trades": 264}
BENCHMARK_FULL: {"cagr": 0.07325060972007202, "ann_vol": 0.09671015835375919, "sharpe": 0.7795675949285991, "sharpe_excess": 0.5701966205162801, "max_drawdown": -0.21082584143217742, "total_return": 1.0243260280779363, "turnover": 0.3866002198440674, "n_trades": 1320}
RESULTS_JSON: {"strategy": "731_covariance_matrix_filtering_and_portfoli", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.036740562730976256, "ann_vol": 0.06516614798228051, "sharpe": 0.5863394026575898, "sharpe_excess": 0.3737001048530664, "max_drawdown": -0.18503228228560176, "total_return": 0.33386536045465376, "turnover": 0.8009969219452977, "n_trades": 771}, "oos": {"cagr": 0.07208549948826959, "ann_vol": 0.05456154950384376, "sharpe": 1.3031394974916306, "sharpe_excess": 0.4630019655686281, "max_drawdown": -0.04136668897836293, "total_return": 0.1487325518888769, "turnover": 0.5078643187734212, "n_trades": 150}, "full": {"cagr": 0.04370394244176423, "ann_vol": 0.06318622385620032, "sharpe": 0.7086573110612373, "sharpe_excess": 0.3883238222558372, "max_drawdown": -0.18503228228560176, "total_return": 0.5322545593912411, "turnover": 0.7424636813755754, "n_trades": 921}, "benchmark": {"cagr": 0.07325060972007202, "ann_vol": 0.09671015835375919, "sharpe": 0.7795675949285991, "sharpe_excess": 0.5701966205162801, "max_drawdown": -0.21082584143217742, "total_return": 1.0243260280779363, "turnover": 0.3866002198440674, "n_trades": 1320}}
```
