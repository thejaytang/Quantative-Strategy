# backtest_results — 597_market_based_variance_of_market_portfoli

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C197；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/597_market_based_variance_of_market_portfoli && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:28:29 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/597_market_based_variance_of_market_portfoli/logs/run_20261127_182829.log
- 日志 sha256：a772e03dce7b4c34c8e5ddb2234019b889cacae7cc7ba0010df6c950d819d4b4
- 全样本 n_trades：993
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:22:58+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-adjusted OHLC; forward total-return units with ex-date open reinvestment of cash distributions
IS: 2019-01-02 .. 2021-12-31
OOS: 2022-01-03 .. 2025-11-28
ROBUSTNESS: IS only
lookback_35 {"cagr": 0.0916139446110078, "ann_vol": 0.11580134007462504, "sharpe": 0.8152736144575521, "sharpe_excess": 0.7496184958866741, "max_drawdown": -0.21477379974862332, "total_return": 0.3012426585492529, "turnover": 4.646760754982464, "n_trades": 431}
lookback_55 {"cagr": 0.08460978060193836, "ann_vol": 0.1078398097853536, "sharpe": 0.8074667962588724, "sharpe_excess": 0.7367779164972275, "max_drawdown": -0.21806356624805134, "total_return": 0.2763227884499213, "turnover": 3.0848831301240236, "n_trades": 431}
target_10pct {"cagr": 0.0669195340111215, "ann_vol": 0.09256634561695784, "sharpe": 0.7463310945893864, "sharpe_excess": 0.6640368471223723, "max_drawdown": -0.1827496472155291, "total_return": 0.21480517530479037, "turnover": 3.3616707403783908, "n_trades": 432}
target_14pct {"cagr": 0.10289325544145767, "ann_vol": 0.1239193902919866, "sharpe": 0.8527571411659415, "sharpe_excess": 0.7912951661252551, "max_drawdown": -0.23373255590934117, "total_return": 0.34205163743127476, "turnover": 3.4721613508830558, "n_trades": 430}
constant_volume {"cagr": 0.10990466612206684, "ann_vol": 0.14714792433142004, "sharpe": 0.7828595621276092, "sharpe_excess": 0.7309518384809509, "max_drawdown": -0.27920905233278925, "total_return": 0.3678445257706684, "turnover": 3.197046677978111, "n_trades": 424}
higher_friction {"cagr": 0.07599420653777456, "ann_vol": 0.11058134410749117, "sharpe": 0.7180322094882632, "sharpe_excess": 0.6491098133561749, "max_drawdown": -0.21789874958720779, "total_return": 0.24610898877750853, "turnover": 3.677166488366172, "n_trades": 432}
PARAM_COMBOS_TRIED: 7
STRATEGY IS {"cagr": 0.07997436051314111, "ann_vol": 0.11065069987882586, "sharpe": 0.7510272942183078, "sharpe_excess": 0.6821717913835619, "max_drawdown": -0.21686063649974407, "total_return": 0.26000691433338563, "turnover": 3.6801853132072493, "n_trades": 432}
BENCHMARK SPY IS {"cagr": 0.2657220677696439, "ann_vol": 0.21923419298190042, "sharpe": 1.1856970514780454, "sharpe_excess": 1.1508633395072045, "max_drawdown": -0.33722737548691006, "total_return": 1.0296500357579967, "turnover": 0.3327266353613154, "n_trades": 1}
STRATEGY OOS {"cagr": 0.07764301866142387, "ann_vol": 0.09750349036472583, "sharpe": 0.8157323469489222, "sharpe_excess": 0.4201543542687658, "max_drawdown": -0.10701560752382999, "total_return": 0.33788943223672585, "turnover": 2.6152782548913143, "n_trades": 561}
BENCHMARK SPY OOS {"cagr": 0.11296129089696949, "ann_vol": 0.1816240139363656, "sharpe": 0.6798796964329089, "sharpe_excess": 0.46746423413607885, "max_drawdown": -0.24492340105042953, "total_return": 0.5168416055869283, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL {"cagr": 0.07865783424465533, "ann_vol": 0.10340478356379314, "sharpe": 0.7841947811595538, "sharpe_excess": 0.5415003868530271, "max_drawdown": -0.21686063649974407, "total_return": 0.6857499352318299, "turnover": 3.0791071634903724, "n_trades": 993}
BENCHMARK SPY FULL {"cagr": 0.17708978846583534, "ann_vol": 0.198867283339158, "sharpe": 0.9198093358279805, "sharpe_excess": 0.7934515900016106, "max_drawdown": -0.33722737548691006, "total_return": 2.0786576190187125, "turnover": 0.14492178536738537, "n_trades": 1}
RESULTS_JSON: {"strategy": "597_market_based_variance_of_market_portfoli", "data_range": {"start": "2019-01-02", "end": "2025-11-28"}, "is": {"cagr": 0.07997436051314111, "ann_vol": 0.11065069987882586, "sharpe": 0.7510272942183078, "sharpe_excess": 0.6821717913835619, "max_drawdown": -0.21686063649974407, "total_return": 0.26000691433338563, "turnover": 3.6801853132072493, "n_trades": 432}, "oos": {"cagr": 0.07764301866142387, "ann_vol": 0.09750349036472583, "sharpe": 0.8157323469489222, "sharpe_excess": 0.4201543542687658, "max_drawdown": -0.10701560752382999, "total_return": 0.33788943223672585, "turnover": 2.6152782548913143, "n_trades": 561}, "full": {"cagr": 0.07865783424465533, "ann_vol": 0.10340478356379314, "sharpe": 0.7841947811595538, "sharpe_excess": 0.5415003868530271, "max_drawdown": -0.21686063649974407, "total_return": 0.6857499352318299, "turnover": 3.0791071634903724, "n_trades": 993}, "benchmark": {"name": "SPY", "cagr": 0.17708978846583534, "ann_vol": 0.198867283339158, "sharpe": 0.9198093358279805, "sharpe_excess": 0.7934515900016106, "max_drawdown": -0.33722737548691006, "total_return": 2.0786576190187125, "turnover": 0.14492178536738537, "n_trades": 1}}
```
