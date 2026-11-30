# backtest_results — 1076_alphaforge_a_framework_to_mine_and_dynam

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C524；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1076_alphaforge_a_framework_to_mine_and_dynam && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:23:27 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1076_alphaforge_a_framework_to_mine_and_dynam/logs/run_20261129_142327.log
- 日志 sha256：39629d9afe528423be5b35577b36a06bd077599e6d435ffa9bc86643cf90f611
- 全样本 n_trades：241
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:19:38.179061+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, causal ex-date reinvestment for model prices, distributions separately credited in simulation
ROBUSTNESS IS (ic_window=42, friction_x=1): {"cagr": 0.04695302288626624, "ann_vol": 0.2526756604207863, "sharpe": 0.30840207531496366, "sharpe_excess": 0.28634369432430856, "max_drawdown": -0.3112842507948157, "total_return": 0.14757633972700246, "turnover": 16.40668333233392, "n_trades": 120}
ROBUSTNESS IS (ic_window=84, friction_x=1): {"cagr": 0.059317925901447355, "ann_vol": 0.25372744024923877, "sharpe": 0.35480888106128255, "sharpe_excess": 0.3327825309155316, "max_drawdown": -0.37311098593975256, "total_return": 0.1887183437270219, "turnover": 15.75683826072363, "n_trades": 118}
ROBUSTNESS IS (ic_window=63, friction_x=2): {"cagr": 0.05470356279390676, "ann_vol": 0.2574548898021272, "sharpe": 0.3364610256583278, "sharpe_excess": 0.31474937915555073, "max_drawdown": -0.32715503237659327, "total_return": 0.17325182703444386, "turnover": 15.407109223816851, "n_trades": 117}
IS: {"cagr": 0.07110463135874179, "ann_vol": 0.25753691925211647, "sharpe": 0.3963586893873914, "sharpe_excess": 0.3746451817393935, "max_drawdown": -0.325807995067279, "total_return": 0.2288409955512618, "turnover": 15.42147888613591, "n_trades": 117}
BENCHMARK SPY IS: {"cagr": 0.07305598753652709, "ann_vol": 0.24636198024051204, "sharpe": 0.4100393412131676, "sharpe_excess": 0.3873322864410287, "max_drawdown": -0.33689188574624107, "total_return": 0.23556940731379283, "turnover": 0.33300024983343707, "n_trades": 1}
OOS: {"cagr": 0.06402758738575476, "ann_vol": 0.15878885634521367, "sharpe": 0.4702086762964376, "sharpe_excess": 0.17573206735937608, "max_drawdown": -0.25376796508083055, "total_return": 0.20345773044831095, "turnover": 17.44974140602166, "n_trades": 124}
BENCHMARK SPY OOS: {"cagr": 0.21790433707153856, "ann_vol": 0.145439260973364, "sharpe": 1.4282016270718625, "sharpe_excess": 1.1058665248280706, "max_drawdown": -0.17809124317159397, "total_return": 0.8008626538151817, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.06756963104178526, "ann_vol": 0.21399653748492106, "sharpe": 0.4131225897431922, "sharpe_excess": 0.29104437928663934, "max_drawdown": -0.325807995067279, "total_return": 0.4788581955879678, "turnover": 16.432920142736762, "n_trades": 241}
BENCHMARK SPY FULL: {"cagr": 0.1429963605214637, "ann_vol": 0.2023858328975329, "sharpe": 0.7620386984841743, "sharpe_excess": 0.6328658574228002, "max_drawdown": -0.33689188574624107, "total_return": 1.225090801827978, "turnover": 0.16694176981039685, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1076_alphaforge_a_framework_to_mine_and_dynam", "data_range": {"start": "2020-01-02", "end": "2025-12-31", "is_end": "2022-12-30"}, "is": {"cagr": 0.07110463135874179, "ann_vol": 0.25753691925211647, "sharpe": 0.3963586893873914, "sharpe_excess": 0.3746451817393935, "max_drawdown": -0.325807995067279, "total_return": 0.2288409955512618, "turnover": 15.42147888613591, "n_trades": 117}, "oos": {"cagr": 0.06402758738575476, "ann_vol": 0.15878885634521367, "sharpe": 0.4702086762964376, "sharpe_excess": 0.17573206735937608, "max_drawdown": -0.25376796508083055, "total_return": 0.20345773044831095, "turnover": 17.44974140602166, "n_trades": 124}, "full": {"cagr": 0.06756963104178526, "ann_vol": 0.21399653748492106, "sharpe": 0.4131225897431922, "sharpe_excess": 0.29104437928663934, "max_drawdown": -0.325807995067279, "total_return": 0.4788581955879678, "turnover": 16.432920142736762, "n_trades": 241}, "benchmark": {"name": "SPY buy and hold", "cagr": 0.1429963605214637, "ann_vol": 0.2023858328975329, "sharpe": 0.7620386984841743, "sharpe_excess": 0.6328658574228002, "max_drawdown": -0.33689188574624107, "total_return": 1.225090801827978, "turnover": 0.16694176981039685, "n_trades": 1, "is": {"cagr": 0.07305598753652709, "ann_vol": 0.24636198024051204, "sharpe": 0.4100393412131676, "sharpe_excess": 0.3873322864410287, "max_drawdown": -0.33689188574624107, "total_return": 0.23556940731379283, "turnover": 0.33300024983343707, "n_trades": 1}, "oos": {"cagr": 0.21790433707153856, "ann_vol": 0.145439260973364, "sharpe": 1.4282016270718625, "sharpe_excess": 1.1058665248280706, "max_drawdown": -0.17809124317159397, "total_return": 0.8008626538151817, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1429963605214637, "ann_vol": 0.2023858328975329, "sharpe": 0.7620386984841743, "sharpe_excess": 0.6328658574228002, "max_drawdown": -0.33689188574624107, "total_return": 1.225090801827978, "turnover": 0.16694176981039685, "n_trades": 1}}}
```
