# backtest_results — 726_black_litterman_asset_allocation_under_h

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C284；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/726_black_litterman_asset_allocation_under_h && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:26:59 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/726_black_litterman_asset_allocation_under_h/logs/run_20261127_192659.log
- 日志 sha256：f1b18064627db1487bc3a417980571f44d36f64427981a7f0f8119c871395186
- 全样本 n_trades：782
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:23:10+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC via yfinance with forward total-return adjustment from ex-date distributions reinvested at the open
ROBUSTNESS (IS only)
  skew_preference=0.25: {"cagr": 0.0553752260498972, "ann_vol": 0.1271080360139037, "sharpe": 0.48765804980795324, "sharpe_excess": 0.46856617488678093, "max_drawdown": -0.16829630576772092, "total_return": 0.622895364229286, "turnover": 4.685046965814378, "n_trades": 430}
  skew_preference=0.75: {"cagr": 0.05559191099530669, "ann_vol": 0.12702375932724155, "sharpe": 0.48951321559725675, "sharpe_excess": 0.47040842747863676, "max_drawdown": -0.16830516179389654, "total_return": 0.6258913809395203, "turnover": 4.677277071195863, "n_trades": 432}
  gaussian_bl: {"cagr": 0.04949290038938914, "ann_vol": 0.12774145181273963, "sharpe": 0.4421126819402733, "sharpe_excess": 0.42315690131929495, "max_drawdown": -0.16764524553330085, "total_return": 0.5434143616645908, "turnover": 4.483583396063843, "n_trades": 433}
  cost_and_slippage_x2: {"cagr": 0.05298828863426297, "ann_vol": 0.12707834616484048, "sharpe": 0.4699213057468016, "sharpe_excess": 0.4508346620503845, "max_drawdown": -0.1689032957405503, "total_return": 0.5902153436931195, "turnover": 4.681794550994363, "n_trades": 431}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: Signals use completed closes at least one session before the opening fill. Prices are split-normalized with ex-date distributions. The IS prefix matches exactly.
已回测 | 确有交易 | 待审查
IS: {"cagr": 0.05545699913977087, "ann_vol": 0.12707510530317967, "sharpe": 0.48836108902941067, "sharpe_excess": 0.46926423200871104, "max_drawdown": -0.16830073410067015, "total_return": 0.6240254313821414, "turnover": 4.682444403094294, "n_trades": 431}
OOS: {"cagr": 0.07305138880344408, "ann_vol": 0.12133251449138957, "sharpe": 0.6418602357057723, "sharpe_excess": 0.43363565206374755, "max_drawdown": -0.2359126834845504, "total_return": 0.6362799424391927, "turnover": 4.769790533799434, "n_trades": 351}
FULL: {"cagr": 0.06311658145056742, "ann_vol": 0.12458167781424322, "sharpe": 0.5536754149429549, "sharpe_excess": 0.4540245935382355, "max_drawdown": -0.23591268348454886, "total_return": 1.6573602393817701, "turnover": 4.72064748213034, "n_trades": 782}
BENCHMARK: {"cagr": 0.08204770732385236, "ann_vol": 0.09627581565559637, "sharpe": 0.8673871494459133, "sharpe_excess": 0.7380168437844642, "max_drawdown": -0.2349155259007546, "total_return": 2.52253534228591, "turnover": 0.33017561425191005, "n_trades": 1536}
RESULTS_JSON: {"strategy": "726_black_litterman_asset_allocation_under_h", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.05545699913977087, "ann_vol": 0.12707510530317967, "sharpe": 0.48836108902941067, "sharpe_excess": 0.46926423200871104, "max_drawdown": -0.16830073410067015, "total_return": 0.6240254313821414, "turnover": 4.682444403094294, "n_trades": 431}, "oos": {"cagr": 0.07305138880344408, "ann_vol": 0.12133251449138957, "sharpe": 0.6418602357057723, "sharpe_excess": 0.43363565206374755, "max_drawdown": -0.2359126834845504, "total_return": 0.6362799424391927, "turnover": 4.769790533799434, "n_trades": 351}, "full": {"cagr": 0.06311658145056742, "ann_vol": 0.12458167781424322, "sharpe": 0.5536754149429549, "sharpe_excess": 0.4540245935382355, "max_drawdown": -0.23591268348454886, "total_return": 1.6573602393817701, "turnover": 4.72064748213034, "n_trades": 782}, "benchmark": {"cagr": 0.08204770732385236, "ann_vol": 0.09627581565559637, "sharpe": 0.8673871494459133, "sharpe_excess": 0.7380168437844642, "max_drawdown": -0.2349155259007546, "total_return": 2.52253534228591, "turnover": 0.33017561425191005, "n_trades": 1536}}
```
