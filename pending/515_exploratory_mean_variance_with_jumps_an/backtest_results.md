# backtest_results — 515_exploratory_mean_variance_with_jumps_an

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C138；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/515_exploratory_mean_variance_with_jumps_an && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:12:05 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/515_exploratory_mean_variance_with_jumps_an/logs/run_20261127_091205.log
- 日志 sha256：159853f62f49d25ee5d9ab52c0776ee434bd1c52f157297a7574cae341c6e777
- 全样本 n_trades：720
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:08:08.023266+00:00
PRICE_ADJUSTMENT: yfinance Adj Close total-return for ETFs, unadjusted Close for ^IRX
ROBUSTNESS (IS only)
  default {"cagr": 0.052129722541286894, "ann_vol": 0.076814705072235, "sharpe": 0.7000744862050631, "sharpe_excess": 0.4956714355347561, "max_drawdown": -0.12415008978920106, "total_return": 0.6612315315659032, "turnover": 2.378882125162193, "n_trades": 360}
  lookback=210 {"cagr": 0.04937285391044344, "ann_vol": 0.07806787612506354, "sharpe": 0.6564749056843461, "sharpe_excess": 0.45539591894346493, "max_drawdown": -0.16080176668341473, "total_return": 0.6182629399789721, "turnover": 2.772201150121529, "n_trades": 360}
  lookback=294 {"cagr": 0.052415553254208325, "ann_vol": 0.07473730373269814, "sharpe": 0.7210393889312439, "sharpe_excess": 0.510950947550532, "max_drawdown": -0.13132655958672934, "total_return": 0.6657447123470852, "turnover": 2.291565826413604, "n_trades": 360}
  jump_sigma=2.5 {"cagr": 0.05198785174542686, "ann_vol": 0.07690169740665147, "sharpe": 0.6976160238464106, "sharpe_excess": 0.4934454818196129, "max_drawdown": -0.12513502867204807, "total_return": 0.6589955233490945, "turnover": 2.3838248334208667, "n_trades": 360}
  jump_sigma=3.5 {"cagr": 0.05226608280230183, "ann_vol": 0.07677204361594912, "sharpe": 0.7021090526350741, "sharpe_excess": 0.4975914099010993, "max_drawdown": -0.12339650415538272, "total_return": 0.6633832445567536, "turnover": 2.3769428159933814, "n_trades": 360}
  cost_bps=8,slippage_bps=12 {"cagr": 0.048381894562954164, "ann_vol": 0.07681889644237572, "sharpe": 0.6535786791912862, "sharpe_excess": 0.4491905209394345, "max_drawdown": -0.12901352520731602, "total_return": 0.6030639263378417, "turnover": 2.3781994802674857, "n_trades": 360}
PARAM_COMBOS_TRIED: 6
IS 2004-01-02 to 2013-12-31
  Strategy {"cagr": 0.052129722541286894, "ann_vol": 0.076814705072235, "sharpe": 0.7000744862050631, "sharpe_excess": 0.4956714355347561, "max_drawdown": -0.12415008978920106, "total_return": 0.6612315315659032, "turnover": 2.378882125162193, "n_trades": 360}
  Benchmark SPY {"cagr": 0.07350992513942445, "ann_vol": 0.20348728102431657, "sharpe": 0.4502447488031088, "sharpe_excess": 0.37306606350141414, "max_drawdown": -0.5518945107495714, "total_return": 1.030925075356349, "turnover": 0.10006915493385608, "n_trades": 1}
OOS 2014-01-02 to 2023-12-29
  Strategy {"cagr": 0.045125772836841715, "ann_vol": 0.07516093606873488, "sharpe": 0.6249508505562373, "sharpe_excess": 0.45337786145069386, "max_drawdown": -0.13744989555259057, "total_return": 0.5537506132459984, "turnover": 1.9848238153845372, "n_trades": 360}
  Benchmark SPY {"cagr": 0.11939176425800824, "ann_vol": 0.1752510645802376, "sharpe": 0.73169402232934, "sharpe_excess": 0.6580874999450043, "max_drawdown": -0.33717273705917405, "total_return": 2.083497350190245, "turnover": 0.0, "n_trades": 0}
FULL 2004-01-02 to 2023-12-29
  Strategy {"cagr": 0.04862259591412199, "ann_vol": 0.07598523476650948, "sharpe": 0.6629528639549567, "sharpe_excess": 0.47477806796600447, "max_drawdown": -0.13744989555259046, "total_return": 1.5811395109141153, "turnover": 2.1818921177311212, "n_trades": 720}
  Benchmark SPY {"cagr": 0.09620626550985145, "ann_vol": 0.18988215045203236, "sharpe": 0.5788905417405219, "sharpe_excess": 0.5035594506143299, "max_drawdown": -0.5518945107495714, "total_return": 5.262352088296217, "turnover": 0.05004451876982232, "n_trades": 1}
RESULTS_JSON: {"strategy": "515_exploratory_mean_variance_with_jumps_an", "data_range": "2004-01-02 to 2023-12-29", "is": {"cagr": 0.052129722541286894, "ann_vol": 0.076814705072235, "sharpe": 0.7000744862050631, "sharpe_excess": 0.4956714355347561, "max_drawdown": -0.12415008978920106, "total_return": 0.6612315315659032, "turnover": 2.378882125162193, "n_trades": 360}, "oos": {"cagr": 0.045125772836841715, "ann_vol": 0.07516093606873488, "sharpe": 0.6249508505562373, "sharpe_excess": 0.45337786145069386, "max_drawdown": -0.13744989555259057, "total_return": 0.5537506132459984, "turnover": 1.9848238153845372, "n_trades": 360}, "full": {"cagr": 0.04862259591412199, "ann_vol": 0.07598523476650948, "sharpe": 0.6629528639549567, "sharpe_excess": 0.47477806796600447, "max_drawdown": -0.13744989555259046, "total_return": 1.5811395109141153, "turnover": 2.1818921177311212, "n_trades": 720}, "benchmark": {"name": "SPY", "is": {"cagr": 0.07350992513942445, "ann_vol": 0.20348728102431657, "sharpe": 0.4502447488031088, "sharpe_excess": 0.37306606350141414, "max_drawdown": -0.5518945107495714, "total_return": 1.030925075356349, "turnover": 0.10006915493385608, "n_trades": 1}, "oos": {"cagr": 0.11939176425800824, "ann_vol": 0.1752510645802376, "sharpe": 0.73169402232934, "sharpe_excess": 0.6580874999450043, "max_drawdown": -0.33717273705917405, "total_return": 2.083497350190245, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.09620626550985145, "ann_vol": 0.18988215045203236, "sharpe": 0.5788905417405219, "sharpe_excess": 0.5035594506143299, "max_drawdown": -0.5518945107495714, "total_return": 5.262352088296217, "turnover": 0.05004451876982232, "n_trades": 1}}}
```
