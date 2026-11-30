# backtest_results — 1063_explaining_exchange_rate_forecasts_with

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C505；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1063_explaining_exchange_rate_forecasts_with && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:55:54 CET；耗时：11s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1063_explaining_exchange_rate_forecasts_with/logs/run_20261129_105554.log
- 日志 sha256：2220315125d9d5d7edc2a17ff008cfbb77bc39bc4239ed73534a6b09f5e051c4
- 全样本 n_trades：429
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:53:47+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC, auto_adjust=False; cash distributions modeled explicitly
ROBUSTNESS (IS ONLY)
ROBUSTNESS lookback_40: {"cagr": -0.051151404062674266, "ann_vol": 0.06052540066166596, "sharpe": -0.8371515320334086, "sharpe_excess": -0.8760817811936891, "max_drawdown": -0.406636299768694, "total_return": -0.37607235727652766, "turnover": 33.4473890398093, "n_trades": 301}
ROBUSTNESS lookback_80: {"cagr": -0.037866471462151496, "ann_vol": 0.05788657860906546, "sharpe": -0.6378633345677562, "sharpe_excess": -0.6779575107416557, "max_drawdown": -0.35316227894910057, "total_return": -0.29305724365266606, "turnover": 25.890733045371924, "n_trades": 233}
ROBUSTNESS alpha_1: {"cagr": -0.029321476431732996, "ann_vol": 0.05763705819721225, "sharpe": -0.4874917567639027, "sharpe_excess": -0.5280702689701444, "max_drawdown": -0.2905004419660304, "total_return": -0.23460796218685054, "turnover": 27.446314681474117, "n_trades": 247}
ROBUSTNESS alpha_100: {"cagr": -0.03773254836733053, "ann_vol": 0.057384095174267506, "sharpe": -0.6415365994015629, "sharpe_excess": -0.6817189155550734, "max_drawdown": -0.3377326005276655, "total_return": -0.2921726952672642, "turnover": 27.00269614185369, "n_trades": 243}
ROBUSTNESS higher_friction: {"cagr": -0.06412212968975672, "ann_vol": 0.05994014292690356, "sharpe": -1.0754837302458615, "sharpe_excess": -1.1131440254791698, "max_drawdown": -0.4551677546679108, "total_return": -0.44864738159682516, "turnover": 25.630269184733425, "n_trades": 231}
FIRST_FORECAST: {"signal_date": "2010-01-04", "fill_date": "2010-01-05", "most_recent_label_end": "2010-01-04", "intercept": -0.0003551069215947899, "contributions": {"oil_5": -0.0016195227887897783, "gold_5": 2.2230005685151283e-05, "canada_equity_5": 0.0003640991965960123, "us_equity_5": 6.844803102924792e-05, "currency_5": 5.292281134359447e-05, "oil_60": 0.0008507398955551738, "gold_60": 0.00010896763495316503, "canada_equity_60": 0.0042655436331472205, "us_equity_60": -0.00019437802676507273, "currency_60": -0.0036020921308459195}, "forecast": -3.8148659685994905e-05}
BENCHMARK: buy and hold FXC; excess returns versus BIL
PARAM_COMBOS_TRIED: 6
IS: {"cagr": -0.027329395098523612, "ann_vol": 0.05707725004060551, "sharpe": -0.45691942385108636, "sharpe_excess": -0.4977893997407236, "max_drawdown": -0.2712536576800889, "total_return": -0.22037969720339234, "turnover": 25.66866518482999, "n_trades": 231}
OOS: {"cagr": -0.03717475251013769, "ann_vol": 0.04778618517751516, "sharpe": -0.7688148132887574, "sharpe_excess": -1.299551898527055, "max_drawdown": -0.27312052674465825, "total_return": -0.23247339068323813, "turnover": 28.25152844962738, "n_trades": 198}
FULL: {"cagr": -0.03164784211200489, "ann_vol": 0.053208249236939446, "sharpe": -0.5777619580033057, "sharpe_excess": -0.8099613693356891, "max_drawdown": -0.45734334789430164, "total_return": -0.4016206724400184, "turnover": 26.798346930864636, "n_trades": 429}
BENCHMARK: {"cagr": -0.014108948713529967, "ann_vol": 0.07347499989899135, "sharpe": -0.15664742063070689, "sharpe_excess": -0.325148184259832, "max_drawdown": -0.34771775596538035, "total_return": -0.20299930271319688, "turnover": 0.06253045878498355, "n_trades": 1}
RESULTS_JSON: {"strategy": "1063_explaining_exchange_rate_forecasts_with", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": -0.027329395098523612, "ann_vol": 0.05707725004060551, "sharpe": -0.45691942385108636, "sharpe_excess": -0.4977893997407236, "max_drawdown": -0.2712536576800889, "total_return": -0.22037969720339234, "turnover": 25.66866518482999, "n_trades": 231}, "oos": {"cagr": -0.03717475251013769, "ann_vol": 0.04778618517751516, "sharpe": -0.7688148132887574, "sharpe_excess": -1.299551898527055, "max_drawdown": -0.27312052674465825, "total_return": -0.23247339068323813, "turnover": 28.25152844962738, "n_trades": 198}, "full": {"cagr": -0.03164784211200489, "ann_vol": 0.053208249236939446, "sharpe": -0.5777619580033057, "sharpe_excess": -0.8099613693356891, "max_drawdown": -0.45734334789430164, "total_return": -0.4016206724400184, "turnover": 26.798346930864636, "n_trades": 429}, "benchmark": {"cagr": -0.014108948713529967, "ann_vol": 0.07347499989899135, "sharpe": -0.15664742063070689, "sharpe_excess": -0.325148184259832, "max_drawdown": -0.34771775596538035, "total_return": -0.20299930271319688, "turnover": 0.06253045878498355, "n_trades": 1}}
```
