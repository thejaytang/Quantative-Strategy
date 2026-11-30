# backtest_results — 1153_transforming_investment_strategies_and_s

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C615；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1153_transforming_investment_strategies_and_s && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:55:36 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1153_transforming_investment_strategies_and_s/logs/run_20261129_155536.log
- 日志 sha256：96b0690975f8dae251e77b7f13a176f8faa926831da8955b5a5e90c7756bfc66
- 全样本 n_trades：923
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:51:20+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC plus explicit cash distributions
ROBUSTNESS (IS only)
risk_lookback=105 {"cagr": 0.0858602335590899, "ann_vol": 0.1658070123057197, "sharpe": 0.5801553047844019, "sharpe_excess": 0.46340226771877496, "max_drawdown": -0.3450699332998537, "total_return": 0.694265765090744, "turnover": 5.373073008906023, "n_trades": 745}
risk_lookback=147 {"cagr": 0.08689939579691308, "ann_vol": 0.16475258446913896, "sharpe": 0.588630133527912, "sharpe_excess": 0.47116098257926103, "max_drawdown": -0.3404887519889722, "total_return": 0.704670888773562, "turnover": 4.971125179734748, "n_trades": 747}
ridge_alpha=50 {"cagr": 0.08615612335647671, "ann_vol": 0.1651425026692145, "sharpe": 0.5834767013909508, "sharpe_excess": 0.4662563751230067, "max_drawdown": -0.34846642204684974, "total_return": 0.6972230352802216, "turnover": 4.862536818379892, "n_trades": 743}
ridge_alpha=200 {"cagr": 0.08270188676387247, "ann_vol": 0.16578659354010658, "sharpe": 0.5626421699743027, "sharpe_excess": 0.44587991199733523, "max_drawdown": -0.3484664220468495, "total_return": 0.6629695881450386, "turnover": 4.972427441216812, "n_trades": 747}
hrp_without_forecast {"cagr": 0.09867788033227476, "ann_vol": 0.1781977179826055, "sharpe": 0.6176905012953952, "sharpe_excess": 0.509061079275332, "max_drawdown": -0.3484664220468494, "total_return": 0.8264293393413134, "turnover": 2.2957799796403413, "n_trades": 693}
PARAM_COMBOS_TRIED: 6
IS {"cagr": 0.08399083898850668, "ann_vol": 0.16546367053837874, "sharpe": 0.5706075103378081, "sharpe_excess": 0.45361807871827914, "max_drawdown": -0.3484664220468495, "total_return": 0.6756824236872279, "turnover": 4.920961564936993, "n_trades": 746}
BENCHMARK SPY IS {"cagr": 0.12251838633125045, "ann_vol": 0.1908153848169785, "sharpe": 0.701660159248386, "sharpe_excess": 0.6002260355547204, "max_drawdown": -0.32654558123386845, "total_return": 1.095453370486981, "turnover": 0.15610574156917492, "n_trades": 1}
OOS {"cagr": 0.09305414541497914, "ann_vol": 0.0981728464174055, "sharpe": 0.9554521941885508, "sharpe_excess": 0.5050862510981096, "max_drawdown": -0.08826897717216609, "total_return": 0.15047178754357238, "turnover": 4.13612494063386, "n_trades": 177}
BENCHMARK SPY OOS {"cagr": 0.17925382025183545, "ann_vol": 0.16214566831809013, "sharpe": 1.0975016292267956, "sharpe_excess": 0.8239731086247776, "max_drawdown": -0.17517686214935158, "total_return": 0.2966115927857915, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.08577497921084776, "ann_vol": 0.15449191392746864, "sharpe": 0.6103443935016843, "sharpe_excess": 0.45328536358335936, "max_drawdown": -0.3484664220468495, "total_return": 0.9278253533347949, "turnover": 4.76594656998757, "n_trades": 923}
BENCHMARK SPY FULL {"cagr": 0.13350374870986403, "ann_vol": 0.18546958038324388, "sharpe": 0.7688131310988476, "sharpe_excess": 0.6379059593840186, "max_drawdown": -0.32654558123386845, "total_return": 1.7169891323154878, "turnover": 0.12527291599556178, "n_trades": 1}
RESULTS_JSON: {"strategy": "1153_ transforming_investment_strategies_and_s", "data_range": ["2018-01-03", "2025-12-31"], "is": {"cagr": 0.08399083898850668, "ann_vol": 0.16546367053837874, "sharpe": 0.5706075103378081, "sharpe_excess": 0.45361807871827914, "max_drawdown": -0.3484664220468495, "total_return": 0.6756824236872279, "turnover": 4.920961564936993, "n_trades": 746}, "oos": {"cagr": 0.09305414541497914, "ann_vol": 0.0981728464174055, "sharpe": 0.9554521941885508, "sharpe_excess": 0.5050862510981096, "max_drawdown": -0.08826897717216609, "total_return": 0.15047178754357238, "turnover": 4.13612494063386, "n_trades": 177}, "full": {"cagr": 0.08577497921084776, "ann_vol": 0.15449191392746864, "sharpe": 0.6103443935016843, "sharpe_excess": 0.45328536358335936, "max_drawdown": -0.3484664220468495, "total_return": 0.9278253533347949, "turnover": 4.76594656998757, "n_trades": 923}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12251838633125045, "ann_vol": 0.1908153848169785, "sharpe": 0.701660159248386, "sharpe_excess": 0.6002260355547204, "max_drawdown": -0.32654558123386845, "total_return": 1.095453370486981, "turnover": 0.15610574156917492, "n_trades": 1}, "oos": {"cagr": 0.17925382025183545, "ann_vol": 0.16214566831809013, "sharpe": 1.0975016292267956, "sharpe_excess": 0.8239731086247776, "max_drawdown": -0.17517686214935158, "total_return": 0.2966115927857915, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13350374870986403, "ann_vol": 0.18546958038324388, "sharpe": 0.7688131310988476, "sharpe_excess": 0.6379059593840186, "max_drawdown": -0.32654558123386845, "total_return": 1.7169891323154878, "turnover": 0.12527291599556178, "n_trades": 1}}}
```
