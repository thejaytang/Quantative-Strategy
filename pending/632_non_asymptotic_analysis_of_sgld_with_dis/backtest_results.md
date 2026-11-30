# backtest_results — 632_non_asymptotic_analysis_of_sgld_with_dis

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C218；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/632_non_asymptotic_analysis_of_sgld_with_dis && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:54:34 CET；耗时：21s；退出码：0
- 日志路径：/workspace/investment-system/strategies/632_non_asymptotic_analysis_of_sgld_with_dis/logs/run_20261127_185434.log
- 日志 sha256：3f1148fb328c16559636b7b67ecda8ca94774cb1f8eb5071430b9673f4080f32
- 全样本 n_trades：1920
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:51:27+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False), explicit ex-date distributions
ROBUSTNESS (IS only)
Reference half-life 20 2010-01-04..2019-12-31: {"cagr": 0.050843513926711825, "ann_vol": 0.04968345774098554, "sharpe": 1.0231223551586002, "sharpe_excess": 0.9394925697663861, "max_drawdown": -0.08643571399873118, "total_return": 0.6407356184385418, "turnover": 2.186463253000642, "n_trades": 1200}; daily ES=0.007162
Half-life 16 2010-01-04..2019-12-31: {"cagr": 0.0505452525836767, "ann_vol": 0.049770753553269154, "sharpe": 1.015710427942351, "sharpe_excess": 0.9322088387125561, "max_drawdown": -0.0879689412779755, "total_return": 0.6360920273400257, "turnover": 2.4885862731665362, "n_trades": 1200}; daily ES=0.007175
Half-life 24 2010-01-04..2019-12-31: {"cagr": 0.05105721668227359, "ann_vol": 0.0496444863261755, "sharpe": 1.0279833881684308, "sharpe_excess": 0.9443042726574004, "max_drawdown": -0.08534407512475117, "total_return": 0.6440700172806237, "turnover": 1.9653262862839498, "n_trades": 1200}; daily ES=0.007158
Unfiltered empirical losses 2010-01-04..2019-12-31: {"cagr": 0.048667769330660526, "ann_vol": 0.04958016647889706, "sharpe": 0.9833419994122816, "sharpe_excess": 0.899503588825821, "max_drawdown": -0.09542998863221297, "total_return": 0.6071322504716103, "turnover": 1.0049202207296328, "n_trades": 1200}; daily ES=0.007330
Friction x2 2010-01-04..2019-12-31: {"cagr": 0.049695298115865816, "ann_vol": 0.04969488839145806, "sharpe": 1.0008948293324933, "sharpe_excess": 0.917313722398169, "max_drawdown": -0.08734663402383691, "total_return": 0.6229239953284282, "turnover": 2.1862572051782077, "n_trades": 1200}; daily ES=0.007169
PARAM_COMBOS_TRIED: 5
EXECUTION: 1-session signal lag, first fill 2010-01-04 open, 2 bps cost plus 3 bps slippage per side
IS 2010-01-04..2019-12-31: {"cagr": 0.050843513926711825, "ann_vol": 0.04968345774098554, "sharpe": 1.0231223551586002, "sharpe_excess": 0.9394925697663861, "max_drawdown": -0.08643571399873118, "total_return": 0.6407356184385418, "turnover": 2.186463253000642, "n_trades": 1200}; daily ES=0.007162
OOS 2020-01-02..2025-12-31: {"cagr": 0.01218487123174583, "ann_vol": 0.07303197934030717, "sharpe": 0.20236266045707904, "sharpe_excess": -0.1556692521997857, "max_drawdown": -0.17524382807595063, "total_return": 0.07516609625382342, "turnover": 2.8963657199946207, "n_trades": 720}; daily ES=0.011085
FULL 2010-01-04..2025-12-31: {"cagr": 0.03618610914486209, "ann_vol": 0.05951758537596413, "sharpe": 0.6270621385912145, "sharpe_excess": 0.4188778116767271, "max_drawdown": -0.1752438280759524, "total_return": 0.7640633098611544, "turnover": 2.45250026100932, "n_trades": 1920}; daily ES=0.008893
BENCHMARK equal weight 2010-01-04..2025-12-31: {"cagr": 0.05958566470656579, "ann_vol": 0.08619977967738782, "sharpe": 0.7146932443209919, "sharpe_excess": 0.5705774790179047, "max_drawdown": -0.19864250985090237, "total_return": 1.5198762533357622, "turnover": 0.3538254865409377, "n_trades": 1920}; daily ES=0.012730
RESULTS_JSON: {"strategy": "632_ non_asymptotic_analysis_of_sgld_with_dis", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.050843513926711825, "ann_vol": 0.04968345774098554, "sharpe": 1.0231223551586002, "sharpe_excess": 0.9394925697663861, "max_drawdown": -0.08643571399873118, "total_return": 0.6407356184385418, "turnover": 2.186463253000642, "n_trades": 1200}, "oos": {"cagr": 0.01218487123174583, "ann_vol": 0.07303197934030717, "sharpe": 0.20236266045707904, "sharpe_excess": -0.1556692521997857, "max_drawdown": -0.17524382807595063, "total_return": 0.07516609625382342, "turnover": 2.8963657199946207, "n_trades": 720}, "full": {"cagr": 0.03618610914486209, "ann_vol": 0.05951758537596413, "sharpe": 0.6270621385912145, "sharpe_excess": 0.4188778116767271, "max_drawdown": -0.1752438280759524, "total_return": 0.7640633098611544, "turnover": 2.45250026100932, "n_trades": 1920}, "benchmark": {"cagr": 0.05958566470656579, "ann_vol": 0.08619977967738782, "sharpe": 0.7146932443209919, "sharpe_excess": 0.5705774790179047, "max_drawdown": -0.19864250985090237, "total_return": 1.5198762533357622, "turnover": 0.3538254865409377, "n_trades": 1920}}
```
