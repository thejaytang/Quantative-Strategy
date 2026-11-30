# backtest_results — 739_optimal_portfolio_under_ratio_type_perio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C292；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/739_optimal_portfolio_under_ratio_type_perio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:31:11 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/739_optimal_portfolio_under_ratio_type_perio/logs/run_20261127_193111.log
- 日志 sha256：a52f3167f971e5e44e5cf165ebaffd4f7cfb9eb5e4ab854dc3436fc1c3682f16
- 全样本 n_trades：315
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:28:28.981971+00:00
PRICE_ADJUSTMENT: yfinance split-restated prices; forward ex-date open reinvestment
ROBUSTNESS (IS only)
  default: {"cagr": 0.11720567017498817, "ann_vol": 0.09559115506504476, "sharpe": 1.2075121711112897, "sharpe_excess": 1.1438334792075582, "max_drawdown": -0.13694862411751618, "total_return": 1.1704506195353073, "turnover": 0.3394266331525081, "n_trades": 168}
  alpha_lower: {"cagr": 0.11720567017498862, "ann_vol": 0.09559115506504477, "sharpe": 1.207512171111292, "sharpe_excess": 1.1438334792075602, "max_drawdown": -0.13694862411751563, "total_return": 1.1704506195353153, "turnover": 0.3394266331525069, "n_trades": 168}
  alpha_higher: {"cagr": 0.11720567017498773, "ann_vol": 0.09559115506504481, "sharpe": 1.2075121711112888, "sharpe_excess": 1.1438334792075575, "max_drawdown": -0.13694862411751563, "total_return": 1.1704506195353015, "turnover": 0.3394266331525074, "n_trades": 168}
  narrower_kernel: {"cagr": 0.11720567017498706, "ann_vol": 0.09559115506504473, "sharpe": 1.2075121711112924, "sharpe_excess": 1.1438334792075608, "max_drawdown": -0.13694862411751574, "total_return": 1.170450619535294, "turnover": 0.3394266331525078, "n_trades": 168}
  wider_kernel: {"cagr": 0.11720567017498684, "ann_vol": 0.09559115506504469, "sharpe": 1.207512171111292, "sharpe_excess": 1.1438334792075602, "max_drawdown": -0.13694862411751596, "total_return": 1.1704506195352913, "turnover": 0.3394266331525063, "n_trades": 168}
  no_factor: {"cagr": 0.11720567017498706, "ann_vol": 0.09559115506504476, "sharpe": 1.2075121711112926, "sharpe_excess": 1.143833479207561, "max_drawdown": -0.13694862411751518, "total_return": 1.1704506195352922, "turnover": 0.3394266331525082, "n_trades": 168}
  double_friction: {"cagr": 0.11701609056598739, "ann_vol": 0.09558900300009751, "sharpe": 1.2057610883279006, "sharpe_excess": 1.1420818194880622, "max_drawdown": -0.13698311252240425, "total_return": 1.1678767117939959, "turnover": 0.3393630408704494, "n_trades": 168}
PARAM_COMBOS_TRIED: 7
IS_PREFIX_CHECK: matched the run on truncated raw quotes
IS: {"cagr": 0.11720567017498817, "ann_vol": 0.09559115506504476, "sharpe": 1.2075121711112897, "sharpe_excess": 1.1438334792075582, "max_drawdown": -0.13694862411751618, "total_return": 1.1704506195353073, "turnover": 0.3394266331525081, "n_trades": 168}
OOS: {"cagr": 0.14190899837001414, "ann_vol": 0.15265106997923697, "sharpe": 0.945928208586848, "sharpe_excess": 0.7747040745396188, "max_drawdown": -0.2195307268845238, "total_return": 1.212453674123044, "turnover": 0.6596531518945266, "n_trades": 147}
FULL: {"cagr": 0.1285308003558303, "ann_vol": 0.12516221502549305, "sharpe": 1.028961529486584, "sharpe_excess": 0.9065047597075261, "max_drawdown": -0.21953072688452258, "total_return": 3.802021447693578, "turnover": 0.4871029604500505, "n_trades": 315}
BENCHMARK: {"name": "Monthly equal-risky-ETF weights and fixed BIL allocation", "cagr": 0.06173839246027235, "ann_vol": 0.06180263168475707, "sharpe": 1.0003548843763246, "sharpe_excess": 0.7527782342063071, "max_drawdown": -0.16592104547419906, "total_return": 1.1757466207944574, "turnover": 0.34289718702452865, "n_trades": 780}
RESULTS_JSON: {"strategy": "739_optimal_portfolio_under_ratio_type_perio", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.11720567017498817, "ann_vol": 0.09559115506504476, "sharpe": 1.2075121711112897, "sharpe_excess": 1.1438334792075582, "max_drawdown": -0.13694862411751618, "total_return": 1.1704506195353073, "turnover": 0.3394266331525081, "n_trades": 168}, "oos": {"cagr": 0.14190899837001414, "ann_vol": 0.15265106997923697, "sharpe": 0.945928208586848, "sharpe_excess": 0.7747040745396188, "max_drawdown": -0.2195307268845238, "total_return": 1.212453674123044, "turnover": 0.6596531518945266, "n_trades": 147}, "full": {"cagr": 0.1285308003558303, "ann_vol": 0.12516221502549305, "sharpe": 1.028961529486584, "sharpe_excess": 0.9065047597075261, "max_drawdown": -0.21953072688452258, "total_return": 3.802021447693578, "turnover": 0.4871029604500505, "n_trades": 315}, "benchmark": {"name": "Monthly equal-risky-ETF weights and fixed BIL allocation", "cagr": 0.06173839246027235, "ann_vol": 0.06180263168475707, "sharpe": 1.0003548843763246, "sharpe_excess": 0.7527782342063071, "max_drawdown": -0.16592104547419906, "total_return": 1.1757466207944574, "turnover": 0.34289718702452865, "n_trades": 780}}
```
