# backtest_results — 627_convergence_rates_of_turnpike_theorems_f

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C214；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/627_convergence_rates_of_turnpike_theorems_f && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:46:58 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/627_convergence_rates_of_turnpike_theorems_f/logs/run_20261127_184658.log
- 日志 sha256：7bdaf688d6509f70141f14d5a7afa47efc827c5fe1824dd181c5629cc0afe877
- 全样本 n_trades：508
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:43:46+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted OHLC; ex-date cash distributions
ROBUSTNESS: in-sample only, one-at-a-time changes to the fixed defaults
  lookback_210: {"cagr": 0.06357701659494075, "ann_vol": 0.08337030013800642, "sharpe": 0.7811635893866572, "sharpe_excess": 0.7747718108720956, "max_drawdown": -0.11608447126069044, "total_return": 0.6361867559847114, "turnover": 9.399892545964303, "n_trades": 274}
  lookback_294: {"cagr": 0.0932757263288937, "ann_vol": 0.07866827521910034, "sharpe": 1.1731540782422716, "sharpe_excess": 1.166402906326701, "max_drawdown": -0.09535467445088752, "total_return": 1.0388091673565216, "turnover": 7.3965334310267306, "n_trades": 260}
  horizon_189: {"cagr": 0.08457672098794577, "ann_vol": 0.07964733832394479, "sharpe": 1.0593837867205944, "sharpe_excess": 1.0526511208887936, "max_drawdown": -0.0953530344094139, "total_return": 0.9127687326024989, "turnover": 7.839137508907259, "n_trades": 265}
  horizon_315: {"cagr": 0.08450501644044506, "ann_vol": 0.0796862093155538, "sharpe": 1.058074176247822, "sharpe_excess": 1.0512909999695188, "max_drawdown": -0.09535308416370125, "total_return": 0.9117588013825577, "turnover": 7.888815502732221, "n_trades": 265}
  myopic_only: {"cagr": 0.08000603312157906, "ann_vol": 0.07874647722026559, "sharpe": 1.0169270300076212, "sharpe_excess": 1.0105109925840408, "max_drawdown": -0.10775043748462054, "total_return": 0.8493176798952249, "turnover": 8.237694032171495, "n_trades": 279}
  costs_x2: {"cagr": 0.07647628872232137, "ann_vol": 0.07976740305666022, "sharpe": 0.9638979634046901, "sharpe_excess": 0.9573094607471085, "max_drawdown": -0.0976747169365132, "total_return": 0.8015849274726932, "turnover": 7.966432693240232, "n_trades": 267}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.08331124909523391, "ann_vol": 0.07968597839522686, "sharpe": 1.044252748415655, "sharpe_excess": 1.0375654498541762, "max_drawdown": -0.09535307317126984, "total_return": 0.895013437296563, "turnover": 7.972074993820373, "n_trades": 267}
BENCHMARK IS: {"cagr": 0.10187941619032514, "ann_vol": 0.0779193140561613, "sharpe": 1.2843007481861268, "sharpe_excess": 1.2756006838239042, "max_drawdown": -0.08303728454093173, "total_return": 1.1705558541725631, "turnover": 0.32262300238833036, "n_trades": 192}
OOS: {"cagr": 0.03185596663397061, "ann_vol": 0.09814855388858065, "sharpe": 0.36858781317298245, "sharpe_excess": 0.12120410504650886, "max_drawdown": -0.28754720884467055, "total_return": 0.2843471267439832, "turnover": 6.669666862054245, "n_trades": 241}
BENCHMARK OOS: {"cagr": 0.09250373822048719, "ann_vol": 0.11473018690537838, "sharpe": 0.8286784243957399, "sharpe_excess": 0.6168933540803091, "max_drawdown": -0.21193709253427007, "total_return": 1.0259144104318878, "turnover": 0.23388171353930728, "n_trades": 192}
FULL: {"cagr": 0.05728341167638984, "ann_vol": 0.08939177634194552, "sharpe": 0.6679140150478446, "sharpe_excess": 0.5293552403451532, "max_drawdown": -0.287547208844671, "total_return": 1.4338550633330613, "turnover": 7.321194588009815, "n_trades": 508}
BENCHMARK FULL: {"cagr": 0.09718389251097559, "ann_vol": 0.09804636201951658, "sharpe": 0.9951860713385318, "sharpe_excess": 0.8682496422213849, "max_drawdown": -0.21193709253427073, "total_return": 3.3973603836154345, "turnover": 0.278274410968006, "n_trades": 384}
RESULTS_JSON: {"strategy": "627_convergence_rates_of_turnpike_theorems_f", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.08331124909523391, "ann_vol": 0.07968597839522686, "sharpe": 1.044252748415655, "sharpe_excess": 1.0375654498541762, "max_drawdown": -0.09535307317126984, "total_return": 0.895013437296563, "turnover": 7.972074993820373, "n_trades": 267}, "oos": {"cagr": 0.03185596663397061, "ann_vol": 0.09814855388858065, "sharpe": 0.36858781317298245, "sharpe_excess": 0.12120410504650886, "max_drawdown": -0.28754720884467055, "total_return": 0.2843471267439832, "turnover": 6.669666862054245, "n_trades": 241}, "full": {"cagr": 0.05728341167638984, "ann_vol": 0.08939177634194552, "sharpe": 0.6679140150478446, "sharpe_excess": 0.5293552403451532, "max_drawdown": -0.287547208844671, "total_return": 1.4338550633330613, "turnover": 7.321194588009815, "n_trades": 508}, "benchmark": {"name": "60% SPY / 40% IEF", "is": {"cagr": 0.10187941619032514, "ann_vol": 0.0779193140561613, "sharpe": 1.2843007481861268, "sharpe_excess": 1.2756006838239042, "max_drawdown": -0.08303728454093173, "total_return": 1.1705558541725631, "turnover": 0.32262300238833036, "n_trades": 192}, "oos": {"cagr": 0.09250373822048719, "ann_vol": 0.11473018690537838, "sharpe": 0.8286784243957399, "sharpe_excess": 0.6168933540803091, "max_drawdown": -0.21193709253427007, "total_return": 1.0259144104318878, "turnover": 0.23388171353930728, "n_trades": 192}, "full": {"cagr": 0.09718389251097559, "ann_vol": 0.09804636201951658, "sharpe": 0.9951860713385318, "sharpe_excess": 0.8682496422213849, "max_drawdown": -0.21193709253427073, "total_return": 3.3973603836154345, "turnover": 0.278274410968006, "n_trades": 384}}}
```
