# backtest_results — 564_large_scale_portfolio_optimization_probl

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C170；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/564_large_scale_portfolio_optimization_probl && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:59:09 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/564_large_scale_portfolio_optimization_probl/logs/run_20261127_105909.log
- 日志 sha256：2c2770f941fd580fd217e7455966f84733cac26abbb774636d6b8433cc495e5c
- 全样本 n_trades：1711
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:57:12+00:00
PRICE_ADJUSTMENT: yfinance Adj Close (auto_adjust=False), split- and distribution-adjusted total return
OFFICIAL_PARAMETERS: {"lookback_sessions": 252, "liquidity_sessions": 20, "liquid_universe_size": 50, "cardinality": 10, "min_weight": 0.01, "max_weight": 0.99, "risk_aversion": 5.0, "signal_lag_sessions": 1, "cost_bps": 5.0, "slippage_bps": 5.0, "max_stale_sessions": 5}
ROBUSTNESS (IS ONLY through 2020-12-31):
ROBUSTNESS_cardinality_8: {"cagr": 0.38076231560279505, "ann_vol": 0.3669511476997983, "sharpe": 1.0616507227516347, "sharpe_excess": 1.0393402449340063, "max_drawdown": -0.4066164770215738, "total_return": 5.920819551936288, "turnover": 9.505778447706014, "n_trades": 756}
ROBUSTNESS_cardinality_12: {"cagr": 0.3579206266010848, "ann_vol": 0.36606970082569235, "sharpe": 1.0181712105200098, "sharpe_excess": 0.9958418443818644, "max_drawdown": -0.4665319778010283, "total_return": 5.262086063706736, "turnover": 8.780951149477001, "n_trades": 1094}
ROBUSTNESS_risk_aversion_3: {"cagr": 0.45710706280280267, "ann_vol": 0.418160428597687, "sharpe": 1.1092034698105067, "sharpe_excess": 1.0896101556920865, "max_drawdown": -0.5408472716879054, "total_return": 8.556525083570254, "turnover": 8.906347254377797, "n_trades": 920}
ROBUSTNESS_risk_aversion_7: {"cagr": 0.2478396657105073, "ann_vol": 0.33202157273164035, "sharpe": 0.831619195264336, "sharpe_excess": 0.8070685916318544, "max_drawdown": -0.46503475159976837, "total_return": 2.771995252247417, "turnover": 9.886011769632972, "n_trades": 920}
ROBUSTNESS_lookback_189: {"cagr": 0.24010331487282777, "ann_vol": 0.3888203787735881, "sharpe": 0.7476871148327436, "sharpe_excess": 0.7267030623369846, "max_drawdown": -0.5480992163270706, "total_return": 2.633928230579354, "turnover": 11.53250464930711, "n_trades": 937}
ROBUSTNESS_higher_friction: {"cagr": 0.3342442735429656, "ann_vol": 0.3668266184848267, "sharpe": 0.9686446319592644, "sharpe_excess": 0.9463727697495711, "max_drawdown": -0.49836229416313416, "total_return": 4.635275066618359, "turnover": 9.141814026282136, "n_trades": 920}
EXECUTION: 0 skipped fills, 0 stale stock marks
IS: {"cagr": 0.3465113956006729, "ann_vol": 0.3668774036033701, "sharpe": 0.9935280689406555, "sharpe_excess": 0.9712472096312724, "max_drawdown": -0.48918363725186575, "total_return": 4.953158712640465, "turnover": 9.145830536940709, "n_trades": 920}
OOS: {"cagr": 0.1328592586169477, "ann_vol": 0.27818406613572755, "sharpe": 0.5873557535327438, "sharpe_excess": 0.47721975057986127, "max_drawdown": -0.41888336968916373, "total_return": 0.8612506919396496, "turnover": 10.635749134651556, "n_trades": 791}
FULL: {"cagr": 0.24498835277765596, "ann_vol": 0.3296099294521755, "sharpe": 0.8290242157337947, "sharpe_excess": 0.7732938262215271, "max_drawdown": -0.48918363725186575, "total_return": 10.080320773128618, "turnover": 9.821842048194187, "n_trades": 1711}
BENCHMARK: SPY buy and hold, with entry cost and slippage
BENCHMARK_IS: {"cagr": 0.12661549889669654, "ann_vol": 0.18335330500563118, "sharpe": 0.7425602141676784, "sharpe_excess": 0.6988166306208243, "max_drawdown": -0.33717286856294393, "total_return": 1.043849297407272, "turnover": 0.16661035853623546, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.14396139812573683, "ann_vol": 0.17116060632513944, "sharpe": 0.8713403893197814, "sharpe_excess": 0.692214853666769, "max_drawdown": -0.24496407605377324, "total_return": 0.9538800273007735, "turnover": 0.0, "n_trades": 0}
BENCHMARK_FULL: {"cagr": 0.13445290888200523, "ann_vol": 0.1778934604377467, "sharpe": 0.7984776992877368, "sharpe_excess": 0.6956530717964144, "max_drawdown": -0.33717286856294393, "total_return": 2.993436321016791, "turnover": 0.09101527539705416, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "564_ large_scale_portfolio_optimization_probl", "data_range": {"start": "2015-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.3465113956006729, "ann_vol": 0.3668774036033701, "sharpe": 0.9935280689406555, "sharpe_excess": 0.9712472096312724, "max_drawdown": -0.48918363725186575, "total_return": 4.953158712640465, "turnover": 9.145830536940709, "n_trades": 920}, "oos": {"cagr": 0.1328592586169477, "ann_vol": 0.27818406613572755, "sharpe": 0.5873557535327438, "sharpe_excess": 0.47721975057986127, "max_drawdown": -0.41888336968916373, "total_return": 0.8612506919396496, "turnover": 10.635749134651556, "n_trades": 791}, "full": {"cagr": 0.24498835277765596, "ann_vol": 0.3296099294521755, "sharpe": 0.8290242157337947, "sharpe_excess": 0.7732938262215271, "max_drawdown": -0.48918363725186575, "total_return": 10.080320773128618, "turnover": 9.821842048194187, "n_trades": 1711}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12661549889669654, "ann_vol": 0.18335330500563118, "sharpe": 0.7425602141676784, "sharpe_excess": 0.6988166306208243, "max_drawdown": -0.33717286856294393, "total_return": 1.043849297407272, "turnover": 0.16661035853623546, "n_trades": 1}, "oos": {"cagr": 0.14396139812573683, "ann_vol": 0.17116060632513944, "sharpe": 0.8713403893197814, "sharpe_excess": 0.692214853666769, "max_drawdown": -0.24496407605377324, "total_return": 0.9538800273007735, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13445290888200523, "ann_vol": 0.1778934604377467, "sharpe": 0.7984776992877368, "sharpe_excess": 0.6956530717964144, "max_drawdown": -0.33717286856294393, "total_return": 2.993436321016791, "turnover": 0.09101527539705416, "n_trades": 1}}}
```
