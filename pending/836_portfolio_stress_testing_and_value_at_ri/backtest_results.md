# backtest_results — 836_portfolio_stress_testing_and_value_at_ri

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C447；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/836_portfolio_stress_testing_and_value_at_ri && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:09:47 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/836_portfolio_stress_testing_and_value_at_ri/logs/run_20261128_040947.log
- 日志 sha256：9c2e30f1812fa9c84a5e6aefb7eae9587d72f39d771f0ae7a68113cb2f9dfdd0
- 全样本 n_trades：1440
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:01:08+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted bars; forward cash-distribution total-return adjustment
DATE RANGE: 2012-01-03 to 2025-12-31
IS_END: 2018-12-31  OOS_START: 2019-01-02
REGIME_FIT_LIMIT_HITS: 0/731
IS: {"cagr": 0.09281620178217764, "ann_vol": 0.10589682256753923, "sharpe": 0.8913402351921136, "sharpe_excess": 0.8609285870315243, "max_drawdown": -0.1536346439284011, "total_return": 0.858737310576227, "turnover": 0.69943233178067, "n_trades": 714}
RISK_FORECAST_IS: {"mean_target_equity_weight": 0.8122202942411779, "var_forecasts": 363, "var_breach_rate": 0.05234159779614325, "stress_forecasts": 356, "stress_breach_rate": 0.05056179775280899}
OOS: {"cagr": 0.08539246991031302, "ann_vol": 0.13836776887853572, "sharpe": 0.6620603429011, "sharpe_excess": 0.4791989192252027, "max_drawdown": -0.3089264944300173, "total_return": 0.7723225365871924, "turnover": 1.0691814618926976, "n_trades": 726}
RISK_FORECAST_OOS: {"mean_target_equity_weight": 0.6609598116310231, "var_forecasts": 363, "var_breach_rate": 0.05785123966942149, "stress_forecasts": 356, "stress_breach_rate": 0.05898876404494382}
FULL: {"cagr": 0.08909801047029897, "ann_vol": 0.12318921314502629, "sharpe": 0.7549277509576375, "sharpe_excess": 0.6392368879337857, "max_drawdown": -0.3089264944300174, "total_return": 2.2942820251296823, "turnover": 0.8843068968366837, "n_trades": 1440}
RISK_FORECAST_FULL: {"mean_target_equity_weight": 0.736693514278515, "var_forecasts": 729, "var_breach_rate": 0.05486968449931413, "stress_forecasts": 722, "stress_breach_rate": 0.06371191135734072}
BENCHMARK_SPY_IS: {"cagr": 0.12321267519431212, "ann_vol": 0.12829829062152748, "sharpe": 0.970079824492134, "sharpe_excess": 0.9448168601916476, "max_drawdown": -0.1934890707801502, "total_return": 1.2512980025295657, "turnover": 0.143110263050293, "n_trades": 1}
BENCHMARK_SPY_OOS: {"cagr": 0.17223660220534986, "ann_vol": 0.19775763939912466, "sharpe": 0.9029496676711223, "sharpe_excess": 0.7749497860863024, "max_drawdown": -0.33717263923504426, "total_return": 2.0339712691843097, "turnover": 0.0, "n_trades": 0}
BENCHMARK_SPY_FULL: {"cagr": 0.14746285775347112, "ann_vol": 0.16667116477266827, "sharpe": 0.909049800056744, "sharpe_excess": 0.8234979997501283, "max_drawdown": -0.3371726392350439, "total_return": 5.830373458046779, "turnover": 0.0715551315251465, "n_trades": 1}
ROBUSTNESS (IS ONLY)
fit_sessions=630: {"cagr": 0.09284846608036768, "ann_vol": 0.10590588684122056, "sharpe": 0.8915518399720569, "sharpe_excess": 0.8611428746743881, "max_drawdown": -0.15363464392840165, "total_return": 0.8591206148010566, "turnover": 0.6993054941019833, "n_trades": 714}
REGIME_FIT_LIMIT_HITS fit_sessions=630: 0/366
fit_sessions=882: {"cagr": 0.09281620178217764, "ann_vol": 0.10589682256753923, "sharpe": 0.8913402351921136, "sharpe_excess": 0.8609285870315243, "max_drawdown": -0.1536346439284011, "total_return": 0.858737310576227, "turnover": 0.69943233178067, "n_trades": 714}
REGIME_FIT_LIMIT_HITS fit_sessions=882: 0/366
unconditional empirical tails: {"cagr": 0.09288157360063676, "ann_vol": 0.10591579498066511, "sharpe": 0.8917644500192962, "sharpe_excess": 0.8613595402301018, "max_drawdown": -0.1536346439284001, "total_return": 0.8595140070207454, "turnover": 0.7002567353668123, "n_trades": 714}
costs x2: {"cagr": 0.0924340982750338, "ann_vol": 0.10589757392573668, "sharpe": 0.8880312431920584, "sharpe_excess": 0.8576228830920086, "max_drawdown": -0.15380032577754266, "total_return": 0.8542030161134757, "turnover": 0.699346794779005, "n_trades": 714}
IS_CONDITIONING_TARGET_CHANGES: 3/366 (absolute weight difference > 1e-6)
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "836_portfolio_stress_testing_and_value_at_ri", "data_range": ["2012-01-03", "2025-12-31"], "is": {"cagr": 0.09281620178217764, "ann_vol": 0.10589682256753923, "sharpe": 0.8913402351921136, "sharpe_excess": 0.8609285870315243, "max_drawdown": -0.1536346439284011, "total_return": 0.858737310576227, "turnover": 0.69943233178067, "n_trades": 714}, "oos": {"cagr": 0.08539246991031302, "ann_vol": 0.13836776887853572, "sharpe": 0.6620603429011, "sharpe_excess": 0.4791989192252027, "max_drawdown": -0.3089264944300173, "total_return": 0.7723225365871924, "turnover": 1.0691814618926976, "n_trades": 726}, "full": {"cagr": 0.08909801047029897, "ann_vol": 0.12318921314502629, "sharpe": 0.7549277509576375, "sharpe_excess": 0.6392368879337857, "max_drawdown": -0.3089264944300174, "total_return": 2.2942820251296823, "turnover": 0.8843068968366837, "n_trades": 1440}, "benchmark": {"cagr": 0.14746285775347112, "ann_vol": 0.16667116477266827, "sharpe": 0.909049800056744, "sharpe_excess": 0.8234979997501283, "max_drawdown": -0.3371726392350439, "total_return": 5.830373458046779, "turnover": 0.0715551315251465, "n_trades": 1}}
```
