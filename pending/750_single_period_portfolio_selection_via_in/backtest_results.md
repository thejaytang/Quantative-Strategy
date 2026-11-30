# backtest_results — 750_single_period_portfolio_selection_via_in

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C301；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/750_single_period_portfolio_selection_via_in && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:39:02 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/750_single_period_portfolio_selection_via_in/logs/run_20261127_193902.log
- 日志 sha256：df82f1b747d74d66c8229f390f7a4a331f298a8f1c125afac7ae56efd37c5a32
- 全样本 n_trades：124
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:36:16+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized quotes and forward total-return units with ex-date distributions reinvested at the open
ROBUSTNESS (IS only, default settings fixed before the run)
IS rho=0.25: {"cagr": 0.018236283788488405, "ann_vol": 0.1463805815053684, "sharpe": 0.19688206146824466, "sharpe_excess": 0.1806988684274238, "max_drawdown": -0.26391055557385645, "total_return": 0.17628494066388956, "turnover": 6.071652264271634, "n_trades": 57}
IS rho=0.75: {"cagr": 0.02163199896989365, "ann_vol": 0.14348478286696112, "sharpe": 0.2211340778502974, "sharpe_excess": 0.2046160029307482, "max_drawdown": -0.2545606539058848, "total_return": 0.2120006511909709, "turnover": 5.874765709637489, "n_trades": 70}
IS cost and slippage x2: {"cagr": 0.017549601350632438, "ann_vol": 0.14466615100701816, "sharpe": 0.19282822605219385, "sharpe_excess": 0.17646023153347065, "max_drawdown": -0.26062651823458516, "total_return": 0.16917727727929255, "turnover": 5.918847726542349, "n_trades": 65}
LOOK_AHEAD_CHECK: Close-only trailing inputs, fill at +1 session open. ETF prices and ex-date distributions only. Split-normalized quotes and forward links. Robustness ends in IS, and OOS uses unchanged default parameters.
DEFAULT IS: {"cagr": 0.020568160513277922, "ann_vol": 0.14467891688159398, "sharpe": 0.21329785619528435, "sharpe_excess": 0.19691694348966707, "max_drawdown": -0.25486969009164506, "total_return": 0.2007090585503859, "turnover": 5.921569327846191, "n_trades": 65}
BENCHMARK IS: {"cagr": 0.05544181445044205, "ann_vol": 0.08705304449450396, "sharpe": 0.6634474307877505, "sharpe_excess": 0.6354187574036765, "max_drawdown": -0.10677600808767318, "total_return": 0.6238155329805346, "turnover": 0.3861333465078595, "n_trades": 432}
DEFAULT OOS: {"cagr": 0.13152605465804612, "ann_vol": 0.15812834291358735, "sharpe": 0.8608545041366941, "sharpe_excess": 0.7015016782214228, "max_drawdown": -0.2947913001812056, "total_return": 1.3702823973092189, "turnover": 6.038690006933289, "n_trades": 59}
BENCHMARK OOS: {"cagr": 0.12225900322562988, "ann_vol": 0.10707360179733255, "sharpe": 1.1310615078782646, "sharpe_excess": 0.8950593790786907, "max_drawdown": -0.19769345145653028, "total_return": 1.2379818428651208, "turnover": 0.2786878961755446, "n_trades": 336}
DEFAULT FULL: {"cagr": 0.06769278629285536, "ann_vol": 0.15072587346302418, "sharpe": 0.510200444799511, "sharpe_excess": 0.42810345839497704, "max_drawdown": -0.29479130018120625, "total_return": 1.8460195457716981, "turnover": 5.97279507217852, "n_trades": 124}
BENCHMARK FULL: {"cagr": 0.08416207079835236, "ann_vol": 0.096330662664286, "sharpe": 0.887190205962387, "sharpe_excess": 0.7582564054369344, "max_drawdown": -0.19769345145653183, "total_return": 2.634069678972776, "turnover": 0.33913931256529634, "n_trades": 768}
PARAM_COMBOS_TRIED: 4
BACKTEST_STATUS: 已回测
RESULTS_JSON: {"strategy": "750_single_period_portfolio_selection_via_in", "data_range": {"data_start": "2007-07-02", "start": "2010-01-04", "is_end": "2018-12-31", "oos_start": "2019-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.020568160513277922, "ann_vol": 0.14467891688159398, "sharpe": 0.21329785619528435, "sharpe_excess": 0.19691694348966707, "max_drawdown": -0.25486969009164506, "total_return": 0.2007090585503859, "turnover": 5.921569327846191, "n_trades": 65}, "oos": {"cagr": 0.13152605465804612, "ann_vol": 0.15812834291358735, "sharpe": 0.8608545041366941, "sharpe_excess": 0.7015016782214228, "max_drawdown": -0.2947913001812056, "total_return": 1.3702823973092189, "turnover": 6.038690006933289, "n_trades": 59}, "full": {"cagr": 0.06769278629285536, "ann_vol": 0.15072587346302418, "sharpe": 0.510200444799511, "sharpe_excess": 0.42810345839497704, "max_drawdown": -0.29479130018120625, "total_return": 1.8460195457716981, "turnover": 5.97279507217852, "n_trades": 124}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.08416207079835236, "ann_vol": 0.096330662664286, "sharpe": 0.887190205962387, "sharpe_excess": 0.7582564054369344, "max_drawdown": -0.19769345145653183, "total_return": 2.634069678972776, "turnover": 0.33913931256529634, "n_trades": 768, "is": {"cagr": 0.05544181445044205, "ann_vol": 0.08705304449450396, "sharpe": 0.6634474307877505, "sharpe_excess": 0.6354187574036765, "max_drawdown": -0.10677600808767318, "total_return": 0.6238155329805346, "turnover": 0.3861333465078595, "n_trades": 432}, "oos": {"cagr": 0.12225900322562988, "ann_vol": 0.10707360179733255, "sharpe": 1.1310615078782646, "sharpe_excess": 0.8950593790786907, "max_drawdown": -0.19769345145653028, "total_return": 1.2379818428651208, "turnover": 0.2786878961755446, "n_trades": 336}, "full": {"cagr": 0.08416207079835236, "ann_vol": 0.096330662664286, "sharpe": 0.887190205962387, "sharpe_excess": 0.7582564054369344, "max_drawdown": -0.19769345145653183, "total_return": 2.634069678972776, "turnover": 0.33913931256529634, "n_trades": 768}}}
```
