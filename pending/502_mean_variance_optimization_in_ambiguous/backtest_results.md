# backtest_results — 502_mean_variance_optimization_in_ambiguous

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C136；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/502_mean_variance_optimization_in_ambiguous && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 08:57:30 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/502_mean_variance_optimization_in_ambiguous/logs/run_20261127_085730.log
- 日志 sha256：ee57bde183c034bd62721a96f9857fb79f60b5a7f87e345365c6befd34bba2c3
- 全样本 n_trades：266
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T07:57:10.825038+00:00
SOURCE_FETCH_TIMES: yfinance=2026-11-27T07:57:08.265960+00:00 FRED=2026-11-27T07:57:10.825038+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted close total returns
ROBUSTNESS (IS ONLY)
  learning_days=45: {"cagr": 0.019910511552777788, "ann_vol": 0.1329621689639042, "sharpe": 0.21518764077930688, "sharpe_excess": 0.1975475893517685, "max_drawdown": -0.25252941345222824, "total_return": 0.19413313603774363, "turnover": 10.139850348907974, "n_trades": 169}
  learning_days=75: {"cagr": 0.0398886364832427, "ann_vol": 0.13335487322468526, "sharpe": 0.3606226737313702, "sharpe_excess": 0.34308822196961153, "max_drawdown": -0.2497203523879724, "total_return": 0.4219026544024538, "turnover": 7.674930155346241, "n_trades": 160}
  risk_aversion=1.5: {"cagr": 0.0503413977259064, "ann_vol": 0.13629586092046148, "sharpe": 0.42926592470926767, "sharpe_excess": 0.41204326709795447, "max_drawdown": -0.2353693163101802, "total_return": 0.5558214200557516, "turnover": 7.513799072511334, "n_trades": 147}
  risk_aversion=2.5: {"cagr": 0.048327369865934555, "ann_vol": 0.1313476533688605, "sharpe": 0.42576049973579033, "sharpe_excess": 0.407887291525764, "max_drawdown": -0.2239401277408939, "total_return": 0.5291788816363192, "turnover": 7.645096671507968, "n_trades": 164}
  ambiguity_aversion=4.0: {"cagr": 0.048791287473765266, "ann_vol": 0.13506440914339293, "sharpe": 0.4209899184343309, "sharpe_excess": 0.4036101977002993, "max_drawdown": -0.23339409814535905, "total_return": 0.5352795933898378, "turnover": 7.570471050864626, "n_trades": 152}
  ambiguity_aversion=8.0: {"cagr": 0.04787543794104798, "ann_vol": 0.132656896140905, "sharpe": 0.41960444481589043, "sharpe_excess": 0.4019067549690897, "max_drawdown": -0.2275999770615732, "total_return": 0.5232565169660821, "turnover": 7.597664213613164, "n_trades": 165}
  cost_bps=4.0, slippage_bps=6.0: {"cagr": 0.04410824587147122, "ann_vol": 0.13392631127377358, "sharpe": 0.38994860941842985, "sharpe_excess": 0.3724227366412108, "max_drawdown": -0.2404111008774381, "total_return": 0.47467697713715507, "turnover": 7.55791257281129, "n_trades": 154}
IS: {"cagr": 0.048057514640000853, "ann_vol": 0.13389900057314766, "sharpe": 0.41824776689013327, "sharpe_excess": 0.40071643764615134, "max_drawdown": -0.23101824303934182, "total_return": 0.525640093355336, "turnover": 7.5604976483596715, "n_trades": 154}
BENCHMARK_IS (SPY): {"cagr": 0.11400372535804593, "ann_vol": 0.1491130817770952, "sharpe": 0.8000977169512804, "sharpe_excess": 0.7836274382484624, "max_drawdown": -0.19348889035096983, "total_return": 1.6420905418816965, "turnover": 0.11125179459740095, "n_trades": 1}
OOS: {"cagr": 0.07323996311371195, "ann_vol": 0.15326763422502243, "sharpe": 0.5390448048659143, "sharpe_excess": 0.3740632836356421, "max_drawdown": -0.26022463986579103, "total_return": 0.6402077534723187, "turnover": 8.585277678573176, "n_trades": 112}
BENCHMARK_OOS (SPY): {"cagr": 0.17179610488780406, "ann_vol": 0.19775764179874988, "sharpe": 0.9029496820132282, "sharpe_excess": 0.7749494733445031, "max_drawdown": -0.3371727370591736, "total_return": 2.0339713615618122, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.05900237627919558, "ann_vol": 0.14267829113041425, "sharpe": 0.47410005153144497, "sharpe_excess": 0.3873351800228213, "max_drawdown": -0.2602246398657917, "total_return": 1.5023667101296554, "turnover": 8.008711578075319, "n_trades": 266}
BENCHMARK_FULL (SPY): {"cagr": 0.13893109016354477, "ann_vol": 0.17207631736210435, "sharpe": 0.8439510834842338, "sharpe_excess": 0.771651305715056, "max_drawdown": -0.3371727370591735, "total_return": 7.0160270387223775, "turnover": 0.06259295799416395, "n_trades": 1}
PARAM_COMBOS_TRIED: 8
RESULTS_JSON: {"strategy": "502_ mean_variance_optimization_in_ambiguous", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.048057514640000853, "ann_vol": 0.13389900057314766, "sharpe": 0.41824776689013327, "sharpe_excess": 0.40071643764615134, "max_drawdown": -0.23101824303934182, "total_return": 0.525640093355336, "turnover": 7.5604976483596715, "n_trades": 154}, "oos": {"cagr": 0.07323996311371195, "ann_vol": 0.15326763422502243, "sharpe": 0.5390448048659143, "sharpe_excess": 0.3740632836356421, "max_drawdown": -0.26022463986579103, "total_return": 0.6402077534723187, "turnover": 8.585277678573176, "n_trades": 112}, "full": {"cagr": 0.05900237627919558, "ann_vol": 0.14267829113041425, "sharpe": 0.47410005153144497, "sharpe_excess": 0.3873351800228213, "max_drawdown": -0.2602246398657917, "total_return": 1.5023667101296554, "turnover": 8.008711578075319, "n_trades": 266}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.11400372535804593, "ann_vol": 0.1491130817770952, "sharpe": 0.8000977169512804, "sharpe_excess": 0.7836274382484624, "max_drawdown": -0.19348889035096983, "total_return": 1.6420905418816965, "turnover": 0.11125179459740095, "n_trades": 1}, "oos": {"cagr": 0.17179610488780406, "ann_vol": 0.19775764179874988, "sharpe": 0.9029496820132282, "sharpe_excess": 0.7749494733445031, "max_drawdown": -0.3371727370591736, "total_return": 2.0339713615618122, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13893109016354477, "ann_vol": 0.17207631736210435, "sharpe": 0.8439510834842338, "sharpe_excess": 0.771651305715056, "max_drawdown": -0.3371727370591735, "total_return": 7.0160270387223775, "turnover": 0.06259295799416395, "n_trades": 1}}}
```
