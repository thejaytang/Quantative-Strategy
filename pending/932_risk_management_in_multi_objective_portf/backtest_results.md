# backtest_results — 932_risk_management_in_multi_objective_portf

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C363；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/932_risk_management_in_multi_objective_portf && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 13:13:01 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/932_risk_management_in_multi_objective_portf/logs/run_20261128_131301.log
- 日志 sha256：c46b77a9519f8ff8f2cd8323837a437c1facc0cf7357995a2d9abe7a6a096bde
- 全样本 n_trades：815
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T12:11:44+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date distributions
ROBUSTNESS (IS only)
  lookback_189: {"cagr": 0.09644369543750764, "ann_vol": 0.14542070698236279, "sharpe": 0.7061438599686894, "sharpe_excess": 0.6407026745558349, "max_drawdown": -0.23374054616261009, "total_return": 2.7932238585670093, "turnover": 6.522784788165317, "n_trades": 720}
  lookback_315: {"cagr": 0.10087313528129105, "ann_vol": 0.1495002181954761, "sharpe": 0.7178893715675718, "sharpe_excess": 0.6543386021753673, "max_drawdown": -0.23777418440270925, "total_return": 3.0212618011814385, "turnover": 4.710256884083789, "n_trades": 733}
  regret_penalty_2_5: {"cagr": 0.09544445457711004, "ann_vol": 0.1422584686741004, "sharpe": 0.7121907378066618, "sharpe_excess": 0.6453842906876518, "max_drawdown": -0.19404871917436073, "total_return": 2.7434730787717214, "turnover": 5.974853445388879, "n_trades": 740}
  regret_penalty_5_0: {"cagr": 0.09324251728780308, "ann_vol": 0.14081779444253803, "sharpe": 0.7037311587351635, "sharpe_excess": 0.636289414032289, "max_drawdown": -0.19404871917435496, "total_return": 2.635978117708318, "turnover": 5.9049432070153225, "n_trades": 776}
  double_friction: {"cagr": 0.08881004962070826, "ann_vol": 0.141524820678723, "sharpe": 0.6722087130436527, "sharpe_excess": 0.6050978138323174, "max_drawdown": -0.19509687573094636, "total_return": 2.428250699922374, "turnover": 5.880277187420176, "n_trades": 745}
PARAM_COMBOS_TRIED: 6
IS ends 2024-07-31, OOS starts 2024-08-01
IS: {"cagr": 0.09523675445202917, "ann_vol": 0.14158749236340398, "sharpe": 0.7135525670709366, "sharpe_excess": 0.6464538470599681, "max_drawdown": -0.19404871917435695, "total_return": 2.733208538254043, "turnover": 5.8822641400272, "n_trades": 745}
OOS: {"cagr": 0.19485798911970864, "ann_vol": 0.1324654698022421, "sharpe": 1.4105461900097345, "sharpe_excess": 1.0831201707630622, "max_drawdown": -0.08796679273368813, "total_return": 0.2859515391607792, "turnover": 6.144552193901753, "n_trades": 70}
FULL: {"cagr": 0.10374499132405046, "ann_vol": 0.14079322684726767, "sharpe": 0.7717589559801226, "sharpe_excess": 0.6829365592363967, "max_drawdown": -0.19404871917435695, "total_return": 3.800725265775945, "turnover": 5.905578633704937, "n_trades": 815}
BENCHMARK (SPY): {"cagr": 0.14331062410674744, "ann_vol": 0.17210584235453052, "sharpe": 0.8646433579896526, "sharpe_excess": 0.7918546596123207, "max_drawdown": -0.3369981365621447, "total_return": 7.4022566609639, "turnover": 0.06285848982478197, "n_trades": 1}
RESULTS_JSON: {"strategy": "932_risk_management_in_multi_objective_portf", "data_range": ["2010-02-01", "2025-12-31"], "is": {"cagr": 0.09523675445202917, "ann_vol": 0.14158749236340398, "sharpe": 0.7135525670709366, "sharpe_excess": 0.6464538470599681, "max_drawdown": -0.19404871917435695, "total_return": 2.733208538254043, "turnover": 5.8822641400272, "n_trades": 745}, "oos": {"cagr": 0.19485798911970864, "ann_vol": 0.1324654698022421, "sharpe": 1.4105461900097345, "sharpe_excess": 1.0831201707630622, "max_drawdown": -0.08796679273368813, "total_return": 0.2859515391607792, "turnover": 6.144552193901753, "n_trades": 70}, "full": {"cagr": 0.10374499132405046, "ann_vol": 0.14079322684726767, "sharpe": 0.7717589559801226, "sharpe_excess": 0.6829365592363967, "max_drawdown": -0.19404871917435695, "total_return": 3.800725265775945, "turnover": 5.905578633704937, "n_trades": 815}, "benchmark": {"cagr": 0.14331062410674744, "ann_vol": 0.17210584235453052, "sharpe": 0.8646433579896526, "sharpe_excess": 0.7918546596123207, "max_drawdown": -0.3369981365621447, "total_return": 7.4022566609639, "turnover": 0.06285848982478197, "n_trades": 1}}
```
