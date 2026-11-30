# backtest_results — 633_self_consistent_adjoint_policy_iteration

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C219；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/633_self_consistent_adjoint_policy_iteration && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:57:15 CET；耗时：24s；退出码：0
- 日志路径：/workspace/investment-system/strategies/633_self_consistent_adjoint_policy_iteration/logs/run_20261127_185715.log
- 日志 sha256：9193120a498baa325b58a244f6599467215932f6fbd7941ea682bbcfcaa98252
- 全样本 n_trades：973
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:53:26+00:00
PRICE_ADJUSTMENT: yfinance split-normalized Open/Close, ex-date distributions reinvested at open
ROBUSTNESS (IS only)
  lookback_100: {"cagr": 0.07195690594328341, "ann_vol": 0.11632792019091114, "sharpe": 0.655589978224364, "sharpe_excess": 0.648410903101987, "max_drawdown": -0.15884938552094297, "total_return": 0.8673971199762192, "turnover": 14.432354523194547, "n_trades": 505}
  lookback_140: {"cagr": 0.07733160208917589, "ann_vol": 0.11415291201793261, "sharpe": 0.7097319821159392, "sharpe_excess": 0.7022434058217841, "max_drawdown": -0.19009069424217573, "total_return": 0.9532574230444433, "turnover": 14.283981814082328, "n_trades": 502}
  risk_aversion_2.5: {"cagr": 0.07119461727798404, "ann_vol": 0.11741373490949066, "sharpe": 0.6445586666089227, "sharpe_excess": 0.6377439221973282, "max_drawdown": -0.14176234051355174, "total_return": 0.8554953027607397, "turnover": 14.59303452666888, "n_trades": 504}
  risk_aversion_3.5: {"cagr": 0.07000283457580991, "ann_vol": 0.11600385232353369, "sharpe": 0.6413765385370351, "sharpe_excess": 0.6344740330486424, "max_drawdown": -0.15336140345960292, "total_return": 0.8370227432809956, "turnover": 14.528669419384077, "n_trades": 505}
  myopic_without_hedge: {"cagr": 0.06900666598300154, "ann_vol": 0.11599926592441481, "sharpe": 0.6333668008029104, "sharpe_excess": 0.62647948501325, "max_drawdown": -0.15566611050883694, "total_return": 0.8217077885766166, "turnover": 14.501723963480815, "n_trades": 501}
  cost_and_slippage_x2: {"cagr": 0.05550739452372788, "ann_vol": 0.11687088471806675, "sharpe": 0.5207558235500346, "sharpe_excess": 0.5140226322992901, "max_drawdown": -0.1578023719686391, "total_return": 0.6250705523728448, "turnover": 14.546388726053125, "n_trades": 504}
IS: {"cagr": 0.07099742830532851, "ann_vol": 0.1167149025500628, "sharpe": 0.6461415490723036, "sharpe_excess": 0.6392795868175432, "max_drawdown": -0.14735070208316814, "total_return": 0.8524275350110189, "turnover": 14.556922659381817, "n_trades": 504}
OOS: {"cagr": 0.06951978003342463, "ann_vol": 0.13294360687436896, "sharpe": 0.5722661151824548, "sharpe_excess": 0.3896114875134466, "max_drawdown": -0.21720551398465582, "total_return": 0.7097453230373287, "turnover": 15.782455352080735, "n_trades": 469}
FULL: {"cagr": 0.07030223717330886, "ann_vol": 0.12459599211093839, "sharpe": 0.6077803081573179, "sharpe_excess": 0.5127819262691061, "max_drawdown": -0.2172055139846576, "total_return": 2.1671793142506335, "turnover": 15.133289882257758, "n_trades": 973}
SPY: {"cagr": 0.1471278500270421, "ann_vol": 0.17899077628001087, "sharpe": 0.8567407155162248, "sharpe_excess": 0.790209592648777, "max_drawdown": -0.33722737548691006, "total_return": 9.268536810213714, "turnover": 0.05887470807957245, "n_trades": 1}
已回测
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "633_self_consistent_adjoint_policy_iteration", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.07099742830532851, "ann_vol": 0.1167149025500628, "sharpe": 0.6461415490723036, "sharpe_excess": 0.6392795868175432, "max_drawdown": -0.14735070208316814, "total_return": 0.8524275350110189, "turnover": 14.556922659381817, "n_trades": 504}, "oos": {"cagr": 0.06951978003342463, "ann_vol": 0.13294360687436896, "sharpe": 0.5722661151824548, "sharpe_excess": 0.3896114875134466, "max_drawdown": -0.21720551398465582, "total_return": 0.7097453230373287, "turnover": 15.782455352080735, "n_trades": 469}, "full": {"cagr": 0.07030223717330886, "ann_vol": 0.12459599211093839, "sharpe": 0.6077803081573179, "sharpe_excess": 0.5127819262691061, "max_drawdown": -0.2172055139846576, "total_return": 2.1671793142506335, "turnover": 15.133289882257758, "n_trades": 973}, "benchmark": {"cagr": 0.1471278500270421, "ann_vol": 0.17899077628001087, "sharpe": 0.8567407155162248, "sharpe_excess": 0.790209592648777, "max_drawdown": -0.33722737548691006, "total_return": 9.268536810213714, "turnover": 0.05887470807957245, "n_trades": 1}}
```
