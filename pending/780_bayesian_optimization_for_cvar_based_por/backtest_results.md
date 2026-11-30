# backtest_results — 780_bayesian_optimization_for_cvar_based_por

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C317；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/780_bayesian_optimization_for_cvar_based_por && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:50:09 CET；耗时：20s；退出码：0
- 日志路径：/workspace/investment-system/strategies/780_bayesian_optimization_for_cvar_based_por/logs/run_20261127_195009.log
- 日志 sha256：12dcf46763e03b165942c1952e68dada327bee5beaabb112cafae7f059a7980f
- 全样本 n_trades：682
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:45:07+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at open
ROBUSTNESS (IS ONLY)
BASELINE_IS: {"cagr": 0.020220628913247163, "ann_vol": 0.023237582608524585, "sharpe": 0.8731385210340215, "sharpe_excess": 0.8535584702628491, "max_drawdown": -0.038743441149684865, "total_return": 0.17340870228289518, "turnover": 3.4585211930633233, "n_trades": 408}
confidence=0.925: {"cagr": 0.022313671861951434, "ann_vol": 0.023214174534169806, "sharpe": 0.9622882464385253, "sharpe_excess": 0.9424034384444572, "max_drawdown": -0.03826721994302085, "total_return": 0.1927769928752241, "turnover": 3.392410528602336, "n_trades": 411}
confidence=0.975: {"cagr": 0.017419523019775562, "ann_vol": 0.024022585055060813, "sharpe": 0.7309229338568672, "sharpe_excess": 0.7113825342812974, "max_drawdown": -0.04419599346192027, "total_return": 0.14791901274662989, "turnover": 3.6168032716614826, "n_trades": 407}
minimum_annual_return=0.03: {"cagr": 0.013476834255094383, "ann_vol": 0.018479154283877187, "sharpe": 0.7336881066942865, "sharpe_excess": 0.7073750670121297, "max_drawdown": -0.035327076417175696, "total_return": 0.11286221522709483, "turnover": 2.9794931645747695, "n_trades": 394}
minimum_annual_return=0.05: {"cagr": 0.02343386132784242, "ann_vol": 0.028110176857884445, "sharpe": 0.8381205588199327, "sharpe_excess": 0.821476079416943, "max_drawdown": -0.049240111148472265, "total_return": 0.2032572751736872, "turnover": 3.9944553832096505, "n_trades": 416}
execution_cost_multiplier=3.0: {"cagr": 0.016697625022447538, "ann_vol": 0.02338075959393555, "sharpe": 0.7199757800449715, "sharpe_excess": 0.6998468839424422, "max_drawdown": -0.040769819114845784, "total_return": 0.14142887733512777, "turnover": 3.4575181635799956, "n_trades": 408}
EXACT_LP_IS_MEAN_BO_CVAR_GAP_BPS: 1.0948630414362093
exact_linear_program: {"cagr": 0.020747379002091337, "ann_vol": 0.02305431126651504, "sharpe": 0.9022873732854636, "sharpe_excess": 0.882692663966301, "max_drawdown": -0.04457922260289904, "total_return": 0.17825697039499655, "turnover": 3.1555354688301827, "n_trades": 387}
PARAM_COMBOS_TRIED: 7
LOOKAHEAD_SELF_CHECK: lagged close-only signal window | opening bars size fills | ex-date actions and split-adjusted OHLC | IS prefixes match and variants end in IS
MONTHLY_REBALANCE_EVENTS: 192
INFEASIBLE_FLOOR_FALLBACKS: 6
BENCHMARK_DEFINITION: SPY buy and hold with initial opening fee and slippage
BENCHMARK_IS: {"cagr": 0.1371447086871065, "ann_vol": 0.14627043100611256, "sharpe": 0.9521330344447807, "sharpe_excess": 0.9475673021435426, "max_drawdown": -0.18611090830751553, "total_return": 1.7916528133085863, "turnover": 0.1251237272570868, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.14249796920326285, "ann_vol": 0.19456235969308924, "sharpe": 0.7824068872843423, "sharpe_excess": 0.6574714726221578, "max_drawdown": -0.33722737548691073, "total_return": 1.8953133239047792, "turnover": 0.0, "n_trades": 0}
IS: {"cagr": 0.020220628913247163, "ann_vol": 0.023237582608524585, "sharpe": 0.8731385210340215, "sharpe_excess": 0.8535584702628491, "max_drawdown": -0.038743441149684865, "total_return": 0.17340870228289518, "turnover": 3.4585211930633233, "n_trades": 408}
OOS: {"cagr": 0.015027886925523815, "ann_vol": 0.02491872174797141, "sharpe": 0.6110686164181193, "sharpe_excess": -0.3643791632672054, "max_drawdown": -0.09712447613041575, "total_return": 0.1264067976543557, "turnover": 2.071950652655773, "n_trades": 274}
FULL: {"cagr": 0.017622236160083293, "ann_vol": 0.024089935494727776, "sharpe": 0.7372206026271093, "sharpe_excess": 0.2227720257794651, "max_drawdown": -0.09712447613041597, "total_return": 0.32173553867821614, "turnover": 2.765580498043546, "n_trades": 682}
BENCHMARK: {"cagr": 0.13981686585861897, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610593, "sharpe_excess": 0.7744895517011835, "max_drawdown": -0.33722737548691073, "total_return": 7.08270958608864, "turnover": 0.06259295799416394, "n_trades": 1}
STATUS: 已回测 / pending review
RESULTS_JSON: {"strategy": "780_bayesian_optimization_for_cvar_based_por", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.020220628913247163, "ann_vol": 0.023237582608524585, "sharpe": 0.8731385210340215, "sharpe_excess": 0.8535584702628491, "max_drawdown": -0.038743441149684865, "total_return": 0.17340870228289518, "turnover": 3.4585211930633233, "n_trades": 408}, "oos": {"cagr": 0.015027886925523815, "ann_vol": 0.02491872174797141, "sharpe": 0.6110686164181193, "sharpe_excess": -0.3643791632672054, "max_drawdown": -0.09712447613041575, "total_return": 0.1264067976543557, "turnover": 2.071950652655773, "n_trades": 274}, "full": {"cagr": 0.017622236160083293, "ann_vol": 0.024089935494727776, "sharpe": 0.7372206026271093, "sharpe_excess": 0.2227720257794651, "max_drawdown": -0.09712447613041597, "total_return": 0.32173553867821614, "turnover": 2.765580498043546, "n_trades": 682}, "benchmark": {"cagr": 0.13981686585861897, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610593, "sharpe_excess": 0.7744895517011835, "max_drawdown": -0.33722737548691073, "total_return": 7.08270958608864, "turnover": 0.06259295799416394, "n_trades": 1}}
```
