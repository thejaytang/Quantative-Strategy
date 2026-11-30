# backtest_results — 1091_hierarchical_multi_task_learning_with_li

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C551；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1091_hierarchical_multi_task_learning_with_li && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:52:19 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1091_hierarchical_multi_task_learning_with_li/logs/run_20261129_145219.log
- 日志 sha256：05ddd43965fd6db4b51179d8a3da2d9d660f2d331dc5672592c58bd6996a7a9d
- 全样本 n_trades：1179
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:48:10+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC and ex-date distributions; BIL Adj Close
LOOK_AHEAD_CHECK: exact IS prefix match; 6 chronological model fits
ROBUSTNESS (IS only)
  lookback=15 {"cagr": 0.18864335143602062, "ann_vol": 0.26539963575760245, "sharpe": 0.7839227250783818, "sharpe_excess": 0.745640787929667, "max_drawdown": -0.43695561139903927, "total_return": 1.30225585435982, "turnover": 18.497678050814244, "n_trades": 606}
  lookback=30 {"cagr": 0.2488395426588368, "ann_vol": 0.25105016191794144, "sharpe": 1.0107044918584611, "sharpe_excess": 0.9702579023685264, "max_drawdown": -0.2875549669476303, "total_return": 1.9220176967111477, "turnover": 17.886929895788292, "n_trades": 581}
  risk_weight=0.2 {"cagr": 0.33299900651671366, "ann_vol": 0.27395895227494116, "sharpe": 1.186098651242312, "sharpe_excess": 1.149103065556876, "max_drawdown": -0.25921025938716125, "total_return": 3.002703719845565, "turnover": 19.92503889621861, "n_trades": 605}
  friction_x2 {"cagr": 0.3077960440931611, "ann_vol": 0.2823730495332984, "sharpe": 1.0912184419538136, "sharpe_excess": 1.055330852739572, "max_drawdown": -0.27615086334648486, "total_return": 2.6504956846513, "turnover": 20.04891985789666, "n_trades": 607}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.3486679958057797, "ann_vol": 0.28247036034233003, "sharpe": 1.1999976084508392, "sharpe_excess": 1.1641326948636692, "max_drawdown": -0.2601369238102864, "total_return": 3.234902579394242, "turnover": 20.021745000208284, "n_trades": 608}
OOS: {"cagr": -0.09441885829456875, "ann_vol": 0.2944031183283133, "sharpe": -0.18984213403702185, "sharpe_excess": -0.2976669805933134, "max_drawdown": -0.5609384043686985, "total_return": -0.3791136910056394, "turnover": 17.318199387401506, "n_trades": 571}
FULL: {"cagr": 0.1055907370297895, "ann_vol": 0.2886947936087192, "sharpe": 0.49167339991045017, "sharpe_excess": 0.41918643666635924, "max_drawdown": -0.5609384043686971, "total_return": 1.6293930314707934, "turnover": 18.67275705743572, "n_trades": 1179}
BENCHMARK 510300.SS IS: {"cagr": 0.10859243822373732, "ann_vol": 0.198226317183694, "sharpe": 0.6194762257075955, "sharpe_excess": 0.567997630554715, "max_drawdown": -0.3129127530217969, "total_return": 0.6445316707374462, "turnover": 0.20692645242662322, "n_trades": 1}
BENCHMARK 510300.SS OOS: {"cagr": -0.003912682204476714, "ann_vol": 0.18215002421766044, "sharpe": 0.0694252256901969, "sharpe_excess": -0.1048641575354689, "max_drawdown": -0.4215789682985025, "total_return": -0.018663138235271437, "turnover": 0.0, "n_trades": 0}
BENCHMARK 510300.SS FULL: {"cagr": 0.05095115950314355, "ann_vol": 0.19036690585887525, "sharpe": 0.35633616145003416, "sharpe_excess": 0.2464022195556174, "max_drawdown": -0.4215789682985036, "total_return": 0.6138395488341866, "turnover": 0.10367637665874489, "n_trades": 1}
RESULTS_JSON: {"strategy": "1091_hierarchical_multi_task_learning_with_li", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.3486679958057797, "ann_vol": 0.28247036034233003, "sharpe": 1.1999976084508392, "sharpe_excess": 1.1641326948636692, "max_drawdown": -0.2601369238102864, "total_return": 3.234902579394242, "turnover": 20.021745000208284, "n_trades": 608}, "oos": {"cagr": -0.09441885829456875, "ann_vol": 0.2944031183283133, "sharpe": -0.18984213403702185, "sharpe_excess": -0.2976669805933134, "max_drawdown": -0.5609384043686985, "total_return": -0.3791136910056394, "turnover": 17.318199387401506, "n_trades": 571}, "full": {"cagr": 0.1055907370297895, "ann_vol": 0.2886947936087192, "sharpe": 0.49167339991045017, "sharpe_excess": 0.41918643666635924, "max_drawdown": -0.5609384043686971, "total_return": 1.6293930314707934, "turnover": 18.67275705743572, "n_trades": 1179}, "benchmark": {"ticker": "510300.SS", "is": {"cagr": 0.10859243822373732, "ann_vol": 0.198226317183694, "sharpe": 0.6194762257075955, "sharpe_excess": 0.567997630554715, "max_drawdown": -0.3129127530217969, "total_return": 0.6445316707374462, "turnover": 0.20692645242662322, "n_trades": 1}, "oos": {"cagr": -0.003912682204476714, "ann_vol": 0.18215002421766044, "sharpe": 0.0694252256901969, "sharpe_excess": -0.1048641575354689, "max_drawdown": -0.4215789682985025, "total_return": -0.018663138235271437, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.05095115950314355, "ann_vol": 0.19036690585887525, "sharpe": 0.35633616145003416, "sharpe_excess": 0.2464022195556174, "max_drawdown": -0.4215789682985036, "total_return": 0.6138395488341866, "turnover": 0.10367637665874489, "n_trades": 1}}}
```
