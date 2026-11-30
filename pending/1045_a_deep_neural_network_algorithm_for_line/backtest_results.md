# backtest_results — 1045_a_deep_neural_network_algorithm_for_line

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C477；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1045_a_deep_neural_network_algorithm_for_line && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:40:16 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1045_a_deep_neural_network_algorithm_for_line/logs/run_20261129_104016.log
- 日志 sha256：8ac2d8251272c89b7cbbe7c81a53d0252bd1d20405cb4acf3923647c97a6134d
- 全样本 n_trades：3537
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:38:06+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False), cash distributions at ex-date close
ROBUSTNESS (IS only)
half_turnover_penalty: {"cagr": 0.09724048247004946, "ann_vol": 0.1050117903647055, "sharpe": 0.9364779696587733, "sharpe_excess": 0.8858291579499374, "max_drawdown": -0.13755249427422456, "total_return": 1.0978521055426946, "turnover": 11.426183687960366, "n_trades": 2048}
double_turnover_penalty: {"cagr": 0.09452557307662235, "ann_vol": 0.10521040403209002, "sharpe": 0.9113590009346325, "sharpe_excess": 0.8608169337235048, "max_drawdown": -0.13823920254122457, "total_return": 1.0567649906763346, "turnover": 9.752652943467103, "n_trades": 2111}
longer_window: {"cagr": 0.08724780052840986, "ann_vol": 0.10779231646963629, "sharpe": 0.8301855762798329, "sharpe_excess": 0.7809837048904134, "max_drawdown": -0.15243791614214752, "total_return": 0.9500765448604327, "turnover": 9.383842625404627, "n_trades": 2135}
double_cost_and_slippage: {"cagr": 0.09017577140173749, "ann_vol": 0.10505940823014111, "sharpe": 0.8745988803311847, "sharpe_excess": 0.8240086697701574, "max_drawdown": -0.1435606983405956, "total_return": 0.9924022507204384, "turnover": 10.722853817396063, "n_trades": 2084}
PARAM_COMBOS_TRIED: 5
IS strategy: {"cagr": 0.09604073111104006, "ann_vol": 0.10507419292747086, "sharpe": 0.9255705359618435, "sharpe_excess": 0.874956959833156, "max_drawdown": -0.13824842158566697, "total_return": 1.0796075238224478, "turnover": 10.726495906793817, "n_trades": 2084}
IS SPY buy-and-hold: {"cagr": 0.13704845182690018, "ann_vol": 0.12013463244605495, "sharpe": 1.12950678049532, "sharpe_excess": 1.0850538156321081, "max_drawdown": -0.17663870592391895, "total_return": 1.7883442389015562, "turnover": 0.1251859159883279, "n_trades": 1}
OOS strategy: {"cagr": 0.0983793962799433, "ann_vol": 0.12688099181961413, "sharpe": 0.8033020044164587, "sharpe_excess": 0.5972624837371838, "max_drawdown": -0.13465504565253872, "total_return": 0.7533450958567627, "turnover": 10.329236494311271, "n_trades": 1453}
OOS SPY buy-and-hold: {"cagr": 0.13368690135262518, "ann_vol": 0.18470489430355, "sharpe": 0.7720578281964734, "sharpe_excess": 0.6303221266054032, "max_drawdown": -0.305671540690998, "total_return": 1.1188187262323064, "turnover": 0.0, "n_trades": 0}
FULL strategy: {"cagr": 0.09704202623705793, "ann_vol": 0.11490703671478708, "sharpe": 0.8637793350808186, "sharpe_excess": 0.7399142073331659, "max_drawdown": -0.13824842158566697, "total_return": 2.6462696532009518, "turnover": 10.55630636303709, "n_trades": 3537}
FULL SPY buy-and-hold: {"cagr": 0.13560711436983364, "ann_vol": 0.15118762305765737, "sharpe": 0.9170934521754109, "sharpe_excess": 0.822773928858997, "max_drawdown": -0.3056715406909979, "total_return": 4.907995988566619, "turnover": 0.07155513152514652, "n_trades": 1}
RESULTS_JSON: {"strategy": "1045_ a_deep_neural_network_algorithm_for_line", "data_range": {"start": "2012-01-03", "end": "2025-12-31", "oos_start": "2020-01-01"}, "is": {"cagr": 0.09604073111104006, "ann_vol": 0.10507419292747086, "sharpe": 0.9255705359618435, "sharpe_excess": 0.874956959833156, "max_drawdown": -0.13824842158566697, "total_return": 1.0796075238224478, "turnover": 10.726495906793817, "n_trades": 2084}, "oos": {"cagr": 0.0983793962799433, "ann_vol": 0.12688099181961413, "sharpe": 0.8033020044164587, "sharpe_excess": 0.5972624837371838, "max_drawdown": -0.13465504565253872, "total_return": 0.7533450958567627, "turnover": 10.329236494311271, "n_trades": 1453}, "full": {"cagr": 0.09704202623705793, "ann_vol": 0.11490703671478708, "sharpe": 0.8637793350808186, "sharpe_excess": 0.7399142073331659, "max_drawdown": -0.13824842158566697, "total_return": 2.6462696532009518, "turnover": 10.55630636303709, "n_trades": 3537}, "benchmark": {"cagr": 0.13560711436983364, "ann_vol": 0.15118762305765737, "sharpe": 0.9170934521754109, "sharpe_excess": 0.822773928858997, "max_drawdown": -0.3056715406909979, "total_return": 4.907995988566619, "turnover": 0.07155513152514652, "n_trades": 1}}
```
