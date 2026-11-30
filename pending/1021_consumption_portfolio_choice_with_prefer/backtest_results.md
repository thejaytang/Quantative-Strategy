# backtest_results — 1021_consumption_portfolio_choice_with_prefer

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C445；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1021_consumption_portfolio_choice_with_prefer && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 02:06:13 CET；耗时：20s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1021_consumption_portfolio_choice_with_prefer/logs/run_20261129_020613.log
- 日志 sha256：0cf9185106c771f8e148bbfc2606d6c79da8434b52e21c6411f2cedb1d81e8fa
- 全样本 n_trades：2408
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T00:27:14.804964+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open and Close, separate ex-date cash distributions
ROBUSTNESS (IS ONLY; predeclared sensitivity, no model selection)
theta=0.75: {"cagr": 0.09885465699710716, "ann_vol": 0.13523363316818407, "sharpe": 0.7650285288575243, "sharpe_excess": 0.7469253532471225, "max_drawdown": -0.19754496356669093, "total_return": 1.3324504820169696, "turnover": 1.7937868171307516, "n_trades": 1124}
theta=0.85: {"cagr": 0.10019955506519929, "ann_vol": 0.1429463420302597, "sharpe": 0.7398240941563615, "sharpe_excess": 0.7226872901506644, "max_drawdown": -0.21943146210357067, "total_return": 1.3582231999436143, "turnover": 1.7236064965227749, "n_trades": 1039}
covariance_lookback=45: {"cagr": 0.10197720114039055, "ann_vol": 0.1359502141221946, "sharpe": 0.7825606320802903, "sharpe_excess": 0.7645229845726438, "max_drawdown": -0.19577880927282876, "total_return": 1.3926770211530068, "turnover": 2.0975791624137554, "n_trades": 1153}
covariance_lookback=75: {"cagr": 0.09802921012283505, "ann_vol": 0.14096199524340883, "sharpe": 0.7342347350138204, "sharpe_excess": 0.7168598032793712, "max_drawdown": -0.224688953150322, "total_return": 1.31675642757373, "turnover": 1.5340613982491786, "n_trades": 1150}
cost_and_slippage_x2: {"cagr": 0.09855872864448956, "ann_vol": 0.13849916950615446, "sharpe": 0.7482749646477231, "sharpe_excess": 0.7305915724371724, "max_drawdown": -0.20840922052532862, "total_return": 1.326813225792208, "turnover": 1.6889239833334593, "n_trades": 1012}
EXECUTION_CHECK: minimum_cash=0.00000000, IJR_buy_fills=185, IJR_sell_fills=183
IS: {"cagr": 0.09932585422105178, "ann_vol": 0.13866322131320594, "sharpe": 0.752591509477018, "sharpe_excess": 0.7349274776594329, "max_drawdown": -0.20922605598973265, "total_return": 1.341451555911997, "turnover": 1.7889731220382397, "n_trades": 1141}
OOS: {"cagr": 0.09449025398963595, "ann_vol": 0.15168976712591245, "sharpe": 0.6713970733207572, "sharpe_excess": 0.5046325988219222, "max_drawdown": -0.24458484907360245, "total_return": 0.8787149001672414, "turnover": 2.9067045374611573, "n_trades": 1267}
FULL: {"cagr": 0.09720825686868495, "ann_vol": 0.1444869250611633, "sharpe": 0.7146513092636018, "sharpe_excess": 0.6285862971809341, "max_drawdown": -0.24458484907360256, "total_return": 3.398919926111626, "turnover": 2.277841733157607, "n_trades": 2408}
BENCHMARK FULL: {"cagr": 0.09940134151853952, "ann_vol": 0.12038472595564646, "sharpe": 0.8476294886502036, "sharpe_excess": 0.7443369649179081, "max_drawdown": -0.24857841839865202, "total_return": 3.5414407555895115, "turnover": 0.06261173212673568, "n_trades": 2}
BENCHMARK IS: {"cagr": 0.07571574308266649, "ann_vol": 0.0968618828533505, "sharpe": 0.8021063604097324, "sharpe_excess": 0.77669389699234, "max_drawdown": -0.13966084073857987, "total_return": 0.9265247190264352, "turnover": 0.11128516346200724, "n_trades": 2}
BENCHMARK OOS: {"cagr": 0.13063816000268713, "ann_vol": 0.14514916567454425, "sharpe": 0.9187939054509469, "sharpe_excess": 0.7444471112587884, "max_drawdown": -0.24857841839865225, "total_return": 1.3573228574427558, "turnover": 0.0, "n_trades": 0}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1021_consumption_portfolio_choice_with_prefer", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.09932585422105178, "ann_vol": 0.13866322131320594, "sharpe": 0.752591509477018, "sharpe_excess": 0.7349274776594329, "max_drawdown": -0.20922605598973265, "total_return": 1.341451555911997, "turnover": 1.7889731220382397, "n_trades": 1141}, "oos": {"cagr": 0.09449025398963595, "ann_vol": 0.15168976712591245, "sharpe": 0.6713970733207572, "sharpe_excess": 0.5046325988219222, "max_drawdown": -0.24458484907360245, "total_return": 0.8787149001672414, "turnover": 2.9067045374611573, "n_trades": 1267}, "full": {"cagr": 0.09720825686868495, "ann_vol": 0.1444869250611633, "sharpe": 0.7146513092636018, "sharpe_excess": 0.6285862971809341, "max_drawdown": -0.24458484907360256, "total_return": 3.398919926111626, "turnover": 2.277841733157607, "n_trades": 2408}, "benchmark": {"cagr": 0.09940134151853952, "ann_vol": 0.12038472595564646, "sharpe": 0.8476294886502036, "sharpe_excess": 0.7443369649179081, "max_drawdown": -0.24857841839865202, "total_return": 3.5414407555895115, "turnover": 0.06261173212673568, "n_trades": 2}}
```
