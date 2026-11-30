# backtest_results — 896_topological_portfolio_selection_and_opti

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C263；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/896_topological_portfolio_selection_and_opti && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:39:29 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/896_topological_portfolio_selection_and_opti/logs/run_20261128_053929.log
- 日志 sha256：9c4b8bc5dee8b7164c49784e70769d63fb994df8e269a28f7e03315207b31dde
- 全样本 n_trades：182
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:20:49+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; synthetic ex-date open reinvestment of cash distributions; yfinance auto_adjust=False
BENCHMARK: SPY buy-and-hold; RISK_FREE_PROXY: BIL
ROBUSTNESS (IS only)
  lookback_105: {"cagr": 0.10309561549575363, "ann_vol": 0.1563168499631394, "sharpe": 0.7060974508987741, "sharpe_excess": 0.7081090568991095, "max_drawdown": -0.19901813795602807, "total_return": 0.9858841476376305, "turnover": 2.1688833537669754, "n_trades": 87}
  lookback_147: {"cagr": 0.10038307918284595, "ann_vol": 0.1529980610414772, "sharpe": 0.7019411725450481, "sharpe_excess": 0.704083038302486, "max_drawdown": -0.17811707471946792, "total_return": 0.9519901022864432, "turnover": 1.5575509896459128, "n_trades": 77}
  edge_frequency_60: {"cagr": 0.08701353139517387, "ann_vol": 0.1538576535779029, "sharpe": 0.6194283352149647, "sharpe_excess": 0.6216336414224239, "max_drawdown": -0.17926720893347758, "total_return": 0.7920786804309212, "turnover": 1.4043310475760655, "n_trades": 75}
  edge_frequency_75: {"cagr": 0.0985981721335818, "ann_vol": 0.1600496224210329, "sharpe": 0.6678155252866054, "sharpe_excess": 0.6698828690474544, "max_drawdown": -0.19181603815473747, "total_return": 0.9299585720447543, "turnover": 2.620723453126981, "n_trades": 90}
  doubled_cost: {"cagr": 0.07761846669022954, "ann_vol": 0.15980945423774878, "sharpe": 0.5478806439338564, "sharpe_excess": 0.550082428617088, "max_drawdown": -0.226551157404407, "total_return": 0.6865433819339408, "turnover": 1.9200470300883918, "n_trades": 81}
PARAM_COMBOS_TRIED: 6
STRATEGY IS: {"cagr": 0.08177367917812428, "ann_vol": 0.1596962759521334, "sharpe": 0.5722607698839736, "sharpe_excess": 0.5744429988034264, "max_drawdown": -0.22239488430179577, "total_return": 0.7325427060545664, "turnover": 1.924038851430371, "n_trades": 81}
BENCHMARK IS: {"cagr": 0.12583437656964813, "ann_vol": 0.15425193596800535, "sharpe": 0.8458155356932366, "sharpe_excess": 0.8477268554391891, "max_drawdown": -0.18611090830751742, "total_return": 1.2904088337632178, "turnover": 0.14273382859706238, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.10586483383531742, "ann_vol": 0.19642276962598565, "sharpe": 0.6110120216990419, "sharpe_excess": 0.4971320126858817, "max_drawdown": -0.4261456094054472, "total_return": 1.467617864493299, "turnover": 1.424921876275726, "n_trades": 101}
BENCHMARK OOS: {"cagr": 0.15063677353220029, "ann_vol": 0.1848131073350294, "sharpe": 0.8520820863900191, "sharpe_excess": 0.7309996879012416, "max_drawdown": -0.3372273754869104, "total_return": 2.52365464299151, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.09525064023387309, "ann_vol": 0.18124017981915644, "sharpe": 0.593030306733626, "sharpe_excess": 0.5245324191247047, "max_drawdown": -0.4261456094054473, "total_return": 3.2752533324578437, "turnover": 1.6434716054562641, "n_trades": 182}
BENCHMARK FULL: {"cagr": 0.13970993425336986, "ann_vol": 0.17208201226745254, "sharpe": 0.8463998945945805, "sharpe_excess": 0.7741114821512634, "max_drawdown": -0.33722737548690995, "total_return": 7.070609721438471, "turnover": 0.06249925596123856, "n_trades": 1}
已回测 | 待审查
RESULTS_JSON: {"strategy": "896_topological_portfolio_selection_and_opti", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "oos_start": "2017-01-03"}, "is": {"cagr": 0.08177367917812428, "ann_vol": 0.1596962759521334, "sharpe": 0.5722607698839736, "sharpe_excess": 0.5744429988034264, "max_drawdown": -0.22239488430179577, "total_return": 0.7325427060545664, "turnover": 1.924038851430371, "n_trades": 81}, "oos": {"cagr": 0.10586483383531742, "ann_vol": 0.19642276962598565, "sharpe": 0.6110120216990419, "sharpe_excess": 0.4971320126858817, "max_drawdown": -0.4261456094054472, "total_return": 1.467617864493299, "turnover": 1.424921876275726, "n_trades": 101}, "full": {"cagr": 0.09525064023387309, "ann_vol": 0.18124017981915644, "sharpe": 0.593030306733626, "sharpe_excess": 0.5245324191247047, "max_drawdown": -0.4261456094054473, "total_return": 3.2752533324578437, "turnover": 1.6434716054562641, "n_trades": 182}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12583437656964813, "ann_vol": 0.15425193596800535, "sharpe": 0.8458155356932366, "sharpe_excess": 0.8477268554391891, "max_drawdown": -0.18611090830751742, "total_return": 1.2904088337632178, "turnover": 0.14273382859706238, "n_trades": 1}, "oos": {"cagr": 0.15063677353220029, "ann_vol": 0.1848131073350294, "sharpe": 0.8520820863900191, "sharpe_excess": 0.7309996879012416, "max_drawdown": -0.3372273754869104, "total_return": 2.52365464299151, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13970993425336986, "ann_vol": 0.17208201226745254, "sharpe": 0.8463998945945805, "sharpe_excess": 0.7741114821512634, "max_drawdown": -0.33722737548690995, "total_return": 7.070609721438471, "turnover": 0.06249925596123856, "n_trades": 1}}}
```
