# backtest_results — 1008_optimal_portfolio_under_ratio_type_perio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C427；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1008_optimal_portfolio_under_ratio_type_perio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 00:09:59 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1008_optimal_portfolio_under_ratio_type_perio/logs/run_20261129_000959.log
- 日志 sha256：3f2684e9e63f8fe4e933cf5a1347662d6edd3a186af040d36a1b2de6923955a2
- 全样本 n_trades：435
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:08:04+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close plus ex-date distributions reinvested at open
ROBUSTNESS: IS only
  lookback_210: {"cagr": 0.14205884192898433, "ann_vol": 0.15830934059436008, "sharpe": 0.9186131203655087, "sharpe_excess": 0.9140851806941369, "max_drawdown": -0.23072523665191869, "total_return": 2.2999666958305762, "turnover": 5.852252782884386, "n_trades": 246}
  lookback_294: {"cagr": 0.11679098146950251, "ann_vol": 0.15815566236698694, "sharpe": 0.7777703312509108, "sharpe_excess": 0.7735334828195521, "max_drawdown": -0.20695416454632698, "total_return": 1.6988328623871083, "turnover": 4.075387342986183, "n_trades": 223}
  no_factors: {"cagr": 0.1261796282435672, "ann_vol": 0.1581320202963145, "sharpe": 0.8308513377113745, "sharpe_excess": 0.8264508639437983, "max_drawdown": -0.20671922743241378, "total_return": 1.9097429599870264, "turnover": 3.161290325714647, "n_trades": 222}
  higher_costs: {"cagr": 0.1278821582991314, "ann_vol": 0.15967309558594023, "sharpe": 0.8338390148461925, "sharpe_excess": 0.8294777271615743, "max_drawdown": -0.23189257419124476, "total_return": 1.9495200529666286, "turnover": 4.894759719659238, "n_trades": 240}
IS: {"cagr": 0.1362024861571134, "ann_vol": 0.15966122835342622, "sharpe": 0.879940841379592, "sharpe_excess": 0.8755339680321992, "max_drawdown": -0.22770891189985598, "total_return": 2.1509494053668456, "turnover": 4.898587365868187, "n_trades": 240}
OOS: {"cagr": 0.10814145617165649, "ann_vol": 0.18790744171377127, "sharpe": 0.6410928191372994, "sharpe_excess": 0.5117270765865638, "max_drawdown": -0.329747907681853, "total_return": 1.2692209975997075, "turnover": 4.488769406508035, "n_trades": 195}
FULL: {"cagr": 0.12291797480524003, "ann_vol": 0.17349953382117084, "sharpe": 0.7554721654329696, "sharpe_excess": 0.6874810981541748, "max_drawdown": -0.3297479076818526, "total_return": 6.150200553032767, "turnover": 4.705850247937114, "n_trades": 435}
BENCHMARK (SPY buy and hold): {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648338, "sharpe": 0.856888248905662, "sharpe_excess": 0.7907376988560971, "max_drawdown": -0.33722737548691084, "total_return": 9.27366851276752, "turnover": 0.05890413072229086, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1008_ optimal_portfolio_under_ratio_type_perio", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.1362024861571134, "ann_vol": 0.15966122835342622, "sharpe": 0.879940841379592, "sharpe_excess": 0.8755339680321992, "max_drawdown": -0.22770891189985598, "total_return": 2.1509494053668456, "turnover": 4.898587365868187, "n_trades": 240}, "oos": {"cagr": 0.10814145617165649, "ann_vol": 0.18790744171377127, "sharpe": 0.6410928191372994, "sharpe_excess": 0.5117270765865638, "max_drawdown": -0.329747907681853, "total_return": 1.2692209975997075, "turnover": 4.488769406508035, "n_trades": 195}, "full": {"cagr": 0.12291797480524003, "ann_vol": 0.17349953382117084, "sharpe": 0.7554721654329696, "sharpe_excess": 0.6874810981541748, "max_drawdown": -0.3297479076818526, "total_return": 6.150200553032767, "turnover": 4.705850247937114, "n_trades": 435}, "benchmark": {"cagr": 0.1471616273694496, "ann_vol": 0.17899525218648338, "sharpe": 0.856888248905662, "sharpe_excess": 0.7907376988560971, "max_drawdown": -0.33722737548691084, "total_return": 9.27366851276752, "turnover": 0.05890413072229086, "n_trades": 1}}
```
