# backtest_results — 566_covariance_aware_simplex_projection_for

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C172；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/566_covariance_aware_simplex_projection_for && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 11:07:08 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/566_covariance_aware_simplex_projection_for/logs/run_20261127_110708.log
- 日志 sha256：6b670ca06bcd16d9541142e94314fd8a834b6b22ce95de0a2d07fe38c9ba3060
- 全样本 n_trades：939
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T10:04:29+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return closes (splits and distributions)
RISK_FREE_PROXY: BIL adjusted close-to-close returns
ROBUSTNESS (IS only)
{"override": {"lookback_sessions": 210}, "is": {"cagr": 0.08733843186416168, "ann_vol": 0.1767283940304914, "sharpe": 0.5623156333906912, "sharpe_excess": 0.4697055043599639, "max_drawdown": -0.26056545651051777, "total_return": 0.39691616998971413, "turnover": 3.3087848706612535, "n_trades": 782}}
{"override": {"lookback_sessions": 294}, "is": {"cagr": 0.06000957522294992, "ann_vol": 0.1780135450985003, "sharpe": 0.4166321381628661, "sharpe_excess": 0.32470626864125407, "max_drawdown": -0.2722668771706894, "total_return": 0.26193876645245506, "turnover": 2.7690102239301186, "n_trades": 773}}
{"override": {"cardinality": 12}, "is": {"cagr": 0.0627064361037688, "ann_vol": 0.17645009382350652, "sharpe": 0.4330955084137113, "sharpe_excess": 0.340378289222576, "max_drawdown": -0.2662241938044776, "total_return": 0.2748045762603748, "turnover": 2.718058987149091, "n_trades": 615}}
{"override": {"cardinality": 18}, "is": {"cagr": 0.07643862418484093, "ann_vol": 0.17845951044117703, "sharpe": 0.5021484744617424, "sharpe_excess": 0.41043449712222924, "max_drawdown": -0.26717599525484714, "total_return": 0.34184764045882354, "turnover": 2.5898994232377506, "n_trades": 911}}
{"override": {"projection": "euclidean"}, "is": {"cagr": 0.09162114561642198, "ann_vol": 0.1806375066574577, "sharpe": 0.5758862981886345, "sharpe_excess": 0.48522664841078883, "max_drawdown": -0.26611593586939963, "total_return": 0.41901047260858637, "turnover": 2.149050120208197, "n_trades": 766}}
IS: {"cagr": 0.07143990681852674, "ann_vol": 0.17809231200420758, "sharpe": 0.47670250098626876, "sharpe_excess": 0.3848037958180644, "max_drawdown": -0.2641269156651199, "total_return": 0.3171445293389641, "turnover": 2.7339520241365594, "n_trades": 766}
OOS: {"cagr": 0.27431273350705365, "ann_vol": 0.093588182637254, "sharpe": 2.6379858936024796, "sharpe_excess": 2.1020016810545434, "max_drawdown": -0.05053739587898509, "total_return": 0.24882913125076112, "turnover": 2.5849380978198804, "n_trades": 173}
FULL: {"cagr": 0.10670285857329698, "ann_vol": 0.16563482234008178, "sharpe": 0.6951852999058472, "sharpe_excess": 0.5575967579932655, "max_drawdown": -0.2641269156651199, "total_return": 0.6448884583060672, "turnover": 2.7061248479205915, "n_trades": 939}
BENCHMARK: SPY buy and hold from the first official fill
BENCHMARK_IS: {"cagr": 0.1173515394369764, "ann_vol": 0.22615858415377163, "sharpe": 0.6043435359006815, "sharpe_excess": 0.5320078686132932, "max_drawdown": -0.33717270361192986, "total_return": 0.5573164379941222, "turnover": 0.2503718319766558, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.3086631834864262, "ann_vol": 0.12391551997816698, "sharpe": 2.2337965308012055, "sharpe_excess": 1.8232384707716969, "max_drawdown": -0.08405638566240659, "total_return": 0.27965302473818787, "turnover": 0.0, "n_trades": 0}
BENCHMARK_FULL: {"cagr": 0.15082012246056786, "ann_vol": 0.21084999837431023, "sharpe": 0.772324593668203, "sharpe_excess": 0.6641963492149986, "max_drawdown": -0.33717270361192986, "total_return": 0.9928246903536784, "turnover": 0.2036168657789133, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "566_ covariance_aware_simplex_projection_for", "data_range": {"start": "2020-01-02", "end": "2024-11-29"}, "is": {"cagr": 0.07143990681852674, "ann_vol": 0.17809231200420758, "sharpe": 0.47670250098626876, "sharpe_excess": 0.3848037958180644, "max_drawdown": -0.2641269156651199, "total_return": 0.3171445293389641, "turnover": 2.7339520241365594, "n_trades": 766}, "oos": {"cagr": 0.27431273350705365, "ann_vol": 0.093588182637254, "sharpe": 2.6379858936024796, "sharpe_excess": 2.1020016810545434, "max_drawdown": -0.05053739587898509, "total_return": 0.24882913125076112, "turnover": 2.5849380978198804, "n_trades": 173}, "full": {"cagr": 0.10670285857329698, "ann_vol": 0.16563482234008178, "sharpe": 0.6951852999058472, "sharpe_excess": 0.5575967579932655, "max_drawdown": -0.2641269156651199, "total_return": 0.6448884583060672, "turnover": 2.7061248479205915, "n_trades": 939}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.1173515394369764, "ann_vol": 0.22615858415377163, "sharpe": 0.6043435359006815, "sharpe_excess": 0.5320078686132932, "max_drawdown": -0.33717270361192986, "total_return": 0.5573164379941222, "turnover": 0.2503718319766558, "n_trades": 1}, "oos": {"cagr": 0.3086631834864262, "ann_vol": 0.12391551997816698, "sharpe": 2.2337965308012055, "sharpe_excess": 1.8232384707716969, "max_drawdown": -0.08405638566240659, "total_return": 0.27965302473818787, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.15082012246056786, "ann_vol": 0.21084999837431023, "sharpe": 0.772324593668203, "sharpe_excess": 0.6641963492149986, "max_drawdown": -0.33717270361192986, "total_return": 0.9928246903536784, "turnover": 0.2036168657789133, "n_trades": 1}}}
```
