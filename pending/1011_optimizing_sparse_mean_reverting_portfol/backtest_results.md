# backtest_results — 1011_optimizing_sparse_mean_reverting_portfol

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C431；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1011_optimizing_sparse_mean_reverting_portfol && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:48:39 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1011_optimizing_sparse_mean_reverting_portfol/logs/run_20261129_004839.log
- 日志 sha256：6f1bc5f1e35c880a847945b96def2cfa57b8548d3da6de6457e0715dd43ca8ab
- 全样本 n_trades：590
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:13:01+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and dividend-adjusted open and close
PRICE_DATA_RANGE: 2010-01-04 to 2025-12-31
ROBUSTNESS (IS only, 2012-01-03 to 2018-12-31)
  basket_size=4 {"cagr": 0.0016927552366603482, "ann_vol": 0.05742868158466364, "sharpe": 0.058122008697951554, "sharpe_excess": 0.0034313586496197025, "max_drawdown": -0.11439821789766813, "total_return": 0.011882464755164746, "turnover": 46.329170167190824, "n_trades": 244}
  basket_size=6 {"cagr": -0.025951339670965745, "ann_vol": 0.04914470091333866, "sharpe": -0.5104375960059874, "sharpe_excess": -0.5724519141536385, "max_drawdown": -0.18540669349065708, "total_return": -0.16776527442790723, "turnover": 40.66572141394379, "n_trades": 318}
  entry_z=1.75 {"cagr": -0.01844660687824351, "ann_vol": 0.05686087896581436, "sharpe": -0.2990249430186411, "sharpe_excess": -0.35304301060975357, "max_drawdown": -0.17086019999147373, "total_return": -0.12193664799970838, "turnover": 45.23185777627638, "n_trades": 295}
  entry_z=2.25 {"cagr": -0.010765156458625413, "ann_vol": 0.05438820284398084, "sharpe": -0.17182773636181678, "sharpe_excess": -0.2287892285253098, "max_drawdown": -0.11971460062589623, "total_return": -0.07280635232213484, "turnover": 41.941748706191156, "n_trades": 275}
  commission_and_slippage_x2.0 {"cagr": -0.01906096625440379, "ann_vol": 0.056047256122298744, "sharpe": -0.3153566229859469, "sharpe_excess": -0.37020219649052927, "max_drawdown": -0.1723969855319203, "total_return": -0.12576783455886487, "turnover": 43.53824351382954, "n_trades": 285}
PARAM_COMBOS_TRIED: 6
Evaluation 2012-01-03 to 2025-12-31 | OOS starts 2019-01-01 | Excess Sharpe vs BIL
Strategy IS {"cagr": -0.012911482459619372, "ann_vol": 0.055897609402800745, "sharpe": -0.20455697934060216, "sharpe_excess": -0.2598936106558141, "max_drawdown": -0.15195313569316204, "total_return": -0.0867655515801703, "turnover": 43.521844125939566, "n_trades": 285}
Strategy OOS {"cagr": 0.0335183357434059, "ann_vol": 0.0625873524440031, "sharpe": 0.5579434295131163, "sharpe_excess": 0.15380198608226175, "max_drawdown": -0.09956834806984605, "total_return": 0.25892549422627287, "turnover": 45.82287798850556, "n_trades": 305}
Strategy FULL {"cagr": 0.010036673532085816, "ann_vol": 0.05934636863491801, "sharpe": 0.19787188732165203, "sharpe_excess": -0.041573224915824665, "max_drawdown": -0.15195313569316204, "total_return": 0.14969412932140247, "turnover": 89.34472211444512, "n_trades": 590}
SPY IS {"cagr": 0.12313235942940537, "ann_vol": 0.1283001805306135, "sharpe": 0.9695098041980781, "sharpe_excess": 0.944248513021693, "max_drawdown": -0.19348883150156748, "total_return": 1.2501739386266788, "turnover": 0.9990009990009991, "n_trades": 1}
SPY OOS {"cagr": 0.1722366187994424, "ann_vol": 0.19775766145712265, "sharpe": 0.9029496640154279, "sharpe_excess": 0.7749496669501285, "max_drawdown": -0.33717268745960116, "total_return": 2.033971569143273, "turnover": 0.0, "n_trades": 0}
SPY FULL {"cagr": 0.14742184024959504, "ann_vol": 0.1666719280386177, "sharpe": 0.9088318004091389, "sharpe_excess": 0.8232806561380689, "max_drawdown": -0.3371726874596013, "total_return": 5.826963755420512, "turnover": 0.9990009990009991, "n_trades": 1}
RESULTS_JSON: {"strategy": "1011_ optimizing_sparse_mean_reverting_portfol", "data_range": "2012-01-03 to 2025-12-31", "is": {"cagr": -0.012911482459619372, "ann_vol": 0.055897609402800745, "sharpe": -0.20455697934060216, "sharpe_excess": -0.2598936106558141, "max_drawdown": -0.15195313569316204, "total_return": -0.0867655515801703, "turnover": 43.521844125939566, "n_trades": 285}, "oos": {"cagr": 0.0335183357434059, "ann_vol": 0.0625873524440031, "sharpe": 0.5579434295131163, "sharpe_excess": 0.15380198608226175, "max_drawdown": -0.09956834806984605, "total_return": 0.25892549422627287, "turnover": 45.82287798850556, "n_trades": 305}, "full": {"cagr": 0.010036673532085816, "ann_vol": 0.05934636863491801, "sharpe": 0.19787188732165203, "sharpe_excess": -0.041573224915824665, "max_drawdown": -0.15195313569316204, "total_return": 0.14969412932140247, "turnover": 89.34472211444512, "n_trades": 590}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12313235942940537, "ann_vol": 0.1283001805306135, "sharpe": 0.9695098041980781, "sharpe_excess": 0.944248513021693, "max_drawdown": -0.19348883150156748, "total_return": 1.2501739386266788, "turnover": 0.9990009990009991, "n_trades": 1}, "oos": {"cagr": 0.1722366187994424, "ann_vol": 0.19775766145712265, "sharpe": 0.9029496640154279, "sharpe_excess": 0.7749496669501285, "max_drawdown": -0.33717268745960116, "total_return": 2.033971569143273, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14742184024959504, "ann_vol": 0.1666719280386177, "sharpe": 0.9088318004091389, "sharpe_excess": 0.8232806561380689, "max_drawdown": -0.3371726874596013, "total_return": 5.826963755420512, "turnover": 0.9990009990009991, "n_trades": 1}}}
```
