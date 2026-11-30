# backtest_results — 630_self_consistent_adjoint_policy_iteration

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C219；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/630_self_consistent_adjoint_policy_iteration && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:40:34 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/630_self_consistent_adjoint_policy_iteration/logs/run_20261127_184034.log
- 日志 sha256：6a94c2ccee6bfcd724bdd4b29d67080a5a0f1994a41edb8a6e88f8d308e5925f
- 全样本 n_trades：324
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:37:32+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close
ROBUSTNESS (IS only)
  lookback_100: {"cagr": 0.11776840339373962, "ann_vol": 0.18920195156873637, "sharpe": 0.6831652214411424, "sharpe_excess": 0.6708427626439488, "max_drawdown": -0.24299513499163272, "total_return": 2.0391406581250164, "turnover": 14.531987496609215, "n_trades": 167}
  lookback_140: {"cagr": 0.09859512394830738, "ann_vol": 0.17821691074494597, "sharpe": 0.616912184673963, "sharpe_excess": 0.6038339918746188, "max_drawdown": -0.23814439292581746, "total_return": 1.5569866114960478, "turnover": 16.387408771363827, "n_trades": 215}
  myopic_no_continuation: {"cagr": 0.09379857560464666, "ann_vol": 0.18452713523538591, "sharpe": 0.5782156169156332, "sharpe_excess": 0.565527458809308, "max_drawdown": -0.2723184606256176, "total_return": 1.447684747387326, "turnover": 15.968837869858746, "n_trades": 194}
  higher_friction: {"cagr": 0.08236278276518072, "ann_vol": 0.18470486971847463, "sharpe": 0.5209182133098189, "sharpe_excess": 0.5082847753147303, "max_drawdown": -0.2781605082242026, "total_return": 1.2038544291320479, "turnover": 15.974472085171584, "n_trades": 191}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: prior-close windows, later opening fills, market-close ETF factors, consistent adjusted prices, and identical IS targets with or without OOS data
IS: {"cagr": 0.09455023879924807, "ann_vol": 0.18457547734991528, "sharpe": 0.5818354996883832, "sharpe_excess": 0.5691456224016044, "max_drawdown": -0.2711734461655051, "total_return": 1.4645305824421828, "turnover": 15.985146249650635, "n_trades": 191}
OOS: {"cagr": 0.1681497901555915, "ann_vol": 0.2228817390874323, "sharpe": 0.8096043468471618, "sharpe_excess": 0.6960522827809771, "max_drawdown": -0.3341046104631379, "total_return": 1.9608631967112657, "turnover": 14.815611303645381, "n_trades": 133}
FULL: {"cagr": 0.12426495291410689, "ann_vol": 0.2012148939261294, "sharpe": 0.6831568930650891, "sharpe_excess": 0.6245565103462648, "max_drawdown": -0.33410461046313766, "total_return": 6.297137898722401, "turnover": 15.503766103493184, "n_trades": 324}
BENCHMARK (SPY): {"is": {"cagr": 0.12995782480093943, "ann_vol": 0.164633647815136, "sharpe": 0.824712010814026, "sharpe_excess": 0.8098763305106159, "max_drawdown": -0.27131718376472513, "total_return": 2.3867261538647133, "turnover": 0.10008892026773628, "n_trades": 1}, "oos": {"cagr": 0.1722365958321268, "ann_vol": 0.19775766361042954, "sharpe": 0.9029495537477993, "sharpe_excess": 0.7749501215870236, "max_drawdown": -0.3371727693638181, "total_return": 2.033971153980345, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14717189850165524, "ann_vol": 0.17899382155078844, "sharpe": 0.8569437233902503, "sharpe_excess": 0.7907793737681751, "max_drawdown": -0.33717276936381824, "total_return": 9.275229457256406, "turnover": 0.05889235813695614, "n_trades": 1}}
RESULTS_JSON: {"strategy": "630_self_consistent_adjoint_policy_iteration", "data_range": {"start": "2009-01-02", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.09455023879924807, "ann_vol": 0.18457547734991528, "sharpe": 0.5818354996883832, "sharpe_excess": 0.5691456224016044, "max_drawdown": -0.2711734461655051, "total_return": 1.4645305824421828, "turnover": 15.985146249650635, "n_trades": 191}, "oos": {"cagr": 0.1681497901555915, "ann_vol": 0.2228817390874323, "sharpe": 0.8096043468471618, "sharpe_excess": 0.6960522827809771, "max_drawdown": -0.3341046104631379, "total_return": 1.9608631967112657, "turnover": 14.815611303645381, "n_trades": 133}, "full": {"cagr": 0.12426495291410689, "ann_vol": 0.2012148939261294, "sharpe": 0.6831568930650891, "sharpe_excess": 0.6245565103462648, "max_drawdown": -0.33410461046313766, "total_return": 6.297137898722401, "turnover": 15.503766103493184, "n_trades": 324}, "benchmark": {"ticker": "SPY", "cagr": 0.14717189850165524, "ann_vol": 0.17899382155078844, "sharpe": 0.8569437233902503, "sharpe_excess": 0.7907793737681751, "max_drawdown": -0.33717276936381824, "total_return": 9.275229457256406, "turnover": 0.05889235813695614, "n_trades": 1, "is": {"cagr": 0.12995782480093943, "ann_vol": 0.164633647815136, "sharpe": 0.824712010814026, "sharpe_excess": 0.8098763305106159, "max_drawdown": -0.27131718376472513, "total_return": 2.3867261538647133, "turnover": 0.10008892026773628, "n_trades": 1}, "oos": {"cagr": 0.1722365958321268, "ann_vol": 0.19775766361042954, "sharpe": 0.9029495537477993, "sharpe_excess": 0.7749501215870236, "max_drawdown": -0.3371727693638181, "total_return": 2.033971153980345, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14717189850165524, "ann_vol": 0.17899382155078844, "sharpe": 0.8569437233902503, "sharpe_excess": 0.7907793737681751, "max_drawdown": -0.33717276936381824, "total_return": 9.275229457256406, "turnover": 0.05889235813695614, "n_trades": 1}}}
```
