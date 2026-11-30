# backtest_results — 746_signature_trading_a_path_dependent_exten

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C298；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/746_signature_trading_a_path_dependent_exten && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:37:46 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/746_signature_trading_a_path_dependent_exten/logs/run_20261127_193746.log
- 日志 sha256：1bc4ef0e0979adcb119495ffb75bbc259b5707a0bbbc38c107ab99c7f5f668c3
- 全样本 n_trades：357
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:35:10+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return (open and close)
ROBUSTNESS: IS only (fixed alternatives)
lookback_45: {"cagr": 0.03902754528321051, "ann_vol": 0.0602143285605892, "sharpe": 0.6659778623116771, "sharpe_excess": 0.5196597425352373, "max_drawdown": -0.10961348709702567, "total_return": 0.21060745741635367, "turnover": 4.154521630446093, "n_trades": 171}
lookback_75: {"cagr": 0.03364288247448188, "ann_vol": 0.06391665718672192, "sharpe": 0.5496915382535668, "sharpe_excess": 0.41207254557967016, "max_drawdown": -0.10112793026792644, "total_return": 0.17961025838536804, "turnover": 4.945181140572776, "n_trades": 165}
signature_order_1: {"cagr": 0.05137760189973695, "ann_vol": 0.0648889227283863, "sharpe": 0.804653708349486, "sharpe_excess": 0.6690025544298064, "max_drawdown": -0.1116354101035385, "total_return": 0.284165255785384, "turnover": 3.31074094626451, "n_trades": 168}
cost_multiplier_2: {"cagr": 0.04241413553090778, "ann_vol": 0.05807859751281576, "sharpe": 0.744335250871748, "sharpe_excess": 0.5924561457638684, "max_drawdown": -0.10262530710661955, "total_return": 0.2304338852970429, "turnover": 4.33956451463492, "n_trades": 168}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.04467225374909645, "ann_vol": 0.05804962582145437, "sharpe": 0.7819603809486352, "sharpe_excess": 0.6299822740079213, "max_drawdown": -0.10147471125363694, "total_return": 0.24379745858344481, "turnover": 4.339283854383324, "n_trades": 168}
OOS: {"cagr": 0.04517216924811973, "ann_vol": 0.09539608392599805, "sharpe": 0.5109444253017489, "sharpe_excess": 0.23665141318581806, "max_drawdown": -0.18778459587440544, "total_return": 0.30263412836688763, "turnover": 3.755584321531163, "n_trades": 189}
FULL: {"cagr": 0.04494477383368101, "ann_vol": 0.08057240923523573, "sharpe": 0.5860402612967811, "sharpe_excess": 0.3591261414323748, "max_drawdown": -0.18778459587440477, "total_return": 0.6202130183268129, "turnover": 4.021055764889089, "n_trades": 357}
BENCHMARK: monthly equal weight (SPY, TLT, GLD)
BENCHMARK_IS: {"cagr": 0.07328841604002867, "ann_vol": 0.06932646705409069, "sharpe": 1.054995236928078, "sharpe_excess": 0.9285496313805053, "max_drawdown": -0.09820203076164447, "total_return": 0.42343758533695675, "turnover": 0.4828147565143175, "n_trades": 180}
BENCHMARK_OOS: {"cagr": 0.09943707922757583, "ann_vol": 0.11102141304977518, "sharpe": 0.9095167622458055, "sharpe_excess": 0.6740382289173792, "max_drawdown": -0.23031377432136824, "total_return": 0.7634728604871486, "turnover": 0.2982936073911135, "n_trades": 216}
BENCHMARK_FULL: {"cagr": 0.0874663849344246, "ann_vol": 0.09435871374660784, "sharpe": 0.9359543825657819, "sharpe_excess": 0.7425950407924706, "max_drawdown": -0.23031377432136757, "total_return": 1.5101935503390695, "turnover": 0.3822153736951593, "n_trades": 396}
RESULTS_JSON: {"strategy": "746_signature_trading_a_path_dependent_exten", "data_range": {"start": "2015-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.04467225374909645, "ann_vol": 0.05804962582145437, "sharpe": 0.7819603809486352, "sharpe_excess": 0.6299822740079213, "max_drawdown": -0.10147471125363694, "total_return": 0.24379745858344481, "turnover": 4.339283854383324, "n_trades": 168}, "oos": {"cagr": 0.04517216924811973, "ann_vol": 0.09539608392599805, "sharpe": 0.5109444253017489, "sharpe_excess": 0.23665141318581806, "max_drawdown": -0.18778459587440544, "total_return": 0.30263412836688763, "turnover": 3.755584321531163, "n_trades": 189}, "full": {"cagr": 0.04494477383368101, "ann_vol": 0.08057240923523573, "sharpe": 0.5860402612967811, "sharpe_excess": 0.3591261414323748, "max_drawdown": -0.18778459587440477, "total_return": 0.6202130183268129, "turnover": 4.021055764889089, "n_trades": 357}, "benchmark": {"cagr": 0.0874663849344246, "ann_vol": 0.09435871374660784, "sharpe": 0.9359543825657819, "sharpe_excess": 0.7425950407924706, "max_drawdown": -0.23031377432136757, "total_return": 1.5101935503390695, "turnover": 0.3822153736951593, "n_trades": 396}}
```
