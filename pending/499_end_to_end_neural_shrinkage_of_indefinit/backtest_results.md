# backtest_results — 499_end_to_end_neural_shrinkage_of_indefinit

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C131；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/499_end_to_end_neural_shrinkage_of_indefinit && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 08:58:34 CET；耗时：11s；退出码：0
- 日志路径：/workspace/investment-system/strategies/499_end_to_end_neural_shrinkage_of_indefinit/logs/run_20261127_085834.log
- 日志 sha256：21f474d930784371c174f1f66db35d24263603e07fa2e07fedf0f48561e7e4e5
- 全样本 n_trades：8792
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T07:57:43+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and dividend-adjusted close
BENCHMARK: equal weight on the same eligible stocks; excess Sharpe proxy: BIL
ROBUSTNESS (IS only; fixed official config)
  lookback_1000: {"cagr": 0.1474833424868418, "ann_vol": 0.15681991504508594, "sharpe": 0.9558901339914536, "sharpe_excess": 0.9166039501076505, "max_drawdown": -0.19113223695338022, "total_return": 1.6166796135698278, "turnover": 2.1171933967090135, "n_trades": 4862}
  lookback_1400: {"cagr": 0.11803130464033229, "ann_vol": 0.16307636153108968, "sharpe": 0.765844045860884, "sharpe_excess": 0.7280826941608365, "max_drawdown": -0.2534386509349401, "total_return": 1.1816907577934126, "turnover": 2.013535622997451, "n_trades": 4933}
  shrinkage_0.025: {"cagr": 0.13039008094231752, "ann_vol": 0.16159389145018585, "sharpe": 0.839440726820777, "sharpe_excess": 0.801289615978421, "max_drawdown": -0.25017695155061637, "total_return": 1.3560034314097846, "turnover": 2.1002417575460735, "n_trades": 4761}
  shrinkage_0.1: {"cagr": 0.13321973065940917, "ann_vol": 0.16091151474637913, "sharpe": 0.8578642624895846, "sharpe_excess": 0.8195383036267082, "max_drawdown": -0.24363242447685207, "total_return": 1.3975508550119127, "turnover": 2.0434523071591717, "n_trades": 5019}
  higher_slippage: {"cagr": 0.12775732696974762, "ann_vol": 0.16136604086722267, "sharpe": 0.8259427829435504, "sharpe_excess": 0.787747541098279, "max_drawdown": -0.24923632028132148, "total_return": 1.317902647672788, "turnover": 2.0826039110436776, "n_trades": 4844}
STRATEGY IS: {"cagr": 0.13128657600148053, "ann_vol": 0.16137059081959365, "sharpe": 0.8452949726541256, "sharpe_excess": 0.8070866127863219, "max_drawdown": -0.24805972366554652, "total_return": 1.3690992578319383, "turnover": 2.0828308133356717, "n_trades": 4844}
STRATEGY OOS: {"cagr": 0.08703451191769385, "ann_vol": 0.21033434185174132, "sharpe": 0.5019508239259105, "sharpe_excess": 0.37762825431117786, "max_drawdown": -0.27211400867585467, "total_return": 0.6477248992902205, "turnover": 2.3243361985707285, "n_trades": 3948}
STRATEGY FULL: {"cagr": 0.1106597084457055, "ann_vol": 0.1855360349793016, "sharpe": 0.6585724866018147, "sharpe_excess": 0.5757601097356498, "max_drawdown": -0.27211400867585467, "total_return": 2.903623836019652, "turnover": 2.194203939003704, "n_trades": 8792}
EQUAL_WEIGHT IS: {"cagr": 0.17070047563116764, "ann_vol": 0.17120029378897478, "sharpe": 1.0064830952161192, "sharpe_excess": 0.9704144255400861, "max_drawdown": -0.1986801236452329, "total_return": 2.0100751819406177, "turnover": 1.5829878840077876, "n_trades": 9535}
EQUAL_WEIGHT OOS: {"cagr": 0.12641776306745545, "ann_vol": 0.2701581720559852, "sharpe": 0.5761140172660885, "sharpe_excess": 0.4791955410727801, "max_drawdown": -0.3836826089561678, "total_return": 1.0388079386949864, "turnover": 1.723732440978958, "n_trades": 9391}
EQUAL_WEIGHT FULL: {"cagr": 0.15006671474047528, "ann_vol": 0.22234054322795932, "sharpe": 0.7404111508360778, "sharpe_excess": 0.6711980158121488, "max_drawdown": -0.3836826089561679, "total_return": 5.136965177009264, "turnover": 1.6478939365804253, "n_trades": 18926}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "499_ end_to_end_neural_shrinkage_of_indefinit", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.13128657600148053, "ann_vol": 0.16137059081959365, "sharpe": 0.8452949726541256, "sharpe_excess": 0.8070866127863219, "max_drawdown": -0.24805972366554652, "total_return": 1.3690992578319383, "turnover": 2.0828308133356717, "n_trades": 4844}, "oos": {"cagr": 0.08703451191769385, "ann_vol": 0.21033434185174132, "sharpe": 0.5019508239259105, "sharpe_excess": 0.37762825431117786, "max_drawdown": -0.27211400867585467, "total_return": 0.6477248992902205, "turnover": 2.3243361985707285, "n_trades": 3948}, "full": {"cagr": 0.1106597084457055, "ann_vol": 0.1855360349793016, "sharpe": 0.6585724866018147, "sharpe_excess": 0.5757601097356498, "max_drawdown": -0.27211400867585467, "total_return": 2.903623836019652, "turnover": 2.194203939003704, "n_trades": 8792}, "benchmark": {"name": "equal_weight_same_eligible_stocks", "is": {"cagr": 0.17070047563116764, "ann_vol": 0.17120029378897478, "sharpe": 1.0064830952161192, "sharpe_excess": 0.9704144255400861, "max_drawdown": -0.1986801236452329, "total_return": 2.0100751819406177, "turnover": 1.5829878840077876, "n_trades": 9535}, "oos": {"cagr": 0.12641776306745545, "ann_vol": 0.2701581720559852, "sharpe": 0.5761140172660885, "sharpe_excess": 0.4791955410727801, "max_drawdown": -0.3836826089561678, "total_return": 1.0388079386949864, "turnover": 1.723732440978958, "n_trades": 9391}, "full": {"cagr": 0.15006671474047528, "ann_vol": 0.22234054322795932, "sharpe": 0.7404111508360778, "sharpe_excess": 0.6711980158121488, "max_drawdown": -0.3836826089561679, "total_return": 5.136965177009264, "turnover": 1.6478939365804253, "n_trades": 18926}}}
```
