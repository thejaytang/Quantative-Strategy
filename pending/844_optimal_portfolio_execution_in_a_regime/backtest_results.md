# backtest_results — 844_optimal_portfolio_execution_in_a_regime

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C479；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/844_optimal_portfolio_execution_in_a_regime && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:21:53 CET；耗时：47s；退出码：0
- 日志路径：/workspace/investment-system/strategies/844_optimal_portfolio_execution_in_a_regime/logs/run_20261128_042153.log
- 日志 sha256：1762a6d949b53f2f85db9095dea0a919eb36d57f0ca1f0d01bf9ec2643a1a7ca
- 全样本 n_trades：5077
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:18:11+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, cash distributions credited on ex-date
ROBUSTNESS (IS only)
lower_execution_risk: {"cagr": 0.11829024745967387, "ann_vol": 0.19273230136692984, "sharpe": 0.676862218589474, "sharpe_excess": 0.6045415884632007, "max_drawdown": -0.313247513761845, "total_return": 0.8470213936979953, "turnover": 6.1279635408024875, "n_trades": 3488}
higher_execution_risk: {"cagr": 0.11840161561499385, "ann_vol": 0.19273410875938637, "sharpe": 0.6773746773828577, "sharpe_excess": 0.6050548524667713, "max_drawdown": -0.3132429404948289, "total_return": 0.8480311047509155, "turnover": 6.149090166863952, "n_trades": 3480}
doubled_linear_cost: {"cagr": 0.11630362207384803, "ann_vol": 0.1927282062229631, "sharpe": 0.6676431053917057, "sharpe_excess": 0.5953206322288441, "max_drawdown": -0.31328690546840565, "total_return": 0.829085467312966, "turnover": 6.140138546085376, "n_trades": 3485}
IS: {"cagr": 0.11836022663504409, "ann_vol": 0.19273324791459748, "sharpe": 0.677184700973211, "sharpe_excess": 0.6048645017326735, "max_drawdown": -0.31324390620589304, "total_return": 0.8476558019660776, "turnover": 6.140450084535544, "n_trades": 3473}
BENCHMARK IS (rolling equal slices): {"cagr": 0.10021712030569252, "ann_vol": 0.19347914381730894, "sharpe": 0.5907343041909635, "sharpe_excess": 0.5186954314966102, "max_drawdown": -0.3159264634981148, "total_return": 0.6890301505217549, "turnover": 5.700474620185804, "n_trades": 3830}
OOS: {"cagr": 0.06984360737540607, "ann_vol": 0.1298592391248143, "sharpe": 0.5850069981281748, "sharpe_excess": 0.22240482768806769, "max_drawdown": -0.1735121159330446, "total_return": 0.1832269126986512, "turnover": 6.564221048657088, "n_trades": 1604}
BENCHMARK OOS (rolling equal slices): {"cagr": 0.07590708825932335, "ann_vol": 0.12910874515229503, "sharpe": 0.631315938489264, "sharpe_excess": 0.26655313094175265, "max_drawdown": -0.16057194694291077, "total_return": 0.20000965727956888, "turnover": 6.1554901610409365, "n_trades": 1810}
FULL: {"cagr": 0.10297764641235418, "ann_vol": 0.17550833331659213, "sharpe": 0.6465892285447769, "sharpe_excess": 0.5081216617908256, "max_drawdown": -0.31324390620589304, "total_return": 1.1861960702900753, "turnover": 6.272786317985732, "n_trades": 5077}
BENCHMARK FULL (rolling equal slices): {"cagr": 0.09256711687398145, "ann_vol": 0.175894845718558, "sharpe": 0.5915816500394011, "sharpe_excess": 0.45343975064307973, "max_drawdown": -0.3159264634981148, "total_return": 1.0268524920624702, "turnover": 5.84256798649959, "n_trades": 5640}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "844_optimal_portfolio_execution_in_a_regime", "data_range": {"start": "2018-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.11836022663504409, "ann_vol": 0.19273324791459748, "sharpe": 0.677184700973211, "sharpe_excess": 0.6048645017326735, "max_drawdown": -0.31324390620589304, "total_return": 0.8476558019660776, "turnover": 6.140450084535544, "n_trades": 3473}, "oos": {"cagr": 0.06984360737540607, "ann_vol": 0.1298592391248143, "sharpe": 0.5850069981281748, "sharpe_excess": 0.22240482768806769, "max_drawdown": -0.1735121159330446, "total_return": 0.1832269126986512, "turnover": 6.564221048657088, "n_trades": 1604}, "full": {"cagr": 0.10297764641235418, "ann_vol": 0.17550833331659213, "sharpe": 0.6465892285447769, "sharpe_excess": 0.5081216617908256, "max_drawdown": -0.31324390620589304, "total_return": 1.1861960702900753, "turnover": 6.272786317985732, "n_trades": 5077}, "benchmark": {"name": "rolling_equal_slices", "is": {"cagr": 0.10021712030569252, "ann_vol": 0.19347914381730894, "sharpe": 0.5907343041909635, "sharpe_excess": 0.5186954314966102, "max_drawdown": -0.3159264634981148, "total_return": 0.6890301505217549, "turnover": 5.700474620185804, "n_trades": 3830}, "oos": {"cagr": 0.07590708825932335, "ann_vol": 0.12910874515229503, "sharpe": 0.631315938489264, "sharpe_excess": 0.26655313094175265, "max_drawdown": -0.16057194694291077, "total_return": 0.20000965727956888, "turnover": 6.1554901610409365, "n_trades": 1810}, "full": {"cagr": 0.09256711687398145, "ann_vol": 0.175894845718558, "sharpe": 0.5915816500394011, "sharpe_excess": 0.45343975064307973, "max_drawdown": -0.3159264634981148, "total_return": 1.0268524920624702, "turnover": 5.84256798649959, "n_trades": 5640}}}
```
