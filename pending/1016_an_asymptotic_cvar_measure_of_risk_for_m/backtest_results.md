# backtest_results — 1016_an_asymptotic_cvar_measure_of_risk_for_m

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C437；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1016_an_asymptotic_cvar_measure_of_risk_for_m && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 01:24:29 CET；耗时：49s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1016_an_asymptotic_cvar_measure_of_risk_for_m/logs/run_20261129_012429.log
- 日志 sha256：beb1093fb6c201fe14ea30daa0cd369c76d3ae57c397ba419f67a28f6d1e4b2f
- 全样本 n_trades：625
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:51:09+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (auto_adjust=False), ex-date cash distributions handled separately.
IS: {"ann_vol": 0.07219906601816029, "cagr": 0.10248166502526668, "max_drawdown": -0.10408028629307253, "n_trades": 307, "sharpe": 1.3876913072472372, "sharpe_excess": 1.3804518781644195, "total_return": 1.1800506492036438, "turnover": 1.8522605192380759}
ROBUSTNESS (IS only)
lookback_sessions=210: {"ann_vol": 0.07268675862863132, "cagr": 0.0906910316646179, "iid_fallbacks": 0, "max_drawdown": -0.12157589443700212, "n_trades": 311, "sharpe": 1.2308886949324935, "sharpe_excess": 1.2236563258908704, "total_return": 1.0006223058279464, "turnover": 2.3495454250863275}
lookback_sessions=294: {"ann_vol": 0.07206934673289071, "cagr": 0.09601506852781694, "iid_fallbacks": 0, "max_drawdown": -0.11348392762974391, "n_trades": 302, "sharpe": 1.3084024579712932, "sharpe_excess": 1.3014211351643101, "total_return": 1.0799753797351808, "turnover": 1.9322464862427577}
confidence=0.85: {"ann_vol": 0.0730281311333383, "cagr": 0.09826875865044649, "iid_fallbacks": 0, "max_drawdown": -0.10620306869559026, "n_trades": 308, "sharpe": 1.3203194078844829, "sharpe_excess": 1.3130102769109857, "total_return": 1.1143866700020264, "turnover": 1.9692195208301413}
confidence=0.95: {"ann_vol": 0.07171532901783617, "cagr": 0.10181862929555785, "iid_fallbacks": 0, "max_drawdown": -0.09869111835651534, "n_trades": 310, "sharpe": 1.3881702087505083, "sharpe_excess": 1.3810774023272572, "total_return": 1.1695995272612452, "turnover": 1.9308095150174498}
iid_no_regimes: {"ann_vol": 0.07181393751805179, "cagr": 0.10492781077563906, "iid_fallbacks": 0, "max_drawdown": -0.08616501572358992, "n_trades": 304, "sharpe": 1.4256151503451449, "sharpe_excess": 1.418094978126361, "total_return": 1.2189900691873832, "turnover": 1.4104012174923377}
high_cost: {"ann_vol": 0.0721910940083373, "cagr": 0.10044291511013137, "max_drawdown": -0.10564643721821532, "n_trades": 307, "sharpe": 1.3621873574809615, "sharpe_excess": 1.3549970794176915, "total_return": 1.1480545099895036, "turnover": 1.8519550179882216}
OOS: {"ann_vol": 0.10490279454898166, "cagr": 0.10011531385688466, "max_drawdown": -0.23982643436124806, "n_trades": 318, "sharpe": 0.9622219969031163, "sharpe_excess": 0.7310488177987894, "total_return": 1.1413294743808309, "turnover": 2.616929207959038}
FULL: {"ann_vol": 0.09002886208974563, "cagr": 0.10129844193041637, "max_drawdown": -0.23982643436124806, "n_trades": 625, "sharpe": 1.117027447885013, "sharpe_excess": 0.9796719482196559, "total_return": 3.6682067107828207, "turnover": 2.234404836588437}
BENCHMARK IS (monthly equal weight): {"ann_vol": 0.08722480043357557, "cagr": 0.09407175178031402, "max_drawdown": -0.10553358772446542, "n_trades": 384, "sharpe": 1.0745496489827322, "sharpe_excess": 1.0671556922850411, "total_return": 1.0506975322850112, "turnover": 0.44187041896922996}
BENCHMARK OOS (monthly equal weight): {"ann_vol": 0.11526051133289587, "cagr": 0.08682117716693205, "max_drawdown": -0.25121870508298627, "n_trades": 384, "sharpe": 0.7801831108364595, "sharpe_excess": 0.5695374717343467, "total_return": 0.9433334022638373, "turnover": 0.3151051605423761}
BENCHMARK FULL (monthly equal weight): {"ann_vol": 0.10218895336529749, "cagr": 0.09044223999100809, "max_drawdown": -0.2512187050829855, "n_trades": 768, "sharpe": 0.8985979752444473, "sharpe_excess": 0.7769886139082705, "total_return": 2.9851890124294767, "turnover": 0.3785192920566049}
IID_FALLBACKS: IS=0/96, OOS=1/96
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1016_ an_asymptotic_cvar_measure_of_risk_for_m", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.10248166502526668, "ann_vol": 0.07219906601816029, "sharpe": 1.3876913072472372, "sharpe_excess": 1.3804518781644195, "max_drawdown": -0.10408028629307253, "total_return": 1.1800506492036438, "turnover": 1.8522605192380759, "n_trades": 307}, "oos": {"cagr": 0.10011531385688466, "ann_vol": 0.10490279454898166, "sharpe": 0.9622219969031163, "sharpe_excess": 0.7310488177987894, "max_drawdown": -0.23982643436124806, "total_return": 1.1413294743808309, "turnover": 2.616929207959038, "n_trades": 318}, "full": {"cagr": 0.10129844193041637, "ann_vol": 0.09002886208974563, "sharpe": 1.117027447885013, "sharpe_excess": 0.9796719482196559, "max_drawdown": -0.23982643436124806, "total_return": 3.6682067107828207, "turnover": 2.234404836588437, "n_trades": 625}, "benchmark": {"cagr": 0.09044223999100809, "ann_vol": 0.10218895336529749, "sharpe": 0.8985979752444473, "sharpe_excess": 0.7769886139082705, "max_drawdown": -0.2512187050829855, "total_return": 2.9851890124294767, "turnover": 0.3785192920566049, "n_trades": 768}}
```
