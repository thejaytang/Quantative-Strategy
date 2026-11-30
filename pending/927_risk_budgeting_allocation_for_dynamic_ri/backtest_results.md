# backtest_results — 927_risk_budgeting_allocation_for_dynamic_ri

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C356；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/927_risk_budgeting_allocation_for_dynamic_ri && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:18:00 CET；耗时：12s；退出码：0
- 日志路径：/workspace/investment-system/strategies/927_risk_budgeting_allocation_for_dynamic_ri/logs/run_20261128_061800.log
- 日志 sha256：6c2df046f36f5cad9a99d79d819f4c1f382f0a6944e3683fb85f36ced007b372
- 全样本 n_trades：960
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:14:10+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; cash distributions explicit; causal close-to-close total returns for signals and BIL
ROBUSTNESS: IS only
  {"es_weight": 0.4} {"cagr": 0.07356824339655521, "ann_vol": 0.06934616371850122, "sharpe": 1.0584871301320928, "sharpe_excess": 0.9975148349564077, "max_drawdown": -0.0775846203117877, "total_return": 1.0314549903147046, "turnover": 0.8841722711612171, "n_trades": 600}
  {"es_weight": 0.6} {"cagr": 0.07365604397350145, "ann_vol": 0.06941456250102601, "sharpe": 1.0586907580451237, "sharpe_excess": 0.9977669997250269, "max_drawdown": -0.07763484294212075, "total_return": 1.0331143654168664, "turnover": 0.896152329157731, "n_trades": 600}
  {"lookback_sessions": 231} {"cagr": 0.0742742445371769, "ann_vol": 0.06932581220246412, "sharpe": 1.0682678772044516, "sharpe_excess": 1.0072778151925874, "max_drawdown": -0.07824264043359586, "total_return": 1.0448325326974044, "turnover": 1.0347145872850432, "n_trades": 600}
  {"lookback_sessions": 273} {"cagr": 0.07243649154735299, "ann_vol": 0.06973797224019482, "sharpe": 1.0378025555356702, "sharpe_excess": 0.977178940025824, "max_drawdown": -0.0766654750937289, "total_return": 1.0101744255524308, "turnover": 0.8083509924714711, "n_trades": 600}
  {"stages": 1} {"cagr": 0.06939949331518247, "ann_vol": 0.05988284754335374, "sharpe": 1.1505618749036222, "sharpe_excess": 1.0800798546099029, "max_drawdown": -0.07398263326376542, "total_return": 0.9540568771696454, "turnover": 0.9595318999740855, "n_trades": 600}
  {"cost_bps": 10.0, "slippage_bps": 10.0} {"cagr": 0.07257004117651511, "ann_vol": 0.06938857003180728, "sharpe": 1.0444727130250142, "sharpe_excess": 0.9835648495086473, "max_drawdown": -0.07773307827917408, "total_return": 1.0126751042609756, "turnover": 0.8849081397992243, "n_trades": 600}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.07351816688458368, "ann_vol": 0.06938735748384106, "sharpe": 1.0572273050423486, "sharpe_excess": 0.9962883042571923, "max_drawdown": -0.07760140218617295, "total_return": 1.0305091219115177, "turnover": 0.8850384606572247, "n_trades": 600}
OOS: {"cagr": 0.077217518044155, "ann_vol": 0.10796954426905407, "sharpe": 0.7430689168347862, "sharpe_excess": 0.5009765349904853, "max_drawdown": -0.21209911323197206, "total_return": 0.5606578172723611, "turnover": 0.7209019096858551, "n_trades": 360}
FULL: {"cagr": 0.074903013520764, "ann_vol": 0.08588797894223221, "sharpe": 0.8840931960834797, "sharpe_excess": 0.7395702004496625, "max_drawdown": -0.21209911323197017, "total_return": 2.168929934154099, "turnover": 0.8235280434442959, "n_trades": 960}
BENCHMARK: {"cagr": 0.08519748572429164, "ann_vol": 0.10877399833403509, "sharpe": 0.8062825453740392, "sharpe_excess": 0.6920245108759012, "max_drawdown": -0.22246665340586258, "total_return": 2.6898881287713423, "turnover": 0.3478475980008228, "n_trades": 960}
RESULTS_JSON: {"strategy": "927_risk_budgeting_allocation_for_dynamic_ri", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.07351816688458368, "ann_vol": 0.06938735748384106, "sharpe": 1.0572273050423486, "sharpe_excess": 0.9962883042571923, "max_drawdown": -0.07760140218617295, "total_return": 1.0305091219115177, "turnover": 0.8850384606572247, "n_trades": 600}, "oos": {"cagr": 0.077217518044155, "ann_vol": 0.10796954426905407, "sharpe": 0.7430689168347862, "sharpe_excess": 0.5009765349904853, "max_drawdown": -0.21209911323197206, "total_return": 0.5606578172723611, "turnover": 0.7209019096858551, "n_trades": 360}, "full": {"cagr": 0.074903013520764, "ann_vol": 0.08588797894223221, "sharpe": 0.8840931960834797, "sharpe_excess": 0.7395702004496625, "max_drawdown": -0.21209911323197017, "total_return": 2.168929934154099, "turnover": 0.8235280434442959, "n_trades": 960}, "benchmark": {"cagr": 0.08519748572429164, "ann_vol": 0.10877399833403509, "sharpe": 0.8062825453740392, "sharpe_excess": 0.6920245108759012, "max_drawdown": -0.22246665340586258, "total_return": 2.6898881287713423, "turnover": 0.3478475980008228, "n_trades": 960}}
```
