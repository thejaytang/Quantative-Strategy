# backtest_results — 498_end_to_end_neural_shrinkage_of_indefinit

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C131；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/498_end_to_end_neural_shrinkage_of_indefinit && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 08:54:39 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/498_end_to_end_neural_shrinkage_of_indefinit/logs/run_20261127_085439.log
- 日志 sha256：01bcbfdf6ddb1341c4065a7de346391375f0e580a8e9395fbfa5c220203d3a97
- 全样本 n_trades：1762
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T07:42:38+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return
ROBUSTNESS (IS only)
  shorter_window {"lookback_sessions": 1000} {"cagr": 0.09097885236020908, "ann_vol": 0.17323950303630303, "sharpe": 0.5895394096723454, "sharpe_excess": 0.5734783863727944, "max_drawdown": -0.283597346088285, "total_return": 1.0041508113424857, "turnover": 1.7414174079833018, "n_trades": 991}
  longer_window {"lookback_sessions": 1400} {"cagr": 0.09142452968520143, "ann_vol": 0.17377982923081345, "sharpe": 0.5905958120152094, "sharpe_excess": 0.5745777085450354, "max_drawdown": -0.2835212597480411, "total_return": 1.0106968964248182, "turnover": 1.4466996117779125, "n_trades": 1036}
  lower_shrinkage {"identity_shrinkage": 0.01} {"cagr": 0.09107453023792611, "ann_vol": 0.17372106950881422, "sharpe": 0.5888912063395687, "sharpe_excess": 0.5728687173480718, "max_drawdown": -0.2836088191310784, "total_return": 1.005554549293758, "turnover": 1.4650049927595705, "n_trades": 965}
  higher_shrinkage {"identity_shrinkage": 0.04} {"cagr": 0.09167056008982954, "ann_vol": 0.1736595003908765, "sharpe": 0.5921819413428256, "sharpe_excess": 0.576150270360498, "max_drawdown": -0.28344486213560105, "total_return": 1.0143185841679156, "turnover": 1.5836726850368699, "n_trades": 1118}
  higher_slippage {"slippage_bps": 15.0} {"cagr": 0.08964358370173198, "ann_vol": 0.17366001526144195, "sharpe": 0.5814776558193053, "sharpe_excess": 0.5654551409726043, "max_drawdown": -0.2836357151820512, "total_return": 0.9846499161007385, "turnover": 1.463362476296286, "n_trades": 986}
PARAM_COMBOS_TRIED: 6
PAIRWISE_DIAGNOSTICS: {"signals": 755, "incomplete": 755, "indefinite_before_shrinkage": 305}
SKIPPED_REBALANCES: strategy=0 benchmark=0
IS STRATEGY: {"cagr": 0.09124025120283563, "ann_vol": 0.17367976293296894, "sharpe": 0.5898644790358251, "sharpe_excess": 0.5738370195954615, "max_drawdown": -0.28357537062475935, "total_return": 1.0079879594109258, "turnover": 1.4638332732864443, "n_trades": 986}
IS BENCHMARK: {"cagr": 0.08786073220327095, "ann_vol": 0.1812981382154635, "sharpe": 0.5553872510795866, "sharpe_excess": 0.5400620161274358, "max_drawdown": -0.28370441419717807, "total_return": 0.9588711776315635, "turnover": 0.3645634934025169, "n_trades": 4124}
OOS STRATEGY: {"cagr": 0.0859183410786255, "ann_vol": 0.2373411907309397, "sharpe": 0.46687167556254927, "sharpe_excess": 0.3602209433148717, "max_drawdown": -0.4538269281304521, "total_return": 0.7783284223736577, "turnover": 1.9201929124709614, "n_trades": 776}
OOS BENCHMARK: {"cagr": 0.11856205361312733, "ann_vol": 0.2522261471034073, "sharpe": 0.5711253123336791, "sharpe_excess": 0.47073363945984537, "max_drawdown": -0.42751344426232507, "total_return": 1.186997026778252, "turnover": 0.3412585346395111, "n_trades": 4742}
FULL STRATEGY: {"cagr": 0.08875383146112492, "ann_vol": 0.20582046378354915, "sharpe": 0.5167048484237016, "sharpe_excess": 0.4521555980652043, "max_drawdown": -0.46627158001980207, "total_return": 2.570862060004545, "turnover": 1.676768841940938, "n_trades": 1762}
FULL BENCHMARK: {"cagr": 0.10207955096320709, "ann_vol": 0.21726751471295977, "sharpe": 0.5565638211719486, "sharpe_excess": 0.4954011560221166, "max_drawdown": -0.4353600176615282, "total_return": 3.284045441321834, "turnover": 0.3536894935555152, "n_trades": 8866}
RESULTS_JSON: {"strategy": "498_end_to_end_neural_shrinkage_of_indefinit", "data_range": {"start": "2011-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.09124025120283563, "ann_vol": 0.17367976293296894, "sharpe": 0.5898644790358251, "sharpe_excess": 0.5738370195954615, "max_drawdown": -0.28357537062475935, "total_return": 1.0079879594109258, "turnover": 1.4638332732864443, "n_trades": 986}, "oos": {"cagr": 0.0859183410786255, "ann_vol": 0.2373411907309397, "sharpe": 0.46687167556254927, "sharpe_excess": 0.3602209433148717, "max_drawdown": -0.4538269281304521, "total_return": 0.7783284223736577, "turnover": 1.9201929124709614, "n_trades": 776}, "full": {"cagr": 0.08875383146112492, "ann_vol": 0.20582046378354915, "sharpe": 0.5167048484237016, "sharpe_excess": 0.4521555980652043, "max_drawdown": -0.46627158001980207, "total_return": 2.570862060004545, "turnover": 1.676768841940938, "n_trades": 1762}, "benchmark": {"name": "Equal weight of eligible ETFs", "is": {"cagr": 0.08786073220327095, "ann_vol": 0.1812981382154635, "sharpe": 0.5553872510795866, "sharpe_excess": 0.5400620161274358, "max_drawdown": -0.28370441419717807, "total_return": 0.9588711776315635, "turnover": 0.3645634934025169, "n_trades": 4124}, "oos": {"cagr": 0.11856205361312733, "ann_vol": 0.2522261471034073, "sharpe": 0.5711253123336791, "sharpe_excess": 0.47073363945984537, "max_drawdown": -0.42751344426232507, "total_return": 1.186997026778252, "turnover": 0.3412585346395111, "n_trades": 4742}, "full": {"cagr": 0.10207955096320709, "ann_vol": 0.21726751471295977, "sharpe": 0.5565638211719486, "sharpe_excess": 0.4954011560221166, "max_drawdown": -0.4353600176615282, "total_return": 3.284045441321834, "turnover": 0.3536894935555152, "n_trades": 8866}}}
```
