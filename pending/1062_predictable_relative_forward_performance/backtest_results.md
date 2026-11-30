# backtest_results — 1062_predictable_relative_forward_performance

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C503；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1062_predictable_relative_forward_performance && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:54:10 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1062_predictable_relative_forward_performance/logs/run_20261129_105410.log
- 日志 sha256：23b9dafc2f7b023467f2d25944a72267c13bfb328d5a8c2fb1d022a1ba0efdb6
- 全样本 n_trades：1682
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:51:44+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return Open and Close
ROBUSTNESS (IS only)
competition_0.3 {"cagr": 0.09020035549738092, "ann_vol": 0.12574564784639217, "sharpe": 0.7499337846040401, "sharpe_excess": 0.7300107157681842, "max_drawdown": -0.17909437561481734, "total_return": 1.1725087554238, "turnover": 2.341027775551274, "n_trades": 974}
competition_0.5 {"cagr": 0.09085666887436439, "ann_vol": 0.12709520026935847, "sharpe": 0.7480513670351001, "sharpe_excess": 0.7283293295563911, "max_drawdown": -0.18104970393163378, "total_return": 1.1842871551453604, "turnover": 2.2709313380084075, "n_trades": 971}
no_competition {"cagr": 0.089418909065474, "ann_vol": 0.12344738832485624, "sharpe": 0.7557628505872329, "sharpe_excess": 0.7354836563941821, "max_drawdown": -0.1759321220464506, "total_return": 1.1585583161647288, "turnover": 2.4358760024435613, "n_trades": 973}
shorter_window {"cagr": 0.08698508903018731, "ann_vol": 0.11871507622865397, "sharpe": 0.7622236178636892, "sharpe_excess": 0.7411970164288746, "max_drawdown": -0.1696262899225962, "total_return": 1.1156182355638502, "turnover": 2.6963675149310564, "n_trades": 967}
longer_window {"cagr": 0.09407501189519851, "ann_vol": 0.12335129724098552, "sharpe": 0.7907888160382928, "sharpe_excess": 0.7703950054873933, "max_drawdown": -0.1816200264173593, "total_return": 1.2428699720089251, "turnover": 2.3245865474770318, "n_trades": 970}
double_cost {"cagr": 0.0879533537541144, "ann_vol": 0.126444950705959, "sharpe": 0.7301626458725546, "sharpe_excess": 0.7103678495584975, "max_drawdown": -0.1805082250144454, "total_return": 1.1326096110033803, "turnover": 2.303945758820583, "n_trades": 974}
IS: {"cagr": 0.09046416466778906, "ann_vol": 0.12644962666192475, "sharpe": 0.7483757103459235, "sharpe_excess": 0.7285587850712497, "max_drawdown": -0.18019736855389745, "total_return": 1.1772363535508723, "turnover": 2.3046855322030027, "n_trades": 974}
OOS: {"cagr": 0.06152443553032971, "ann_vol": 0.1350813519572542, "sharpe": 0.5099573150889611, "sharpe_excess": 0.32265769708146025, "max_drawdown": -0.30683448195786034, "total_return": 0.5173940721438914, "turnover": 3.4126801846351245, "n_trades": 708}
FULL: {"cagr": 0.07771080256242469, "ann_vol": 0.13028133060461874, "sharpe": 0.6399313443615647, "sharpe_excess": 0.5442405659646123, "max_drawdown": -0.3068344819578609, "total_return": 2.3037255365342504, "turnover": 2.7892955193502535, "n_trades": 1682}
BENCHMARK: {"cagr": 0.1397963467286769, "ann_vol": 0.17208480923095856, "sharpe": 0.846829708135443, "sharpe_excess": 0.774372297656469, "max_drawdown": -0.3371726540123624, "total_return": 7.080386422687651, "turnover": 0.0625616927803806, "n_trades": 1}
BENCHMARK_SYMBOL: SPY
LOOK_AHEAD_SELF_CHECK: close-to-open lag, lagged VIX, adjusted price ratios, exact IS prefix
PARAM_COMBOS_TRIED: 7
已回测 · 待审查
RESULTS_JSON: {"strategy": "1062_predictable_relative_forward_performance", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.09046416466778906, "ann_vol": 0.12644962666192475, "sharpe": 0.7483757103459235, "sharpe_excess": 0.7285587850712497, "max_drawdown": -0.18019736855389745, "total_return": 1.1772363535508723, "turnover": 2.3046855322030027, "n_trades": 974}, "oos": {"cagr": 0.06152443553032971, "ann_vol": 0.1350813519572542, "sharpe": 0.5099573150889611, "sharpe_excess": 0.32265769708146025, "max_drawdown": -0.30683448195786034, "total_return": 0.5173940721438914, "turnover": 3.4126801846351245, "n_trades": 708}, "full": {"cagr": 0.07771080256242469, "ann_vol": 0.13028133060461874, "sharpe": 0.6399313443615647, "sharpe_excess": 0.5442405659646123, "max_drawdown": -0.3068344819578609, "total_return": 2.3037255365342504, "turnover": 2.7892955193502535, "n_trades": 1682}, "benchmark": {"cagr": 0.1397963467286769, "ann_vol": 0.17208480923095856, "sharpe": 0.846829708135443, "sharpe_excess": 0.774372297656469, "max_drawdown": -0.3371726540123624, "total_return": 7.080386422687651, "turnover": 0.0625616927803806, "n_trades": 1}}
```
