# backtest_results — 615_bayesian_confidence_recalibration_and_re

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C206；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/615_bayesian_confidence_recalibration_and_re && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:29:13 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/615_bayesian_confidence_recalibration_and_re/logs/run_20261127_182913.log
- 日志 sha256：0d680cd72e22f7bccd9eaf960c0650d68cc9aa6fd0ce2905d34252ffe332588a
- 全样本 n_trades：551
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:22:21+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close (splits and distributions)
ROBUSTNESS IS confidence_z=0.8: {"cagr": 0.040200537411312354, "ann_vol": 0.12107333505130136, "sharpe": 0.3862877670395744, "sharpe_excess": 0.38213458658109956, "max_drawdown": -0.2306129149576448, "total_return": 0.3700386394664785, "turnover": 5.817372249144797, "n_trades": 316}
ROBUSTNESS IS confidence_z=1.2: {"cagr": 0.031042848543798796, "ann_vol": 0.10059368824856858, "sharpe": 0.3543504784187983, "sharpe_excess": 0.3495420197380073, "max_drawdown": -0.22878420070334193, "total_return": 0.27660240420429316, "turnover": 5.255285659256893, "n_trades": 276}
ROBUSTNESS IS inherited_within_vintage: {"cagr": 0.03417958264283061, "ann_vol": 0.11100109301962116, "sharpe": 0.35845666164345186, "sharpe_excess": 0.3540047610926324, "max_drawdown": -0.22149529896903453, "total_return": 0.30795834791051235, "turnover": 5.7315309026759005, "n_trades": 309}
IS: {"cagr": 0.03349036712268405, "ann_vol": 0.10966894345615155, "sharpe": 0.3553852631151918, "sharpe_excess": 0.3508918165348917, "max_drawdown": -0.22214727593597883, "total_return": 0.30101154266676855, "turnover": 5.633790313833074, "n_trades": 304}
OOS: {"cagr": 0.01565933431230726, "ann_vol": 0.1518373419587972, "sharpe": 0.17860541519022677, "sharpe_excess": 0.01863168583322441, "max_drawdown": -0.33781645063237, "total_return": 0.13201093877168613, "turnover": 4.755764444592865, "n_trades": 247}
FULL: {"cagr": 0.024540491149080967, "ann_vol": 0.13241588287942682, "sharpe": 0.2495908682273677, "sharpe_excess": 0.15607774166238647, "max_drawdown": -0.3378164506323732, "total_return": 0.472759297766989, "turnover": 5.194995576496577, "n_trades": 551}
BENCHMARK SPY IS: {"cagr": 0.1371020079999168, "ann_vol": 0.1462706481583886, "sharpe": 0.9518750177225122, "sharpe_excess": 0.9476649444993237, "max_drawdown": -0.1860548209677585, "total_return": 1.79081554088292, "turnover": 0.12506122789282254, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.1424997328750639, "ann_vol": 0.19456067899065094, "sharpe": 0.7824198136284878, "sharpe_excess": 0.6574566461686141, "max_drawdown": -0.3371724729089587, "total_return": 1.8953489913311103, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.13979633381924406, "ann_vol": 0.1720848419666412, "sharpe": 0.8468295145959697, "sharpe_excess": 0.7745261649350166, "max_drawdown": -0.3371724729089587, "total_return": 7.080384961286562, "turnover": 0.06256169278038066, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "615_ bayesian_confidence_recalibration_and_re", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.03349036712268405, "ann_vol": 0.10966894345615155, "sharpe": 0.3553852631151918, "sharpe_excess": 0.3508918165348917, "max_drawdown": -0.22214727593597883, "total_return": 0.30101154266676855, "turnover": 5.633790313833074, "n_trades": 304}, "oos": {"cagr": 0.01565933431230726, "ann_vol": 0.1518373419587972, "sharpe": 0.17860541519022677, "sharpe_excess": 0.01863168583322441, "max_drawdown": -0.33781645063237, "total_return": 0.13201093877168613, "turnover": 4.755764444592865, "n_trades": 247}, "full": {"cagr": 0.024540491149080967, "ann_vol": 0.13241588287942682, "sharpe": 0.2495908682273677, "sharpe_excess": 0.15607774166238647, "max_drawdown": -0.3378164506323732, "total_return": 0.472759297766989, "turnover": 5.194995576496577, "n_trades": 551}, "benchmark": {"cagr": 0.13979633381924406, "ann_vol": 0.1720848419666412, "sharpe": 0.8468295145959697, "sharpe_excess": 0.7745261649350166, "max_drawdown": -0.3371724729089587, "total_return": 7.080384961286562, "turnover": 0.06256169278038066, "n_trades": 1}}
```
