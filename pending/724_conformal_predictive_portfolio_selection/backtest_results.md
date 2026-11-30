# backtest_results — 724_conformal_predictive_portfolio_selection

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C282；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/724_conformal_predictive_portfolio_selection && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:25:53 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/724_conformal_predictive_portfolio_selection/logs/run_20261127_192553.log
- 日志 sha256：0c1c5bef90cda84b954e4eefc7f80fc69dc28107236545c54676a69d78b7cbf6
- 全样本 n_trades：553
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:23:21+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, distributions reinvested at ex-date open
ROBUSTNESS (IS ONLY)
IS alpha=0.15: {"cagr": 0.11074513638219785, "ann_vol": 0.13424631677470264, "sharpe": 0.849692263182988, "sharpe_excess": 0.7835475454763012, "max_drawdown": -0.1792594350086243, "total_return": 0.6893128366113435, "turnover": 15.293008734583458, "n_trades": 255}
IS alpha=0.25: {"cagr": 0.10640327352746382, "ann_vol": 0.13773242197630986, "sharpe": 0.8031809951705295, "sharpe_excess": 0.7386716757750975, "max_drawdown": -0.18619445339782092, "total_return": 0.6566041340863074, "turnover": 14.16711797067117, "n_trades": 235}
IS training_months=48: {"cagr": 0.12239721903562883, "ann_vol": 0.13733550672035286, "sharpe": 0.9096555748659112, "sharpe_excess": 0.8451036629560378, "max_drawdown": -0.17925943500862473, "total_return": 0.7796513202031288, "turnover": 15.399917376904682, "n_trades": 254}
IS friction_multiplier=2.0: {"cagr": 0.10541874967102349, "ann_vol": 0.13602842723100833, "sharpe": 0.8049761469313226, "sharpe_excess": 0.7397426974542779, "max_drawdown": -0.1792747751457533, "total_return": 0.6492583144683428, "turnover": 14.96606283869304, "n_trades": 250}
PARAM_COMBOS_TRIED: 5
STRATEGY IS: {"cagr": 0.12211207017964387, "ann_vol": 0.1357838212146704, "sharpe": 0.9166068550639578, "sharpe_excess": 0.8512469761265548, "max_drawdown": -0.17925943500862518, "total_return": 0.7773954202106297, "turnover": 14.977495524234651, "n_trades": 250}
BENCHMARK SPY IS: {"cagr": 0.11466053217611183, "ann_vol": 0.13424597231757507, "sharpe": 0.8759944191911028, "sharpe_excess": 0.8098978054185367, "max_drawdown": -0.19351847234803543, "total_return": 0.7192497578575143, "turnover": 0.2001178471766705, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.09217416619365304, "ann_vol": 0.22102467568878761, "sharpe": 0.5098294408066885, "sharpe_excess": 0.3914850705054927, "max_drawdown": -0.3249681617037452, "total_return": 0.6948980902100637, "turnover": 15.363926758270386, "n_trades": 303}
BENCHMARK SPY OOS: {"cagr": 0.15035271956882168, "ann_vol": 0.20744531436948346, "sharpe": 0.7793599405270999, "sharpe_excess": 0.6531625108342833, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125262, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.10568984631131939, "ann_vol": 0.18710299257916385, "sharpe": 0.6308850481743176, "sharpe_excess": 0.5330894869893263, "max_drawdown": -0.32496816170374543, "total_return": 2.0125041032631144, "turnover": 15.188174591814509, "n_trades": 553}
BENCHMARK SPY FULL: {"cagr": 0.13398007733043826, "ann_vol": 0.1779026798492194, "sharpe": 0.7961010134807228, "sharpe_excess": 0.6931913559204077, "max_drawdown": -0.3372273754869103, "total_return": 2.975205103895461, "turnover": 0.09101527539705405, "n_trades": 1}
RESULTS_JSON: {"strategy": "724_conformal_predictive_portfolio_selection", "data_range": {"start": "2015-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.12211207017964387, "ann_vol": 0.1357838212146704, "sharpe": 0.9166068550639578, "sharpe_excess": 0.8512469761265548, "max_drawdown": -0.17925943500862518, "total_return": 0.7773954202106297, "turnover": 14.977495524234651, "n_trades": 250}, "oos": {"cagr": 0.09217416619365304, "ann_vol": 0.22102467568878761, "sharpe": 0.5098294408066885, "sharpe_excess": 0.3914850705054927, "max_drawdown": -0.3249681617037452, "total_return": 0.6948980902100637, "turnover": 15.363926758270386, "n_trades": 303}, "full": {"cagr": 0.10568984631131939, "ann_vol": 0.18710299257916385, "sharpe": 0.6308850481743176, "sharpe_excess": 0.5330894869893263, "max_drawdown": -0.32496816170374543, "total_return": 2.0125041032631144, "turnover": 15.188174591814509, "n_trades": 553}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.11466053217611183, "ann_vol": 0.13424597231757507, "sharpe": 0.8759944191911028, "sharpe_excess": 0.8098978054185367, "max_drawdown": -0.19351847234803543, "total_return": 0.7192497578575143, "turnover": 0.2001178471766705, "n_trades": 1}, "oos": {"cagr": 0.15035271956882168, "ann_vol": 0.20744531436948346, "sharpe": 0.7793599405270999, "sharpe_excess": 0.6531625108342833, "max_drawdown": -0.3372273754869104, "total_return": 1.312174299125262, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13398007733043826, "ann_vol": 0.1779026798492194, "sharpe": 0.7961010134807228, "sharpe_excess": 0.6931913559204077, "max_drawdown": -0.3372273754869103, "total_return": 2.975205103895461, "turnover": 0.09101527539705405, "n_trades": 1}}}
```
