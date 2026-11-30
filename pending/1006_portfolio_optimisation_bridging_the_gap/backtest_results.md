# backtest_results — 1006_portfolio_optimisation_bridging_the_gap

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C425；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1006_portfolio_optimisation_bridging_the_gap && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:13:18 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1006_portfolio_optimisation_bridging_the_gap/logs/run_20261129_001318.log
- 日志 sha256：db1c3d372d15d6f725e891d71ad0d77867324c69ae3e3c6c74d2f6374285dba6
- 全样本 n_trades：527
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:08:30+00:00
PRICE_ADJUSTMENT: Yahoo Finance unadjusted-for-dividends daily OHLC; split factors reversed for share sizing; ex-date cash distributions
ROBUSTNESS: IS only
{"parameters": {"lookback_sessions": 224}, "is": {"cagr": 0.030825584807478323, "ann_vol": 0.09833978556577623, "sharpe": 0.35802734645704976, "sharpe_excess": 0.3200295255690825, "max_drawdown": -0.189757834643548, "total_return": 0.19951722870804733, "turnover": 4.527765831611641, "n_trades": 264}}
{"parameters": {"lookback_sessions": 280}, "is": {"cagr": 0.03454081438781942, "ann_vol": 0.09640279108747613, "sharpe": 0.40058513889016123, "sharpe_excess": 0.3618213117045736, "max_drawdown": -0.2126372529138728, "total_return": 0.22565637733794275, "turnover": 4.621385640482206, "n_trades": 292}}
{"parameters": {"cost_bps": 15, "slippage_bps": 6}, "is": {"cagr": 0.027154299502562873, "ann_vol": 0.09785124729390067, "sharpe": 0.3228669247114812, "sharpe_excess": 0.2846811940107508, "max_drawdown": -0.19659846246486112, "total_return": 0.1741451365119846, "turnover": 4.501896055587878, "n_trades": 280}}
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.033698305375638116, "ann_vol": 0.09776642748498329, "sharpe": 0.3880276925001382, "sharpe_excess": 0.3497976278566994, "max_drawdown": -0.19175306005768034, "total_return": 0.21968754577492344, "turnover": 4.503534461669082, "n_trades": 280}
OOS: {"cagr": 0.07887504529247069, "ann_vol": 0.11820291860307434, "sharpe": 0.701571120948955, "sharpe_excess": 0.556956440244247, "max_drawdown": -0.19293961300937668, "total_return": 0.46081111102363526, "turnover": 4.416956285478809, "n_trades": 247}
FULL: {"cagr": 0.05399082681084311, "ann_vol": 0.10752608635468919, "sharpe": 0.5429741592128402, "sharpe_excess": 0.4517768099663224, "max_drawdown": -0.19293961300937756, "total_return": 0.7817331188451544, "turnover": 4.464186432172202, "n_trades": 527}
BENCHMARK SPY: {"cagr": 0.12530780292955557, "ann_vol": 0.1556736490039035, "sharpe": 0.8366651134019413, "sharpe_excess": 0.7735410019517008, "max_drawdown": -0.3082276334986923, "total_return": 2.6573860377606673, "turnover": 0.09097013041153396, "n_trades": 1}
RESULTS_JSON: {"strategy": "1006_ portfolio_optimisation_bridging_the_gap", "data_range": ["2013-01-02", "2023-12-29"], "is": {"cagr": 0.033698305375638116, "ann_vol": 0.09776642748498329, "sharpe": 0.3880276925001382, "sharpe_excess": 0.3497976278566994, "max_drawdown": -0.19175306005768034, "total_return": 0.21968754577492344, "turnover": 4.503534461669082, "n_trades": 280}, "oos": {"cagr": 0.07887504529247069, "ann_vol": 0.11820291860307434, "sharpe": 0.701571120948955, "sharpe_excess": 0.556956440244247, "max_drawdown": -0.19293961300937668, "total_return": 0.46081111102363526, "turnover": 4.416956285478809, "n_trades": 247}, "full": {"cagr": 0.05399082681084311, "ann_vol": 0.10752608635468919, "sharpe": 0.5429741592128402, "sharpe_excess": 0.4517768099663224, "max_drawdown": -0.19293961300937756, "total_return": 0.7817331188451544, "turnover": 4.464186432172202, "n_trades": 527}, "benchmark": {"cagr": 0.12530780292955557, "ann_vol": 0.1556736490039035, "sharpe": 0.8366651134019413, "sharpe_excess": 0.7735410019517008, "max_drawdown": -0.3082276334986923, "total_return": 2.6573860377606673, "turnover": 0.09097013041153396, "n_trades": 1}}
```
