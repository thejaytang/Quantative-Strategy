# backtest_results — 638_sharpening_shapley_allocation_from_basel

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C223；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/638_sharpening_shapley_allocation_from_basel && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:56:19 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/638_sharpening_shapley_allocation_from_basel/logs/run_20261127_185619.log
- 日志 sha256：16b891b81847b4d3dd48766007ad13fd4b59e6a075111bbd277708a04c0d2f5e
- 全样本 n_trades：1536
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:54:21.032401+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and distribution-adjusted total-return Open and Close
ROBUSTNESS (IS ONLY)
IS default: {"cagr": 0.04366279676417384, "ann_vol": 0.06860555728795227, "sharpe": 0.657289540155448, "sharpe_excess": 0.6223301915277571, "max_drawdown": -0.11767989170738469, "total_return": 0.4680715295538338, "turnover": 0.7711757161447746, "n_trades": 864}
IS lookback_210: {"cagr": 0.04218518320961673, "ann_vol": 0.06868218374422035, "sharpe": 0.6360013106280954, "sharpe_excess": 0.6011301982257683, "max_drawdown": -0.11141596787790697, "total_return": 0.44950330803002836, "turnover": 0.8390034906092975, "n_trades": 864}
IS lookback_294: {"cagr": 0.04604009783545271, "ann_vol": 0.06830142641622998, "sharpe": 0.6932289210300852, "sharpe_excess": 0.6580927187537914, "max_drawdown": -0.12136502808865146, "total_return": 0.4983894373094795, "turnover": 0.6884633522737194, "n_trades": 864}
IS confidence_0.97: {"cagr": 0.04377528690211174, "ann_vol": 0.06855050620969323, "sharpe": 0.6593350445246767, "sharpe_excess": 0.6243337123616182, "max_drawdown": -0.11673258626217398, "total_return": 0.4694937411654103, "turnover": 0.7638278945313391, "n_trades": 864}
IS confidence_0.98: {"cagr": 0.043545425934269355, "ann_vol": 0.06869079547779403, "sharpe": 0.6549212962809856, "sharpe_excess": 0.620021999467316, "max_drawdown": -0.11816963540579917, "total_return": 0.46658891553572124, "turnover": 0.7923901641666901, "n_trades": 864}
IS friction_2x: {"cagr": 0.043020496431326105, "ann_vol": 0.06860361199303745, "sharpe": 0.6483311967012082, "sharpe_excess": 0.6133878457739349, "max_drawdown": -0.11838081262544464, "total_return": 0.4599743406269814, "turnover": 0.7706262211785406, "n_trades": 864}
LOOK_AHEAD_CHECK: prior-close window; lagged open sizing; market bars only; split-adjusted price ratios; standalone IS path matches official IS path
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.04366279676417384, "ann_vol": 0.06860555728795227, "sharpe": 0.657289540155448, "sharpe_excess": 0.6223301915277571, "max_drawdown": -0.11767989170738469, "total_return": 0.4680715295538338, "turnover": 0.7711757161447746, "n_trades": 864}
BENCHMARK IS: {"cagr": 0.046267354510444614, "ann_vol": 0.09227781789418123, "sharpe": 0.5363243079936623, "sharpe_excess": 0.5100600655007282, "max_drawdown": -0.15032501177334068, "total_return": 0.5013165914185234, "turnover": 0.42737364603258976, "n_trades": 864}
OOS: {"cagr": 0.07157679590766586, "ann_vol": 0.0905283364649404, "sharpe": 0.80902911445078, "sharpe_excess": 0.5296727183231571, "max_drawdown": -0.21960639164771756, "total_return": 0.6206399670886971, "turnover": 0.5925122573193145, "n_trades": 672}
BENCHMARK OOS: {"cagr": 0.09084964376524085, "ann_vol": 0.11073141773843538, "sharpe": 0.8409805381500344, "sharpe_excess": 0.6125249929215641, "max_drawdown": -0.20674597808550954, "total_return": 0.8355018063160158, "turnover": 0.32206324664616676, "n_trades": 672}
FULL: {"cagr": 0.05578110103974421, "ann_vol": 0.07894106968929969, "sharpe": 0.7271784372388206, "sharpe_excess": 0.570069041136645, "max_drawdown": -0.21960639164771611, "total_return": 1.379215395340005, "turnover": 0.6930326526425853, "n_trades": 1536}
BENCHMARK FULL: {"cagr": 0.0655378810120042, "ann_vol": 0.10076176867111034, "sharpe": 0.6805604279889412, "sharpe_excess": 0.5572596015218952, "max_drawdown": -0.20674597808550965, "total_return": 1.7556693154009166, "turnover": 0.3813134315892239, "n_trades": 1536}
RESULTS_JSON: {"strategy": "638_sharpening_shapley_allocation_from_basel", "data_range": "2010-01-04 to 2025-12-31", "is": {"cagr": 0.04366279676417384, "ann_vol": 0.06860555728795227, "sharpe": 0.657289540155448, "sharpe_excess": 0.6223301915277571, "max_drawdown": -0.11767989170738469, "total_return": 0.4680715295538338, "turnover": 0.7711757161447746, "n_trades": 864}, "oos": {"cagr": 0.07157679590766586, "ann_vol": 0.0905283364649404, "sharpe": 0.80902911445078, "sharpe_excess": 0.5296727183231571, "max_drawdown": -0.21960639164771756, "total_return": 0.6206399670886971, "turnover": 0.5925122573193145, "n_trades": 672}, "full": {"cagr": 0.05578110103974421, "ann_vol": 0.07894106968929969, "sharpe": 0.7271784372388206, "sharpe_excess": 0.570069041136645, "max_drawdown": -0.21960639164771611, "total_return": 1.379215395340005, "turnover": 0.6930326526425853, "n_trades": 1536}, "benchmark": {"name": "Same-universe monthly equal weight", "is": {"cagr": 0.046267354510444614, "ann_vol": 0.09227781789418123, "sharpe": 0.5363243079936623, "sharpe_excess": 0.5100600655007282, "max_drawdown": -0.15032501177334068, "total_return": 0.5013165914185234, "turnover": 0.42737364603258976, "n_trades": 864}, "oos": {"cagr": 0.09084964376524085, "ann_vol": 0.11073141773843538, "sharpe": 0.8409805381500344, "sharpe_excess": 0.6125249929215641, "max_drawdown": -0.20674597808550954, "total_return": 0.8355018063160158, "turnover": 0.32206324664616676, "n_trades": 672}, "full": {"cagr": 0.0655378810120042, "ann_vol": 0.10076176867111034, "sharpe": 0.6805604279889412, "sharpe_excess": 0.5572596015218952, "max_drawdown": -0.20674597808550965, "total_return": 1.7556693154009166, "turnover": 0.3813134315892239, "n_trades": 1536}}}
```
