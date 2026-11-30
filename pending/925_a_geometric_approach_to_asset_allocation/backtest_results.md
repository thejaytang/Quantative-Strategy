# backtest_results — 925_a_geometric_approach_to_asset_allocation

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C353；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/925_a_geometric_approach_to_asset_allocation && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:16:25 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/925_a_geometric_approach_to_asset_allocation/logs/run_20261128_061625.log
- 日志 sha256：518efc4eacd7b8f153761d7044c592d3e74d928d1b04f533d319a35720194523
- 全样本 n_trades：948
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:12:41+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized open/close (yfinance auto_adjust=False) with cash distributions reinvested at the ex-date open for prior positions
ROBUSTNESS (IS only)
  confidence=0.025 {"cagr": 0.09084921286594194, "ann_vol": 0.07951537080758468, "sharpe": 1.1335424030557009, "sharpe_excess": 1.080427972587371, "max_drawdown": -0.10861339373389522, "total_return": 1.38258161279394, "turnover": 2.5894620446211247, "n_trades": 672}
  confidence=0.075 {"cagr": 0.08646356070586281, "ann_vol": 0.08711521742764816, "sharpe": 0.9957091905099102, "sharpe_excess": 0.94737530112517, "max_drawdown": -0.12237417981402521, "total_return": 1.2886531535305021, "turnover": 4.847331558833247, "n_trades": 547}
  view_cov_sessions=42 {"cagr": 0.0883561536740547, "ann_vol": 0.08284541326224747, "sharpe": 1.063635632528113, "sharpe_excess": 1.012730687078513, "max_drawdown": -0.11544921898151028, "total_return": 1.328770571069521, "turnover": 4.042522539823735, "n_trades": 596}
  view_cov_sessions=84 {"cagr": 0.088102485683492, "ann_vol": 0.08285880457969609, "sharpe": 1.0606631188815758, "sharpe_excess": 1.0097712075563512, "max_drawdown": -0.1157500011320528, "total_return": 1.3233570880871106, "turnover": 3.992669521315609, "n_trades": 598}
  cost_and_slippage_multiplier=2 {"cagr": 0.08607725430736224, "ann_vol": 0.0828170800125099, "sharpe": 1.0386532595329088, "sharpe_excess": 0.9877696084809258, "max_drawdown": -0.11630337329742801, "total_return": 1.2805414278622549, "turnover": 4.0088144190535875, "n_trades": 599}
已回测 · 确有交易 · pending review
IS {"cagr": 0.08825689504644174, "ann_vol": 0.08281759488982884, "sharpe": 1.0628635521232608, "sharpe_excess": 1.0119422163854201, "max_drawdown": -0.1151706038352196, "total_return": 1.326650960312377, "turnover": 4.009260095056841, "n_trades": 599}
BENCHMARK IS {"cagr": 0.09016481451837421, "ann_vol": 0.0759535515740418, "sharpe": 1.17476719506317, "sharpe_excess": 1.1190376284921837, "max_drawdown": -0.09325749524693028, "total_return": 1.3676990250920626, "turnover": 0.40454329319927185, "n_trades": 720}
OOS {"cagr": 0.14783789343352138, "ann_vol": 0.12385319258051142, "sharpe": 1.1754124185547308, "sharpe_excess": 0.9646222245783979, "max_drawdown": -0.23077067252973116, "total_return": 1.2820904980561383, "turnover": 2.587646621627403, "n_trades": 349}
BENCHMARK OOS {"cagr": 0.09998815903375369, "ann_vol": 0.11674883167597208, "sharpe": 0.8748074998575674, "sharpe_excess": 0.6508136668196212, "max_drawdown": -0.2446684304556107, "total_return": 0.7687689608356698, "turnover": 0.29979719915506353, "n_trades": 432}
FULL {"cagr": 0.11021374199583978, "ann_vol": 0.10018496163988132, "sharpe": 1.0939021185876252, "sharpe_excess": 0.970167559029709, "max_drawdown": -0.2307706725297295, "total_return": 4.309628048822144, "turnover": 3.476508326187161, "n_trades": 948}
BENCHMARK FULL {"cagr": 0.09383580751817844, "ann_vol": 0.09334073531722072, "sharpe": 1.0077477235573309, "sharpe_excess": 0.8746411839396318, "max_drawdown": -0.24466843045561026, "total_return": 3.187912544183731, "turnover": 0.36528953827415594, "n_trades": 1152}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "925_a_geometric_approach_to_asset_allocation", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.08825689504644174, "ann_vol": 0.08281759488982884, "sharpe": 1.0628635521232608, "sharpe_excess": 1.0119422163854201, "max_drawdown": -0.1151706038352196, "total_return": 1.326650960312377, "turnover": 4.009260095056841, "n_trades": 599}, "oos": {"cagr": 0.14783789343352138, "ann_vol": 0.12385319258051142, "sharpe": 1.1754124185547308, "sharpe_excess": 0.9646222245783979, "max_drawdown": -0.23077067252973116, "total_return": 1.2820904980561383, "turnover": 2.587646621627403, "n_trades": 349}, "full": {"cagr": 0.11021374199583978, "ann_vol": 0.10018496163988132, "sharpe": 1.0939021185876252, "sharpe_excess": 0.970167559029709, "max_drawdown": -0.2307706725297295, "total_return": 4.309628048822144, "turnover": 3.476508326187161, "n_trades": 948}, "benchmark": {"name": "monthly equal weight, same ETF universe and friction", "is": {"cagr": 0.09016481451837421, "ann_vol": 0.0759535515740418, "sharpe": 1.17476719506317, "sharpe_excess": 1.1190376284921837, "max_drawdown": -0.09325749524693028, "total_return": 1.3676990250920626, "turnover": 0.40454329319927185, "n_trades": 720}, "oos": {"cagr": 0.09998815903375369, "ann_vol": 0.11674883167597208, "sharpe": 0.8748074998575674, "sharpe_excess": 0.6508136668196212, "max_drawdown": -0.2446684304556107, "total_return": 0.7687689608356698, "turnover": 0.29979719915506353, "n_trades": 432}, "full": {"cagr": 0.09383580751817844, "ann_vol": 0.09334073531722072, "sharpe": 1.0077477235573309, "sharpe_excess": 0.8746411839396318, "max_drawdown": -0.24466843045561026, "total_return": 3.187912544183731, "turnover": 0.36528953827415594, "n_trades": 1152}}}
```
