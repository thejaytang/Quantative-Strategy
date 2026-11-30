# backtest_results — 835_breaking_the_dimensional_barrier_for_con

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C444；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/835_breaking_the_dimensional_barrier_for_con && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 03:59:54 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/835_breaking_the_dimensional_barrier_for_con/logs/run_20261128_035954.log
- 日志 sha256：c3786f491d5cf6c225a577b48cc836f2b0e53e16c49ce4d798dd23524ae71664
- 全样本 n_trades：2112
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T02:56:48+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; cash distributions accrued separately; no backward dividend adjustment
ROBUSTNESS (IS ONLY)
barrier=0.001: {"cagr": 0.057968180985625395, "ann_vol": 0.09737947677114256, "sharpe": 0.6275440103089315, "sharpe_excess": 0.58497397318949, "max_drawdown": -0.1689954036594835, "total_return": 0.857408069573147, "turnover": 3.8479232879616574, "n_trades": 1452}
barrier=0.0015: {"cagr": 0.05795365489697102, "ann_vol": 0.09539227850606588, "sharpe": 0.6384621240748478, "sharpe_excess": 0.5949860970591238, "max_drawdown": -0.1699496728904426, "total_return": 0.857127864465054, "turnover": 3.6281163983145728, "n_trades": 1452}
barrier=0.003: {"cagr": 0.057106851313502904, "ann_vol": 0.09067132884472946, "sharpe": 0.6580201200645334, "sharpe_excess": 0.612234688802743, "max_drawdown": -0.17148077113825444, "total_return": 0.8408594605728994, "turnover": 3.110902248887112, "n_trades": 1452}
friction_multiplier=2.0: {"cagr": 0.05413585546614419, "ann_vol": 0.09365083507131912, "sharpe": 0.6099636499161591, "sharpe_excess": 0.5656910094777701, "max_drawdown": -0.1709374796958374, "total_return": 0.7848012623235507, "turnover": 3.4340360098876355, "n_trades": 1452}
IS STRATEGY 2010-01-04 to 2020-12-31: {"cagr": 0.057761223977217835, "ann_vol": 0.0936397623281448, "sharpe": 0.6466967433239547, "sharpe_excess": 0.6023906008095918, "max_drawdown": -0.17069762345084594, "total_return": 0.8534195379106375, "turnover": 3.4348172399050707, "n_trades": 1452}
IS BENCHMARK: {"cagr": 0.10541133075961451, "ann_vol": 0.09270627474832718, "sharpe": 1.1276829268653474, "sharpe_excess": 1.0822472195846946, "max_drawdown": -0.1880620913019364, "total_return": 2.007771841006459, "turnover": 0.3198621150924851, "n_trades": 264}
OOS STRATEGY 2021-01-04 to 2025-12-31: {"cagr": 0.11628288850007551, "ann_vol": 0.09920211782485075, "sharpe": 1.1587443816507246, "sharpe_excess": 0.8500946318065007, "max_drawdown": -0.11341055019734847, "total_return": 0.7295114252300188, "turnover": 2.961124475484921, "n_trades": 660}
OOS BENCHMARK: {"cagr": 0.07817618298172468, "ann_vol": 0.108447252602594, "sharpe": 0.7483077435519858, "sharpe_excess": 0.46587832870860996, "max_drawdown": -0.2116903203263082, "total_return": 0.45478918600311347, "turnover": 0.18367002111886155, "n_trades": 120}
FULL STRATEGY 2010-01-04 to 2025-12-31: {"cagr": 0.07567588680302495, "ann_vol": 0.0954101705184792, "sharpe": 0.8124989518192174, "sharpe_excess": 0.6825315320922454, "max_drawdown": -0.17069762345084594, "total_return": 2.2055102665609634, "turnover": 3.28708254324819, "n_trades": 2112}
FULL BENCHMARK: {"cagr": 0.09684424848001183, "ann_vol": 0.09787624715111554, "sharpe": 0.9935813552738767, "sharpe_excess": 0.8664260655672557, "max_drawdown": -0.21169032032630908, "total_return": 3.3756739482608777, "turnover": 0.2773866981101547, "n_trades": 384}
LOOK_AHEAD_CHECK: Month-end public closes and ex-date distributions only; lagged open sizing; split-adjusted ratios and delayed distribution cash; IS-only sensitivity and identical IS targets with and without OOS rows.
PARAM_COMBOS_TRIED: 5
STATUS: 已回测 · 待审
RESULTS_JSON: {"strategy": "835_ breaking_the_dimensional_barrier_for_con", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.057761223977217835, "ann_vol": 0.0936397623281448, "sharpe": 0.6466967433239547, "sharpe_excess": 0.6023906008095918, "max_drawdown": -0.17069762345084594, "total_return": 0.8534195379106375, "turnover": 3.4348172399050707, "n_trades": 1452}, "oos": {"cagr": 0.11628288850007551, "ann_vol": 0.09920211782485075, "sharpe": 1.1587443816507246, "sharpe_excess": 0.8500946318065007, "max_drawdown": -0.11341055019734847, "total_return": 0.7295114252300188, "turnover": 2.961124475484921, "n_trades": 660}, "full": {"cagr": 0.07567588680302495, "ann_vol": 0.0954101705184792, "sharpe": 0.8124989518192174, "sharpe_excess": 0.6825315320922454, "max_drawdown": -0.17069762345084594, "total_return": 2.2055102665609634, "turnover": 3.28708254324819, "n_trades": 2112}, "benchmark": {"weights": {"SPY": 0.6, "IEF": 0.4}, "cagr": 0.09684424848001183, "ann_vol": 0.09787624715111554, "sharpe": 0.9935813552738767, "sharpe_excess": 0.8664260655672557, "max_drawdown": -0.21169032032630908, "total_return": 3.3756739482608777, "turnover": 0.2773866981101547, "n_trades": 384}}
```
