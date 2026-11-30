# backtest_results — 1035_on_merton_s_optimal_portfolio_problem_wi

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C465；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1035_on_merton_s_optimal_portfolio_problem_wi && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 08:08:09 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1035_on_merton_s_optimal_portfolio_problem_wi/logs/run_20261129_080809.log
- 日志 sha256：a4b35175f8e4ea0853614c1f53c27737be15d5e486b82cb6c2f3d7418c2235cf
- 全样本 n_trades：360
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T04:44:56+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and distribution-adjusted total-return OHLC
ROBUSTNESS (IS only)
  gamma=1.5: {"cagr": 0.0981200342717432, "ann_vol": 0.09240126044030574, "sharpe": 1.0593678815045984, "sharpe_excess": 1.0517696889271113, "max_drawdown": -0.10322262606646415, "total_return": 0.9233785939464043, "turnover": 1.262267705385198, "n_trades": 168}
  gamma=2.5: {"cagr": 0.07123890962359192, "ann_vol": 0.06776495300289087, "sharpe": 1.04952971659844, "sharpe_excess": 1.039429105043562, "max_drawdown": -0.07822461241540446, "total_return": 0.617515986427716, "turnover": 1.1662029306478288, "n_trades": 168}
  zero hazard: {"cagr": 0.1367422662928599, "ann_vol": 0.12002462358959663, "sharpe": 1.1281286989507615, "sharpe_excess": 1.1219699587225138, "max_drawdown": -0.13022895749880092, "total_return": 1.448902048558839, "turnover": 0.5031859648297912, "n_trades": 22}
  higher cost and slippage: {"cagr": 0.08228673847345092, "ann_vol": 0.07852262823621334, "sharpe": 1.0464727461334011, "sharpe_excess": 1.0376487698880525, "max_drawdown": -0.08994493197004216, "total_return": 0.7377508971247866, "turnover": 1.236305100556114, "n_trades": 168}
IS: {"cagr": 0.08295607832182283, "ann_vol": 0.07852190510764011, "sharpe": 1.054357647379862, "sharpe_excess": 1.045529017763545, "max_drawdown": -0.08943340557261314, "total_return": 0.7452750035868656, "turnover": 1.2364133509851274, "n_trades": 168}
OOS: {"cagr": 0.07109746087106306, "ann_vol": 0.10169777458997147, "sharpe": 0.7264339082286749, "sharpe_excess": 0.4876043377138195, "max_drawdown": -0.1790849584174401, "total_return": 0.7299759801106964, "turnover": 1.7681922187732158, "n_trades": 192}
FULL: {"cagr": 0.07661754020605471, "ann_vol": 0.09159914161595223, "sharpe": 0.851951860238273, "sharpe_excess": 0.7071794674837673, "max_drawdown": -0.17908495841743888, "total_return": 2.019283834892913, "turnover": 1.5199253613567723, "n_trades": 360}
BENCHMARK: {"name": "SPY buy and hold", "cagr": 0.13917245451547555, "ann_vol": 0.1716417185548677, "sharpe": 0.8453896796128736, "sharpe_excess": 0.7679813769991045, "max_drawdown": -0.3371726540123623, "total_return": 6.031462010941648, "turnover": 0.06677467204891721, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1035_ on_merton_s_optimal_portfolio_problem_wi", "data_range": {"start": "2011-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.08295607832182283, "ann_vol": 0.07852190510764011, "sharpe": 1.054357647379862, "sharpe_excess": 1.045529017763545, "max_drawdown": -0.08943340557261314, "total_return": 0.7452750035868656, "turnover": 1.2364133509851274, "n_trades": 168}, "oos": {"cagr": 0.07109746087106306, "ann_vol": 0.10169777458997147, "sharpe": 0.7264339082286749, "sharpe_excess": 0.4876043377138195, "max_drawdown": -0.1790849584174401, "total_return": 0.7299759801106964, "turnover": 1.7681922187732158, "n_trades": 192}, "full": {"cagr": 0.07661754020605471, "ann_vol": 0.09159914161595223, "sharpe": 0.851951860238273, "sharpe_excess": 0.7071794674837673, "max_drawdown": -0.17908495841743888, "total_return": 2.019283834892913, "turnover": 1.5199253613567723, "n_trades": 360}, "benchmark": {"name": "SPY buy and hold", "cagr": 0.13917245451547555, "ann_vol": 0.1716417185548677, "sharpe": 0.8453896796128736, "sharpe_excess": 0.7679813769991045, "max_drawdown": -0.3371726540123623, "total_return": 6.031462010941648, "turnover": 0.06677467204891721, "n_trades": 1}}
```
