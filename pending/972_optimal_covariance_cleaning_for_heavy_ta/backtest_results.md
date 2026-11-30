# backtest_results — 972_optimal_covariance_cleaning_for_heavy_ta

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C369；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/972_optimal_covariance_cleaning_for_heavy_ta && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 16:23:07 CET；耗时：70s；退出码：0
- 日志路径：/workspace/investment-system/strategies/972_optimal_covariance_cleaning_for_heavy_ta/logs/run_20261128_162307.log
- 日志 sha256：7b682d17fcb73e258b10d56ea360093d4bdae84d69f536db7308ca03af1e9172
- 全样本 n_trades：1612
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T15:15:04+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC and ex-date cash distributions
ROBUSTNESS (IS only)
  shorter_window: {"cagr": 0.0520882133016729, "ann_vol": 0.05701576133987169, "sharpe": 0.9191739055207638, "sharpe_excess": 0.8446136508126174, "max_drawdown": -0.13243567304684878, "total_return": 0.659907964973993, "turnover": 1.902331217254331, "n_trades": 1012}
  longer_window: {"cagr": 0.053137731778721164, "ann_vol": 0.057140023142143594, "sharpe": 0.9347534622246124, "sharpe_excess": 0.8602019998461413, "max_drawdown": -0.1406903875056481, "total_return": 0.6765078641078726, "turnover": 1.5841470254411218, "n_trades": 999}
  heavier_tails: {"cagr": 0.052618032418432215, "ann_vol": 0.05728405379839442, "sharpe": 0.9239297451841296, "sharpe_excess": 0.8496107830100599, "max_drawdown": -0.13397366112667974, "total_return": 0.6682693676089402, "turnover": 1.7545170433180848, "n_trades": 1019}
  lighter_tails: {"cagr": 0.05256984705181411, "ann_vol": 0.05724487156657435, "sharpe": 0.9237230876376109, "sharpe_excess": 0.8493559442558908, "max_drawdown": -0.1342360556407649, "total_return": 0.6675073610273075, "turnover": 1.747877262440883, "n_trades": 1014}
  gaussian_likelihood: {"cagr": 0.053010274927989265, "ann_vol": 0.05695236396412428, "sharpe": 0.9355202144979236, "sharpe_excess": 0.8607783843926522, "max_drawdown": -0.1347379264318196, "total_return": 0.6744839826869409, "turnover": 1.7781907178619683, "n_trades": 1009}
  mp_clipping_only: {"cagr": 0.04401976468729152, "ann_vol": 0.06008290817489862, "sharpe": 0.7470882491183688, "sharpe_excess": 0.6763907361090136, "max_drawdown": -0.1577751956674741, "total_return": 0.537149118687549, "turnover": 1.7619288398718356, "n_trades": 992}
STRATEGY IS: {"cagr": 0.05259245639450616, "ann_vol": 0.05726965081964406, "sharpe": 0.9237233436088435, "sharpe_excess": 0.8493869348016523, "max_drawdown": -0.1340921588143027, "total_return": 0.6678648676630721, "turnover": 1.7517328181492933, "n_trades": 1018}
BENCHMARK IS: {"cagr": 0.06359660607663686, "ann_vol": 0.07835760293557063, "sharpe": 0.8261304355237978, "sharpe_excess": 0.7715480380644134, "max_drawdown": -0.1301549606615856, "total_return": 0.8502829196770878, "turnover": 0.3923205360089227, "n_trades": 1440}
STRATEGY OOS: {"cagr": 0.05513932364649543, "ann_vol": 0.0853608599133294, "sharpe": 0.6715826595768989, "sharpe_excess": 0.3651875508057908, "max_drawdown": -0.1655679993669601, "total_return": 0.37876057524252094, "turnover": 1.6613648320123124, "n_trades": 594}
BENCHMARK OOS: {"cagr": 0.06479915842007644, "ann_vol": 0.11036263613708093, "sharpe": 0.6243301240017343, "sharpe_excess": 0.3872896437249604, "max_drawdown": -0.20644076739924366, "total_return": 0.4560402302974609, "turnover": 0.30399055931820584, "n_trades": 864}
STRATEGY FULL: {"cagr": 0.05354641484539946, "ann_vol": 0.0691394911256191, "sharpe": 0.7891323743783006, "sharpe_excess": 0.6090824930768568, "max_drawdown": -0.16556799936696043, "total_return": 1.2995863243659387, "turnover": 1.7178588626199451, "n_trades": 1612}
BENCHMARK FULL: {"cagr": 0.06404721716937045, "ann_vol": 0.0916598353531388, "sharpe": 0.7232870516110664, "sharpe_excess": 0.5873190217404961, "max_drawdown": -0.206440767399244, "total_return": 1.694086368482111, "turnover": 0.3592105174035036, "n_trades": 2304}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "972_optimal_covariance_cleaning_for_heavy_ta", "data_range": {"start": "2010-01-05", "end": "2025-12-31", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.05259245639450616, "ann_vol": 0.05726965081964406, "sharpe": 0.9237233436088435, "sharpe_excess": 0.8493869348016523, "max_drawdown": -0.1340921588143027, "total_return": 0.6678648676630721, "turnover": 1.7517328181492933, "n_trades": 1018}, "oos": {"cagr": 0.05513932364649543, "ann_vol": 0.0853608599133294, "sharpe": 0.6715826595768989, "sharpe_excess": 0.3651875508057908, "max_drawdown": -0.1655679993669601, "total_return": 0.37876057524252094, "turnover": 1.6613648320123124, "n_trades": 594}, "full": {"cagr": 0.05354641484539946, "ann_vol": 0.0691394911256191, "sharpe": 0.7891323743783006, "sharpe_excess": 0.6090824930768568, "max_drawdown": -0.16556799936696043, "total_return": 1.2995863243659387, "turnover": 1.7178588626199451, "n_trades": 1612}, "benchmark": {"name": "monthly_equal_weight_same_universe", "is": {"cagr": 0.06359660607663686, "ann_vol": 0.07835760293557063, "sharpe": 0.8261304355237978, "sharpe_excess": 0.7715480380644134, "max_drawdown": -0.1301549606615856, "total_return": 0.8502829196770878, "turnover": 0.3923205360089227, "n_trades": 1440}, "oos": {"cagr": 0.06479915842007644, "ann_vol": 0.11036263613708093, "sharpe": 0.6243301240017343, "sharpe_excess": 0.3872896437249604, "max_drawdown": -0.20644076739924366, "total_return": 0.4560402302974609, "turnover": 0.30399055931820584, "n_trades": 864}, "full": {"cagr": 0.06404721716937045, "ann_vol": 0.0916598353531388, "sharpe": 0.7232870516110664, "sharpe_excess": 0.5873190217404961, "max_drawdown": -0.206440767399244, "total_return": 1.694086368482111, "turnover": 0.3592105174035036, "n_trades": 2304}}}
```
