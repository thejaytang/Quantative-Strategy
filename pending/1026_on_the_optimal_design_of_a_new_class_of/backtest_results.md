# backtest_results — 1026_on_the_optimal_design_of_a_new_class_of

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C451；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1026_on_the_optimal_design_of_a_new_class_of && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 03:13:48 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1026_on_the_optimal_design_of_a_new_class_of/logs/run_20261129_031348.log
- 日志 sha256：c072c46c5b28193daa61d1f1c419789bc2f35defd99ba874766bcae45c6a02ed
- 全样本 n_trades：1247
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T02:11:48+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized open/close with explicit ex-date distributions
IS: {"cagr": 0.033982214730752025, "ann_vol": 0.05102248107503342, "sharpe": 0.6805808916282639, "sharpe_excess": 0.6158978393159895, "max_drawdown": -0.09110014442317826, "total_return": 0.43585216413877115, "turnover": 3.5963045389052, "n_trades": 827}
OOS: {"cagr": 0.050487120777622296, "ann_vol": 0.05985363278875303, "sharpe": 0.8530209122673267, "sharpe_excess": 0.43114896857773183, "max_drawdown": -0.08904780048075633, "total_return": 0.4105730760817068, "turnover": 4.556262985870759, "n_trades": 420}
FULL: {"cagr": 0.04042359243104032, "ann_vol": 0.05465179675621479, "sharpe": 0.7525722486427046, "sharpe_excess": 0.5350773635772852, "max_drawdown": -0.09110014442317826, "total_return": 1.025374403967807, "turnover": 3.9727588318328704, "n_trades": 1247}
BENCHMARK (SPY buy and hold): {"cagr": 0.10312014724549945, "ann_vol": 0.1834667607584161, "sharpe": 0.6267878954972257, "sharpe_excess": 0.5601894396877867, "max_drawdown": -0.5070637258439616, "total_return": 4.742381824085564, "turnover": 0.056121671784428645, "n_trades": 1}
FLOOR_BREACH_CLOSES: {"is": 0, "oos": 0, "full": 0}
ROBUSTNESS (IS only)
  lookback_45: {"cagr": 0.025551751826498048, "ann_vol": 0.05049765336684512, "sharpe": 0.5249777957002493, "sharpe_excess": 0.4602859760468954, "max_drawdown": -0.08814420782751176, "total_return": 0.3140750226713622, "turnover": 4.123417517629462, "n_trades": 851, "floor_breach_closes": 0}
  lookback_75: {"cagr": 0.033996108572947215, "ann_vol": 0.05137610130309977, "sharpe": 0.676514857089522, "sharpe_excess": 0.6124275326758062, "max_drawdown": -0.09922725064111504, "total_return": 0.43606104156851533, "turnover": 3.2253896522904997, "n_trades": 887, "floor_breach_closes": 0}
  higher_cost: {"cagr": 0.029887322267151406, "ann_vol": 0.05030959314154082, "sharpe": 0.6106215494889627, "sharpe_excess": 0.5453324488401087, "max_drawdown": -0.09438821423927779, "total_return": 0.3754781905477591, "turnover": 3.5690454995194947, "n_trades": 836, "floor_breach_closes": 0}
  constant_cppi: {"cagr": 0.03167863547416072, "ann_vol": 0.05320028920587956, "sharpe": 0.6128763117449516, "sharpe_excess": 0.5430037220942442, "max_drawdown": -0.1521853202104061, "total_return": 0.40159940924809057, "turnover": 1.4914240240273613, "n_trades": 1140, "floor_breach_closes": 0}
PARAM_COMBOS_TRIED: 5
已回测 | 确有交易 | 待审查
RESULTS_JSON: {"strategy": "1026_ on_the_optimal_design_of_a_new_class_of", "data_range": ["2008-03-03", "2025-12-31"], "is": {"cagr": 0.033982214730752025, "ann_vol": 0.05102248107503342, "sharpe": 0.6805808916282639, "sharpe_excess": 0.6158978393159895, "max_drawdown": -0.09110014442317826, "total_return": 0.43585216413877115, "turnover": 3.5963045389052, "n_trades": 827}, "oos": {"cagr": 0.050487120777622296, "ann_vol": 0.05985363278875303, "sharpe": 0.8530209122673267, "sharpe_excess": 0.43114896857773183, "max_drawdown": -0.08904780048075633, "total_return": 0.4105730760817068, "turnover": 4.556262985870759, "n_trades": 420}, "full": {"cagr": 0.04042359243104032, "ann_vol": 0.05465179675621479, "sharpe": 0.7525722486427046, "sharpe_excess": 0.5350773635772852, "max_drawdown": -0.09110014442317826, "total_return": 1.025374403967807, "turnover": 3.9727588318328704, "n_trades": 1247}, "benchmark": {"cagr": 0.10312014724549945, "ann_vol": 0.1834667607584161, "sharpe": 0.6267878954972257, "sharpe_excess": 0.5601894396877867, "max_drawdown": -0.5070637258439616, "total_return": 4.742381824085564, "turnover": 0.056121671784428645, "n_trades": 1}}
```
