# backtest_results — 1003_multivariate_range_value_at_risk_and_cov

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C421；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1003_multivariate_range_value_at_risk_and_cov && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:11:48 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1003_multivariate_range_value_at_risk_and_cov/logs/run_20261129_001148.log
- 日志 sha256：d035029c0a3e661ebf0b8f211eb5303169c48f45615c4a4cdbe216743a88f814
- 全样本 n_trades：567
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:08:43+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close plus explicit ex-date cash distributions; BIL proxy uses total-return Adj Close
PERIODS: IS=2016-01-04..2023-05-31 OOS=2023-06-01..2025-12-31 excess_proxy=BIL
ROBUSTNESS (IS ONLY)
ROBUSTNESS wider_range: {"cagr": 0.06734657400337007, "ann_vol": 0.0893478816531834, "sharpe": 0.7743241811139376, "sharpe_excess": 0.6534815479679725, "max_drawdown": -0.16003056142156635, "total_return": 0.6198801057065326, "turnover": 2.048450559095467, "n_trades": 406}
wider_range JOINT_SAMPLE: min=91 median=109 skipped=0 scheduled=89
ROBUSTNESS narrower_range: {"cagr": 0.05804284935802073, "ann_vol": 0.09386377148044081, "sharpe": 0.6481874985298838, "sharpe_excess": 0.5331872786668392, "max_drawdown": -0.1681885503236985, "total_return": 0.5182508904626224, "turnover": 3.1052066106856655, "n_trades": 424}
narrower_range JOINT_SAMPLE: min=26 median=35 skipped=0 scheduled=89
ROBUSTNESS unfiltered_moments: {"cagr": 0.062136075164471505, "ann_vol": 0.08503699327443548, "sharpe": 0.751577136122774, "sharpe_excess": 0.6246913177091601, "max_drawdown": -0.1622590405089943, "total_return": 0.5622623275893439, "turnover": 2.1320046483192425, "n_trades": 394}
unfiltered_moments JOINT_SAMPLE: min=252 median=252 skipped=0 scheduled=89
ROBUSTNESS double_costs: {"cagr": 0.06258498456302175, "ann_vol": 0.09067682969652868, "sharpe": 0.7149586384847538, "sharpe_excess": 0.5957979239074745, "max_drawdown": -0.16666589396680453, "total_return": 0.5671555875392655, "turnover": 2.2962711627732175, "n_trades": 413}
double_costs JOINT_SAMPLE: min=53 median=68 skipped=0 scheduled=89
OFFICIAL JOINT_SAMPLE: min=53 median=69 skipped=0 scheduled=120
IS: {"cagr": 0.0645459729533, "ann_vol": 0.09070217853321433, "sharpe": 0.7351167299499669, "sharpe_excess": 0.6159891150059331, "max_drawdown": -0.16612232111040437, "total_return": 0.5886867646908724, "turnover": 2.2980933978725187, "n_trades": 413}
BENCHMARK SPY IS: {"cagr": 0.11768844793690802, "ann_vol": 0.17645605413026821, "sharpe": 0.7192901580203609, "sharpe_excess": 0.6580594016264428, "max_drawdown": -0.3180348284584217, "total_return": 1.2783056664139267, "turnover": 0.135012613089272, "n_trades": 1}
OOS: {"cagr": 0.1722212644079839, "ann_vol": 0.08632819373774041, "sharpe": 1.8842636871606557, "sharpe_excess": 1.3341502129496825, "max_drawdown": -0.07371287343379895, "total_return": 0.5056606235047911, "turnover": 2.5119479216311182, "n_trades": 154}
BENCHMARK SPY OOS: {"cagr": 0.20608737814641875, "ann_vol": 0.1406133364306958, "sharpe": 1.4029081197479547, "sharpe_excess": 1.0651142357266532, "max_drawdown": -0.17271405708840315, "total_return": 0.6202522471544376, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.09135724153152514, "ann_vol": 0.08961556106431465, "sharpe": 1.0205427194448182, "sharpe_excess": 0.794678275902854, "max_drawdown": -0.16612232111040437, "total_return": 1.3920231046782678, "turnover": 2.3533008703941296, "n_trades": 567}
BENCHMARK SPY FULL: {"cagr": 0.13986870662058104, "ann_vol": 0.1679215219775507, "sharpe": 0.8639919172701115, "sharpe_excess": 0.7433752905871512, "max_drawdown": -0.3180348284584217, "total_return": 2.691429875711857, "turnover": 0.10015852164339392, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1003_multivariate_range_value_at_risk_and_cov", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.0645459729533, "ann_vol": 0.09070217853321433, "sharpe": 0.7351167299499669, "sharpe_excess": 0.6159891150059331, "max_drawdown": -0.16612232111040437, "total_return": 0.5886867646908724, "turnover": 2.2980933978725187, "n_trades": 413}, "oos": {"cagr": 0.1722212644079839, "ann_vol": 0.08632819373774041, "sharpe": 1.8842636871606557, "sharpe_excess": 1.3341502129496825, "max_drawdown": -0.07371287343379895, "total_return": 0.5056606235047911, "turnover": 2.5119479216311182, "n_trades": 154}, "full": {"cagr": 0.09135724153152514, "ann_vol": 0.08961556106431465, "sharpe": 1.0205427194448182, "sharpe_excess": 0.794678275902854, "max_drawdown": -0.16612232111040437, "total_return": 1.3920231046782678, "turnover": 2.3533008703941296, "n_trades": 567}, "benchmark": {"ticker": "SPY", "cagr": 0.13986870662058104, "ann_vol": 0.1679215219775507, "sharpe": 0.8639919172701115, "sharpe_excess": 0.7433752905871512, "max_drawdown": -0.3180348284584217, "total_return": 2.691429875711857, "turnover": 0.10015852164339392, "n_trades": 1}}
```
