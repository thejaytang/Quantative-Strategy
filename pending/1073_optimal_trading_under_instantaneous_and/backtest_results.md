# backtest_results — 1073_optimal_trading_under_instantaneous_and

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C515；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1073_optimal_trading_under_instantaneous_and && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 13:08:17 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1073_optimal_trading_under_instantaneous_and/logs/run_20261129_130817.log
- 日志 sha256：c21d264b73f5d20ef811a7a8cd6f3421de5689729090e7931bb13d4503e618c7
- 全样本 n_trades：1502
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T11:14:25+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-adjusted open/close; ex-date reinvestment at close
ROBUSTNESS (IS ONLY)
  fast_vol_window=4: {"cagr": 0.024540174106531865, "ann_vol": 0.06569517763854074, "sharpe": 0.4019553847642315, "sharpe_excess": 0.3736205427102422, "max_drawdown": -0.14802742923347778, "total_return": 0.2437100716795697, "turnover": 3.2735062145672247, "n_trades": 767}
  fast_vol_window=6: {"cagr": 0.025708066886985792, "ann_vol": 0.06642751491376249, "sharpe": 0.4154038011066988, "sharpe_excess": 0.38733658691906303, "max_drawdown": -0.13947703026603253, "total_return": 0.2565222838421026, "turnover": 2.5439352026638424, "n_trades": 732}
  cost_and_slippage_x2: {"cagr": 0.02900360823750936, "ann_vol": 0.06273321739005475, "sharpe": 0.4871980473256897, "sharpe_excess": 0.4569125833390224, "max_drawdown": -0.13453639361576475, "total_return": 0.293310505386045, "turnover": 1.400045111934824, "n_trades": 450}
  slow_variance_only: {"cagr": 0.035574496378573794, "ann_vol": 0.06985074114439298, "sharpe": 0.5354514689443551, "sharpe_excess": 0.5081638514471886, "max_drawdown": -0.1438804256297701, "total_return": 0.3695310192968497, "turnover": 1.2622305972821792, "n_trades": 668}
IS: {"cagr": 0.02476292699974758, "ann_vol": 0.0661173880482465, "sharpe": 0.4030967453048279, "sharpe_excess": 0.37495163948179167, "max_drawdown": -0.14480384926046241, "total_return": 0.2461447524430702, "turnover": 2.851534478164535, "n_trades": 751}
BENCHMARK IS (SPY buy and hold): {"cagr": 0.0700396952490443, "ann_vol": 0.21321610560907409, "sharpe": 0.4239975502487083, "sharpe_excess": 0.4136347379630901, "max_drawdown": -0.5255978392539322, "total_return": 0.8385791669096512, "turnover": 0.11080656456442396, "n_trades": 1}
OOS: {"cagr": 0.05131347608319192, "ann_vol": 0.07602285269691827, "sharpe": 0.6964438923537545, "sharpe_excess": 0.40224975141395247, "max_drawdown": -0.13182847802792663, "total_return": 0.5670131765401811, "turnover": 3.1126618323564426, "n_trades": 751}
BENCHMARK OOS (SPY buy and hold): {"cagr": 0.1507252382105777, "ann_vol": 0.18479973952999035, "sharpe": 0.8525462017478597, "sharpe_excess": 0.7314524674643039, "max_drawdown": -0.3369981365621447, "total_return": 2.526087128238813, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.037938655227438556, "ann_vol": 0.0712339759113147, "sharpe": 0.5584998305042245, "sharpe_excess": 0.38866698000414013, "max_drawdown": -0.14480384926046241, "total_return": 0.9527252469547047, "turnover": 2.981954013422228, "n_trades": 1502}
BENCHMARK FULL (SPY buy and hold): {"cagr": 0.10960482388863779, "ann_vol": 0.1995193051889141, "sharpe": 0.6211912475217728, "sharpe_excess": 0.5591295405638326, "max_drawdown": -0.5255978392539322, "total_return": 5.482990334688241, "turnover": 0.055464447310123455, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
已回测 | pending review
RESULTS_JSON: {"strategy": "1073_optimal_trading_under_instantaneous_and", "data_range": {"start": "2008-01-02", "is_end": "2016-12-30", "oos_start": "2017-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.02476292699974758, "ann_vol": 0.0661173880482465, "sharpe": 0.4030967453048279, "sharpe_excess": 0.37495163948179167, "max_drawdown": -0.14480384926046241, "total_return": 0.2461447524430702, "turnover": 2.851534478164535, "n_trades": 751}, "oos": {"cagr": 0.05131347608319192, "ann_vol": 0.07602285269691827, "sharpe": 0.6964438923537545, "sharpe_excess": 0.40224975141395247, "max_drawdown": -0.13182847802792663, "total_return": 0.5670131765401811, "turnover": 3.1126618323564426, "n_trades": 751}, "full": {"cagr": 0.037938655227438556, "ann_vol": 0.0712339759113147, "sharpe": 0.5584998305042245, "sharpe_excess": 0.38866698000414013, "max_drawdown": -0.14480384926046241, "total_return": 0.9527252469547047, "turnover": 2.981954013422228, "n_trades": 1502}, "benchmark": {"name": "SPY buy and hold", "cagr": 0.10960482388863779, "ann_vol": 0.1995193051889141, "sharpe": 0.6211912475217728, "sharpe_excess": 0.5591295405638326, "max_drawdown": -0.5255978392539322, "total_return": 5.482990334688241, "turnover": 0.055464447310123455, "n_trades": 1, "is": {"cagr": 0.0700396952490443, "ann_vol": 0.21321610560907409, "sharpe": 0.4239975502487083, "sharpe_excess": 0.4136347379630901, "max_drawdown": -0.5255978392539322, "total_return": 0.8385791669096512, "turnover": 0.11080656456442396, "n_trades": 1}, "oos": {"cagr": 0.1507252382105777, "ann_vol": 0.18479973952999035, "sharpe": 0.8525462017478597, "sharpe_excess": 0.7314524674643039, "max_drawdown": -0.3369981365621447, "total_return": 2.526087128238813, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.10960482388863779, "ann_vol": 0.1995193051889141, "sharpe": 0.6211912475217728, "sharpe_excess": 0.5591295405638326, "max_drawdown": -0.5255978392539322, "total_return": 5.482990334688241, "turnover": 0.055464447310123455, "n_trades": 1}}}
```
