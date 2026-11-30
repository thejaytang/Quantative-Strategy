# backtest_results — 984_optimizing_portfolios_with_pakistan_expo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C396；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/984_optimizing_portfolios_with_pakistan_expo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 17:11:42 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/984_optimizing_portfolios_with_pakistan_expo/logs/run_20261128_171142.log
- 日志 sha256：12342e08767f6cb58098e311b832caa43b54c6055093d35e9a606ce33a279301
- 全样本 n_trades：244
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T16:07:50+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC via yfinance auto_adjust=False; cash distributions handled separately
IS: {"cagr": 0.14508044692759525, "ann_vol": 0.2206164814972091, "sharpe": 0.7262255892482301, "sharpe_excess": 0.7156605622993019, "max_drawdown": -0.31936397833921226, "total_return": 0.31969542739062584, "turnover": 16.346263340448168, "n_trades": 119}
BENCHMARK_IS (same-universe equal weight): {"cagr": 0.12581795054446743, "ann_vol": 0.23481126288785786, "sharpe": 0.6242110225017659, "sharpe_excess": 0.6143148158139591, "max_drawdown": -0.34468549451992736, "total_return": 0.2746390020745768, "turnover": 1.301801162379462, "n_trades": 200}
OOS: {"cagr": -0.032675421698662555, "ann_vol": 0.14476067408043136, "sharpe": -0.15730046916233223, "sharpe_excess": -0.3693099391843173, "max_drawdown": -0.26641134257177246, "total_return": -0.06822222636716224, "turnover": 13.929309515149075, "n_trades": 125}
BENCHMARK_OOS (same-universe equal weight): {"cagr": -0.02810027557017314, "ann_vol": 0.16247050008950217, "sharpe": -0.09444483765133466, "sharpe_excess": -0.28323529430497724, "max_drawdown": -0.27212902143201756, "total_return": -0.058823576066464045, "turnover": 0.3075521971629721, "n_trades": 208}
FULL: {"cagr": 0.05077005340596874, "ann_vol": 0.185876426739655, "sharpe": 0.3603672356069624, "sharpe_excess": 0.27028232051297796, "max_drawdown": -0.31936397833921226, "total_return": 0.2296628672074672, "turnover": 30.275572855597243, "n_trades": 244}
BENCHMARK_FULL (same-universe equal weight): {"cagr": 0.04457085943677064, "ann_vol": 0.2011971209298647, "sharpe": 0.3184663420143624, "sharpe_excess": 0.2352437681187305, "max_drawdown": -0.34468549451992736, "total_return": 0.19966017777876743, "turnover": 1.609353359542434, "n_trades": 408}
ROBUSTNESS (IS ONLY)
lookback_189: {"cagr": 0.13730391882184367, "ann_vol": 0.2199045675225334, "sharpe": 0.6968488528127711, "sharpe_excess": 0.6862618210675935, "max_drawdown": -0.3189963543764863, "total_return": 0.301409158242816, "turnover": 15.673840200314649, "n_trades": 118}
lookback_315: {"cagr": 0.15533579258602925, "ann_vol": 0.22101902297431233, "sharpe": 0.7656821238043967, "sharpe_excess": 0.7551330238547211, "max_drawdown": -0.3189610937347399, "total_return": 0.344010192604973, "turnover": 16.68274828848776, "n_trades": 122}
confidence_925: {"cagr": 0.14891404772965489, "ann_vol": 0.21950534043646466, "sharpe": 0.7440594602905558, "sharpe_excess": 0.7334456161863276, "max_drawdown": -0.3189207079186279, "total_return": 0.32875806757387016, "turnover": 16.080146127553054, "n_trades": 123}
confidence_975: {"cagr": 0.1437285086420348, "ann_vol": 0.22274184716399284, "sharpe": 0.7161187029060209, "sharpe_excess": 0.7056736753105466, "max_drawdown": -0.31865313648454374, "total_return": 0.31650701065627707, "turnover": 17.519790094887146, "n_trades": 119}
double_cost_and_slippage: {"cagr": 0.1359932288431629, "ann_vol": 0.2205597946059232, "sharpe": 0.690212334214842, "sharpe_excess": 0.6796444844913588, "max_drawdown": -0.319901621206395, "total_return": 0.2983399650980296, "turnover": 16.33910119391448, "n_trades": 119}
unfiltered_historical_scenarios: {"cagr": 0.11269046063094401, "ann_vol": 0.22058440972572327, "sharpe": 0.5960990902848798, "sharpe_excess": 0.5855161702741433, "max_drawdown": -0.3246300128885322, "total_return": 0.24439149040346275, "turnover": 9.22557285275587, "n_trades": 111}
PARAM_COMBOS_TRIED: 7
LOOK_AHEAD_SELF_CHECK: signal at close, lagged open quantities, ex-date distributions and split-adjusted prices, fixed default parameters and IS-only sensitivity
已回测
RESULTS_JSON: {"strategy": "984_ optimizing_portfolios_with_pakistan_expo", "data_range": {"start": "2019-11-13", "end": "2024-01-19", "is_end": "2021-11-30", "oos_start": "2021-12-01"}, "is": {"cagr": 0.14508044692759525, "ann_vol": 0.2206164814972091, "sharpe": 0.7262255892482301, "sharpe_excess": 0.7156605622993019, "max_drawdown": -0.31936397833921226, "total_return": 0.31969542739062584, "turnover": 16.346263340448168, "n_trades": 119}, "oos": {"cagr": -0.032675421698662555, "ann_vol": 0.14476067408043136, "sharpe": -0.15730046916233223, "sharpe_excess": -0.3693099391843173, "max_drawdown": -0.26641134257177246, "total_return": -0.06822222636716224, "turnover": 13.929309515149075, "n_trades": 125}, "full": {"cagr": 0.05077005340596874, "ann_vol": 0.185876426739655, "sharpe": 0.3603672356069624, "sharpe_excess": 0.27028232051297796, "max_drawdown": -0.31936397833921226, "total_return": 0.2296628672074672, "turnover": 30.275572855597243, "n_trades": 244}, "benchmark": {"name": "Same-universe equal weight", "is": {"cagr": 0.12581795054446743, "ann_vol": 0.23481126288785786, "sharpe": 0.6242110225017659, "sharpe_excess": 0.6143148158139591, "max_drawdown": -0.34468549451992736, "total_return": 0.2746390020745768, "turnover": 1.301801162379462, "n_trades": 200}, "oos": {"cagr": -0.02810027557017314, "ann_vol": 0.16247050008950217, "sharpe": -0.09444483765133466, "sharpe_excess": -0.28323529430497724, "max_drawdown": -0.27212902143201756, "total_return": -0.058823576066464045, "turnover": 0.3075521971629721, "n_trades": 208}, "full": {"cagr": 0.04457085943677064, "ann_vol": 0.2011971209298647, "sharpe": 0.3184663420143624, "sharpe_excess": 0.2352437681187305, "max_drawdown": -0.34468549451992736, "total_return": 0.19966017777876743, "turnover": 1.609353359542434, "n_trades": 408}}}
```
