# backtest_results — 558_portfolio_optimization_of_indonesian_ban

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C176；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/558_portfolio_optimization_of_indonesian_ban && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:14:49 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/558_portfolio_optimization_of_indonesian_ban/logs/run_20261127_101449.log
- 日志 sha256：07a0771c04f613acf4490459c068af6c89f303b5e2e2169f5c24aa43c700dd89
- 全样本 n_trades：117
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:12:09+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and dividend-adjusted closes
PARAM_COMBOS_TRIED: 6
OFFICIAL_PARAMETERS: {"lookback_sessions": 252, "window_sessions": 90, "risk_aversion": 5, "execution_lag_sessions": 1, "cost_bps": 10, "slippage_bps": 5}
ROBUSTNESS (IS only)
IS_CASE: {"parameters": {"lookback_sessions": 252, "window_sessions": 75, "risk_aversion": 5, "execution_lag_sessions": 1, "cost_bps": 10, "slippage_bps": 5}, "metrics": {"cagr": 0.0725035882681242, "ann_vol": 0.2742454394323065, "sharpe": 0.3919285761200093, "sharpe_excess": 0.36749294710441033, "max_drawdown": -0.45214376798037514, "total_return": 0.8764954898569894, "turnover": 2.738964635538418, "n_trades": 74}}
IS_CASE: {"parameters": {"lookback_sessions": 252, "window_sessions": 105, "risk_aversion": 5, "execution_lag_sessions": 1, "cost_bps": 10, "slippage_bps": 5}, "metrics": {"cagr": 0.0736248687383596, "ann_vol": 0.27813941044669105, "sharpe": 0.39406324678354554, "sharpe_excess": 0.36998000439830553, "max_drawdown": -0.4362652481970787, "total_return": 0.8942103368613761, "turnover": 2.8160143516615856, "n_trades": 54}}
IS_CASE: {"parameters": {"lookback_sessions": 252, "window_sessions": 90, "risk_aversion": 4, "execution_lag_sessions": 1, "cost_bps": 10, "slippage_bps": 5}, "metrics": {"cagr": 0.08791118712016832, "ann_vol": 0.27421886943932355, "sharpe": 0.4441151628191834, "sharpe_excess": 0.4197114300614006, "max_drawdown": -0.43626524819707846, "total_return": 1.1332932537925156, "turnover": 2.2982980383254845, "n_trades": 82}}
IS_CASE: {"parameters": {"lookback_sessions": 252, "window_sessions": 90, "risk_aversion": 6, "execution_lag_sessions": 1, "cost_bps": 10, "slippage_bps": 5}, "metrics": {"cagr": 0.08344751466413514, "ann_vol": 0.27372118329777195, "sharpe": 0.429373045438532, "sharpe_excess": 0.40492203768042456, "max_drawdown": -0.43626524819707835, "total_return": 1.0558652517346223, "turnover": 2.2163511112097014, "n_trades": 96}}
IS_CASE: {"parameters": {"lookback_sessions": 252, "window_sessions": 90, "risk_aversion": 5, "execution_lag_sessions": 1, "cost_bps": 20, "slippage_bps": 10}, "metrics": {"cagr": 0.08095713171407315, "ann_vol": 0.2740690541682758, "sharpe": 0.42079513755419895, "sharpe_excess": 0.3963748944524109, "max_drawdown": -0.4440616616124905, "total_return": 1.013760970305011, "turnover": 2.2738587258495784, "n_trades": 92}}
OFFICIAL RESULTS
IS: {"cagr": 0.08465713819928178, "ann_vol": 0.27402464927654274, "sharpe": 0.4332907086401234, "sharpe_excess": 0.40886828364872013, "max_drawdown": -0.4362652481970781, "total_return": 1.076596938653918, "turnover": 2.2759630084561824, "n_trades": 92}
OOS: {"cagr": 0.2544428967843013, "ann_vol": 0.24369682260100234, "sharpe": 1.0524358162980816, "sharpe_excess": 0.8698285960892679, "max_drawdown": -0.23844804503131212, "total_return": 1.3737868142701979, "turnover": 1.826245974817042, "n_trades": 25}
FULL: {"cagr": 0.1326638604767667, "ann_vol": 0.26534795034496583, "sharpe": 0.6020478137917933, "sharpe_excess": 0.5344849797270952, "max_drawdown": -0.4362652481970781, "total_return": 3.9293984315305224, "turnover": 2.1420373594548767, "n_trades": 117}
BENCHMARK (same universe, equal weights, same schedule and friction)
BENCHMARK_IS: {"cagr": 0.06749758862818855, "ann_vol": 0.2892364360670133, "sharpe": 0.3704494502321661, "sharpe_excess": 0.347249220893165, "max_drawdown": -0.5034358289517646, "total_return": 0.7991898395856418, "turnover": 0.38060349089530476, "n_trades": 432}
BENCHMARK_OOS: {"cagr": 0.258531472874413, "ann_vol": 0.23570571056606124, "sharpe": 1.0940087210554512, "sharpe_excess": 0.9050701122313985, "max_drawdown": -0.2651793722118774, "total_return": 1.4034266869468377, "turnover": 0.2700679085685188, "n_trades": 184}
BENCHMARK_FULL: {"cagr": 0.12113716394375773, "ann_vol": 0.2743873577640866, "sharpe": 0.5540738561749767, "sharpe_excess": 0.4886670368028275, "max_drawdown": -0.5034358289517646, "total_return": 3.3242208753437392, "turnover": 0.34768601503040203, "n_trades": 616}
RESULTS_JSON: {"strategy": "558_ portfolio_optimization_of_indonesian_ban", "data_range": {"start": "2014-01-02", "end": "2026-10-30"}, "is": {"cagr": 0.08465713819928178, "ann_vol": 0.27402464927654274, "sharpe": 0.4332907086401234, "sharpe_excess": 0.40886828364872013, "max_drawdown": -0.4362652481970781, "total_return": 1.076596938653918, "turnover": 2.2759630084561824, "n_trades": 92}, "oos": {"cagr": 0.2544428967843013, "ann_vol": 0.24369682260100234, "sharpe": 1.0524358162980816, "sharpe_excess": 0.8698285960892679, "max_drawdown": -0.23844804503131212, "total_return": 1.3737868142701979, "turnover": 1.826245974817042, "n_trades": 25}, "full": {"cagr": 0.1326638604767667, "ann_vol": 0.26534795034496583, "sharpe": 0.6020478137917933, "sharpe_excess": 0.5344849797270952, "max_drawdown": -0.4362652481970781, "total_return": 3.9293984315305224, "turnover": 2.1420373594548767, "n_trades": 117}, "benchmark": {"cagr": 0.12113716394375773, "ann_vol": 0.2743873577640866, "sharpe": 0.5540738561749767, "sharpe_excess": 0.4886670368028275, "max_drawdown": -0.5034358289517646, "total_return": 3.3242208753437392, "turnover": 0.34768601503040203, "n_trades": 616}}
```
