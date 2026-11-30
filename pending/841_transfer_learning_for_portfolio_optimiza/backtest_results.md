# backtest_results — 841_transfer_learning_for_portfolio_optimiza

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C464；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/841_transfer_learning_for_portfolio_optimiza && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:13:02 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/841_transfer_learning_for_portfolio_optimiza/logs/run_20261128_041302.log
- 日志 sha256：692d1e7b4964d75c11bdaf18c78c40d60e547f1b179c44d1e8d2356252600087
- 全样本 n_trades：363
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:09:19+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted daily Open/Close, distributions credited on ex-date
ROBUSTNESS (IS only)
  transfer_strength=0.1 {"cagr": 0.08433767590230978, "ann_vol": 0.14684354159767737, "sharpe": 0.6250798151006568, "sharpe_excess": 0.5756467465555196, "max_drawdown": -0.2152762389105346, "total_return": 0.6244569378974927, "turnover": 6.308655099148909, "n_trades": 164}
  transfer_strength=0.3 {"cagr": 0.09478823493998823, "ann_vol": 0.14818719969755367, "sharpe": 0.6855049761113134, "sharpe_excess": 0.6365497608804523, "max_drawdown": -0.21655375696782797, "total_return": 0.7205551032199373, "turnover": 5.611499839273481, "n_trades": 200}
  transfer_strength=0 {"cagr": 0.07984640596104331, "ann_vol": 0.14617001670061835, "sharpe": 0.5988788056245739, "sharpe_excess": 0.5492326891808634, "max_drawdown": -0.21278331332661526, "total_return": 0.5845543693099957, "turnover": 6.650042278302417, "n_trades": 148}
  cost_and_slippage_multiplier=2 {"cagr": 0.08138598707506683, "ann_vol": 0.14750470840850885, "sharpe": 0.6044580313105324, "sharpe_excess": 0.5552709974290386, "max_drawdown": -0.21997357236082726, "total_return": 0.5981396883638412, "turnover": 5.910424037720418, "n_trades": 174}
PARAM_COMBOS_TRIED: 5
TRANSFER_ACTIVE_REBALANCES: 144/144
BENCHMARK: Equal-weight target ETFs, monthly, matched fill timing and expenses
IS: {"cagr": 0.08780203653510799, "ann_vol": 0.1474781921873856, "sharpe": 0.6446630701275738, "sharpe_excess": 0.5954556399374572, "max_drawdown": -0.21607908425080513, "total_return": 0.6558047608672739, "turnover": 5.913227921004048, "n_trades": 174}
BENCHMARK_IS: {"cagr": 0.08267212739249286, "ann_vol": 0.1365725590598129, "sharpe": 0.6501609479243124, "sharpe_excess": 0.5971428791235006, "max_drawdown": -0.20490863819752136, "total_return": 0.6095628980613994, "turnover": 0.36369056293687996, "n_trades": 432}
OOS: {"cagr": 0.1909609053707113, "ann_vol": 0.23893209862179438, "sharpe": 0.8516969373488429, "sharpe_excess": 0.742045479178844, "max_drawdown": -0.308132734375268, "total_return": 1.845642318510754, "turnover": 4.42643140411026, "n_trades": 189}
BENCHMARK_OOS: {"cagr": 0.12863943077202022, "ann_vol": 0.20588580071992138, "sharpe": 0.6915372872255003, "sharpe_excess": 0.5643974270171426, "max_drawdown": -0.38186830286899254, "total_return": 1.0629899101089797, "turnover": 0.31716259267373675, "n_trades": 432}
FULL: {"cagr": 0.13817921094795604, "ann_vol": 0.1985096216650664, "sharpe": 0.7518517911796766, "sharpe_excess": 0.6676445696011456, "max_drawdown": -0.30813273437526834, "total_return": 3.7118280987154844, "turnover": 5.170322305538233, "n_trades": 363}
BENCHMARK_FULL: {"cagr": 0.10540163883876885, "ann_vol": 0.17465789095135462, "sharpe": 0.661683082247369, "sharpe_excess": 0.5660587048069028, "max_drawdown": -0.38186830286899287, "total_return": 2.3205120183864256, "turnover": 0.3404419946277945, "n_trades": 864}
RESULTS_JSON: {"strategy": "841_transfer_learning_for_portfolio_optimiza", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08780203653510799, "ann_vol": 0.1474781921873856, "sharpe": 0.6446630701275738, "sharpe_excess": 0.5954556399374572, "max_drawdown": -0.21607908425080513, "total_return": 0.6558047608672739, "turnover": 5.913227921004048, "n_trades": 174}, "oos": {"cagr": 0.1909609053707113, "ann_vol": 0.23893209862179438, "sharpe": 0.8516969373488429, "sharpe_excess": 0.742045479178844, "max_drawdown": -0.308132734375268, "total_return": 1.845642318510754, "turnover": 4.42643140411026, "n_trades": 189}, "full": {"cagr": 0.13817921094795604, "ann_vol": 0.1985096216650664, "sharpe": 0.7518517911796766, "sharpe_excess": 0.6676445696011456, "max_drawdown": -0.30813273437526834, "total_return": 3.7118280987154844, "turnover": 5.170322305538233, "n_trades": 363}, "benchmark": {"name": "Equal-weight target ETFs, monthly", "is": {"cagr": 0.08267212739249286, "ann_vol": 0.1365725590598129, "sharpe": 0.6501609479243124, "sharpe_excess": 0.5971428791235006, "max_drawdown": -0.20490863819752136, "total_return": 0.6095628980613994, "turnover": 0.36369056293687996, "n_trades": 432}, "oos": {"cagr": 0.12863943077202022, "ann_vol": 0.20588580071992138, "sharpe": 0.6915372872255003, "sharpe_excess": 0.5643974270171426, "max_drawdown": -0.38186830286899254, "total_return": 1.0629899101089797, "turnover": 0.31716259267373675, "n_trades": 432}, "full": {"cagr": 0.10540163883876885, "ann_vol": 0.17465789095135462, "sharpe": 0.661683082247369, "sharpe_excess": 0.5660587048069028, "max_drawdown": -0.38186830286899287, "total_return": 2.3205120183864256, "turnover": 0.3404419946277945, "n_trades": 864}}}
```
