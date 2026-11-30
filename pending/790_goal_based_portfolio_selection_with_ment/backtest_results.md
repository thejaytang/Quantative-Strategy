# backtest_results — 790_goal_based_portfolio_selection_with_ment

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C325；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/790_goal_based_portfolio_selection_with_ment && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:57:59 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/790_goal_based_portfolio_selection_with_ment/logs/run_20261127_195759.log
- 日志 sha256：a1d97f794854b2903060812fe6b80163b11ca43f507b835df7b8553461adb394
- 全样本 n_trades：46
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:54:25+00:00
SOURCE_FETCH_TIMES: {"AGG": "2026-11-27T18:54:25+00:00", "SPY": "2026-11-27T18:54:25+00:00", "BIL": "2026-11-27T18:54:25+00:00"}
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, forward total return with ex-date open reinvestment
SPLIT_EVENTS: {"AGG": 0, "SPY": 0, "BIL": 1}
ROBUSTNESS (IS ONLY)
growth_to_safety_penalty=0.20: {"cagr": 0.0679825168749475, "ann_vol": 0.0731898556139636, "sharpe": 0.9353611268868022, "sharpe_excess": 0.900175059634586, "max_drawdown": -0.1428955710801495, "total_return": 0.9283596405744707, "turnover": 1.0892893564623267, "n_trades": 29, "goals": {"growth": {"due": 4, "met": 4, "mean_shortfall_fraction": 0.0}, "safety": {"due": 5, "met": 1, "mean_shortfall_fraction": 0.0007243362678797993}}}
growth_to_safety_penalty=0.40: {"cagr": 0.0679825168749475, "ann_vol": 0.0731898556139636, "sharpe": 0.9353611268868022, "sharpe_excess": 0.900175059634586, "max_drawdown": -0.1428955710801495, "total_return": 0.9283596405744707, "turnover": 1.0892893564623267, "n_trades": 29, "goals": {"growth": {"due": 4, "met": 4, "mean_shortfall_fraction": 0.0}, "safety": {"due": 5, "met": 1, "mean_shortfall_fraction": 0.0007243362678797993}}}
commission_and_slippage_x2: {"cagr": 0.0676380441050326, "ann_vol": 0.07317948681253969, "sharpe": 0.9310740287551456, "sharpe_excess": 0.8958934173921617, "max_drawdown": -0.14289557108014883, "total_return": 0.9221586692789534, "turnover": 1.0890659945757466, "n_trades": 29, "goals": {"growth": {"due": 4, "met": 4, "mean_shortfall_fraction": 0.0}, "safety": {"due": 5, "met": 0, "mean_shortfall_fraction": 0.0012545835466399647}}}
no_goal_transfers: {"cagr": 0.06879938373355632, "ann_vol": 0.0740518514101654, "sharpe": 0.9356588221310584, "sharpe_excess": 0.9008903739501528, "max_drawdown": -0.1428955710801495, "total_return": 0.9431363557680625, "turnover": 1.0726246024792487, "n_trades": 24, "goals": {"growth": {"due": 4, "met": 4, "mean_shortfall_fraction": 0.0}, "safety": {"due": 5, "met": 1, "mean_shortfall_fraction": 0.031119208869982005}}}
PARAM_COMBOS_TRIED: 5
GOAL_DIAGNOSTICS: {"growth": {"due": 7, "met": 6, "mean_shortfall_fraction": 0.01053737395363825}, "safety": {"due": 8, "met": 2, "mean_shortfall_fraction": 0.0015148830151971993}}
STRATEGY IS: {"cagr": 0.0679825168749475, "ann_vol": 0.0731898556139636, "sharpe": 0.9353611268868022, "sharpe_excess": 0.900175059634586, "max_drawdown": -0.1428955710801495, "total_return": 0.9283596405744707, "turnover": 1.0892893564623267, "n_trades": 29}
BENCHMARK 60% SPY / 40% AGG monthly IS: {"cagr": 0.09244433460049106, "ann_vol": 0.096000742148852, "sharpe": 0.969183360572412, "sharpe_excess": 0.9420635960729917, "max_drawdown": -0.18330713517056452, "total_return": 1.4175955897809942, "turnover": 0.2838901428182746, "n_trades": 240}
STRATEGY OOS: {"cagr": 0.097038335878185, "ann_vol": 0.09350936356733393, "sharpe": 1.0374511510947242, "sharpe_excess": 0.7949171414445456, "max_drawdown": -0.16990796929338237, "total_return": 0.7418534160799457, "turnover": 1.0784134825459293, "n_trades": 17}
BENCHMARK 60% SPY / 40% AGG monthly OOS: {"cagr": 0.10814941671521594, "ann_vol": 0.12443899834881773, "sharpe": 0.887821442584675, "sharpe_excess": 0.7055172440869838, "max_drawdown": -0.21605043037809746, "total_return": 0.8502737105999747, "turnover": 0.23089972867059302, "n_trades": 144}
STRATEGY FULL: {"cagr": 0.07878895165906763, "ann_vol": 0.0814007633005637, "sharpe": 0.9725693563566079, "sharpe_excess": 0.8485732684680132, "max_drawdown": -0.16990796929338203, "total_return": 2.358919827365345, "turnover": 1.085210228391348, "n_trades": 46}
BENCHMARK 60% SPY / 40% AGG monthly FULL: {"cagr": 0.09830845965649315, "ann_vol": 0.10753788760527018, "sharpe": 0.926021426761533, "sharpe_excess": 0.832046704193536, "max_drawdown": -0.216050430378097, "total_return": 3.473213562634222, "turnover": 0.2640154470003414, "n_trades": 384}
已回测
RESULTS_JSON: {"strategy": "790_goal_based_portfolio_selection_with_ment", "data_range": {"start": "2009-01-02", "end": "2024-12-31"}, "is": {"cagr": 0.0679825168749475, "ann_vol": 0.0731898556139636, "sharpe": 0.9353611268868022, "sharpe_excess": 0.900175059634586, "max_drawdown": -0.1428955710801495, "total_return": 0.9283596405744707, "turnover": 1.0892893564623267, "n_trades": 29}, "oos": {"cagr": 0.097038335878185, "ann_vol": 0.09350936356733393, "sharpe": 1.0374511510947242, "sharpe_excess": 0.7949171414445456, "max_drawdown": -0.16990796929338237, "total_return": 0.7418534160799457, "turnover": 1.0784134825459293, "n_trades": 17}, "full": {"cagr": 0.07878895165906763, "ann_vol": 0.0814007633005637, "sharpe": 0.9725693563566079, "sharpe_excess": 0.8485732684680132, "max_drawdown": -0.16990796929338203, "total_return": 2.358919827365345, "turnover": 1.085210228391348, "n_trades": 46}, "benchmark": {"name": "60% SPY / 40% AGG monthly", "is": {"cagr": 0.09244433460049106, "ann_vol": 0.096000742148852, "sharpe": 0.969183360572412, "sharpe_excess": 0.9420635960729917, "max_drawdown": -0.18330713517056452, "total_return": 1.4175955897809942, "turnover": 0.2838901428182746, "n_trades": 240}, "oos": {"cagr": 0.10814941671521594, "ann_vol": 0.12443899834881773, "sharpe": 0.887821442584675, "sharpe_excess": 0.7055172440869838, "max_drawdown": -0.21605043037809746, "total_return": 0.8502737105999747, "turnover": 0.23089972867059302, "n_trades": 144}, "full": {"cagr": 0.09830845965649315, "ann_vol": 0.10753788760527018, "sharpe": 0.926021426761533, "sharpe_excess": 0.832046704193536, "max_drawdown": -0.216050430378097, "total_return": 3.473213562634222, "turnover": 0.2640154470003414, "n_trades": 384}}}
```
