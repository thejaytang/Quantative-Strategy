# backtest_results — 725_worst_case_values_of_target_semi_varianc

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C283；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/725_worst_case_values_of_target_semi_varianc && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:25:46 CET；耗时：11s；退出码：0
- 日志路径：/workspace/investment-system/strategies/725_worst_case_values_of_target_semi_varianc/logs/run_20261127_192546.log
- 日志 sha256：70a049c1b48629c80756d5fd5d00a1912fd120caa2253a7ef833ff8c27a48e8f
- 全样本 n_trades：1287
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:24:06+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date total return using prior close less distributions
ROBUSTNESS (IS only)
  default: {"cagr": 0.06888937726775679, "ann_vol": 0.06456328037775351, "sharpe": 1.0642931259031694, "sharpe_excess": 0.9994353012229628, "max_drawdown": -0.08446101869381739, "total_return": 0.9447705089246816, "turnover": 2.258726417137348, "n_trades": 806}
  lookback_210: {"cagr": 0.06676616630255472, "ann_vol": 0.06420302049317944, "sharpe": 1.0389332669209592, "sharpe_excess": 0.9739960936182472, "max_drawdown": -0.08798738304770304, "total_return": 0.9065438025161148, "turnover": 2.395229345674331, "n_trades": 817}
  lookback_294: {"cagr": 0.061127625655311046, "ann_vol": 0.06552168327015047, "sharpe": 0.9384109203929523, "sharpe_excess": 0.8745166639524249, "max_drawdown": -0.08615064562208308, "total_return": 0.8082863426572233, "turnover": 2.1223941957136088, "n_trades": 801}
  target_0.0025: {"cagr": 0.0688984713536216, "ann_vol": 0.06456248782287989, "sharpe": 1.064437209774598, "sharpe_excess": 0.9995785286462869, "max_drawdown": -0.08446118596653884, "total_return": 0.9449357132233405, "turnover": 2.258058098673304, "n_trades": 806}
  target_0.0035: {"cagr": 0.06921516465761424, "ann_vol": 0.0645793590486494, "sharpe": 1.0687644325454047, "sharpe_excess": 1.0039233281020745, "max_drawdown": -0.08431505519694538, "total_return": 0.9506966863506661, "turnover": 2.261012347011368, "n_trades": 806}
  minimum_variance: {"cagr": 0.06565819154098396, "ann_vol": 0.06432670272081409, "sharpe": 1.0208915849535132, "sharpe_excess": 0.9558528456120539, "max_drawdown": -0.08890190318006286, "total_return": 0.8868652951432112, "turnover": 2.312545640459049, "n_trades": 816}
  frictions_2x: {"cagr": 0.0676827857552722, "ann_vol": 0.06456868895517386, "sharpe": 1.0467125489339946, "sharpe_excess": 0.9818878171039118, "max_drawdown": -0.08491960816709543, "total_return": 0.9229630636916062, "turnover": 2.258540113457841, "n_trades": 806}
LOOK_AHEAD_CHECK: month-end close signals; lagged open sizing; ETF closes and ex-date actions only; split-adjusted ratios; default IS prefix matches exactly; variants stop at IS end
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.06888937726775679, "ann_vol": 0.06456328037775351, "sharpe": 1.0642931259031694, "sharpe_excess": 0.9994353012229628, "max_drawdown": -0.08446101869381739, "total_return": 0.9447705089246816, "turnover": 2.258726417137348, "n_trades": 806}
OOS: {"cagr": 0.058656165352347855, "ann_vol": 0.09146910812264365, "sharpe": 0.6690076186779007, "sharpe_excess": 0.38314866793863656, "max_drawdown": -0.19105012837741153, "total_return": 0.40649000764887866, "turnover": 1.8760992954008702, "n_trades": 481}
FULL: {"cagr": 0.06504292817570545, "ann_vol": 0.07576315452649192, "sharpe": 0.8697612037094631, "sharpe_excess": 0.7060421369861632, "max_drawdown": -0.1910501283774131, "total_return": 1.7353002879727697, "turnover": 2.115336332749026, "n_trades": 1287}
BENCHMARK (SPY, buy and hold): {"cagr": 0.13983198877826664, "ann_vol": 0.17208618360727598, "sharpe": 0.8470061253063128, "sharpe_excess": 0.7747026624360918, "max_drawdown": -0.3371726392350438, "total_return": 7.084422194595611, "turnover": 0.06259295799416395, "n_trades": 1}
RESULTS_JSON: {"strategy": "725_worst_case_values_of_target_semi_varianc", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.06888937726775679, "ann_vol": 0.06456328037775351, "sharpe": 1.0642931259031694, "sharpe_excess": 0.9994353012229628, "max_drawdown": -0.08446101869381739, "total_return": 0.9447705089246816, "turnover": 2.258726417137348, "n_trades": 806}, "oos": {"cagr": 0.058656165352347855, "ann_vol": 0.09146910812264365, "sharpe": 0.6690076186779007, "sharpe_excess": 0.38314866793863656, "max_drawdown": -0.19105012837741153, "total_return": 0.40649000764887866, "turnover": 1.8760992954008702, "n_trades": 481}, "full": {"cagr": 0.06504292817570545, "ann_vol": 0.07576315452649192, "sharpe": 0.8697612037094631, "sharpe_excess": 0.7060421369861632, "max_drawdown": -0.1910501283774131, "total_return": 1.7353002879727697, "turnover": 2.115336332749026, "n_trades": 1287}, "benchmark": {"cagr": 0.13983198877826664, "ann_vol": 0.17208618360727598, "sharpe": 0.8470061253063128, "sharpe_excess": 0.7747026624360918, "max_drawdown": -0.3371726392350438, "total_return": 7.084422194595611, "turnover": 0.06259295799416395, "n_trades": 1}}
```
