# backtest_results — 1027_correlation_diversified_portfolio_constr

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C452；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1027_correlation_diversified_portfolio_constr && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 03:13:59 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1027_correlation_diversified_portfolio_constr/logs/run_20261129_031359.log
- 日志 sha256：b7f88b86c3ec7cab159370be3b56d06905dd6bd101c8da5c759ee027b92a38b6
- 全样本 n_trades：823
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T01:06:38+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and distribution-adjusted Open and Close
IS: 2013-04-01 to 2023-12-29
OOS: 2024-01-02 to 2025-12-31
ROBUSTNESS (IS only)
  lower_threshold: {"cagr": 0.025800588968710736, "ann_vol": 0.05921275365893124, "sharpe": 0.4599384406359674, "sharpe_excess": 0.29032258449002474, "max_drawdown": -0.13909778611473744, "total_return": 0.31486979310600094, "turnover": 4.174320106118602, "n_trades": 639}
  higher_threshold: {"cagr": 0.02400115365778044, "ann_vol": 0.057488445587771615, "sharpe": 0.4414001976043326, "sharpe_excess": 0.2668872274741811, "max_drawdown": -0.1332442764462184, "total_return": 0.2902947164072167, "turnover": 4.593352917784441, "n_trades": 733}
  two_year_window: {"cagr": 0.009486144782886674, "ann_vol": 0.05781383893397956, "sharpe": 0.19227664619102827, "sharpe_excess": 0.018896313416849643, "max_drawdown": -0.12004617442642962, "total_return": 0.10678337477091615, "turnover": 7.197304034735353, "n_trades": 744}
  double_friction: {"cagr": 0.011202290399206838, "ann_vol": 0.06068221441937525, "sharpe": 0.21399158519445358, "sharpe_excess": 0.04877305928732851, "max_drawdown": -0.1278476160019396, "total_return": 0.1271709338066982, "turnover": 3.619344610211048, "n_trades": 696}
TARGET_BASKETS: 153, size 4 to 6
确有交易 | 已回测 | 待审查
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1027_ correlation_diversified_portfolio_constr", "data_range": {"start": "2013-04-01", "end": "2025-12-31"}, "is": {"cagr": 0.016697726202101304, "ann_vol": 0.060522919165146676, "sharpe": 0.3039492570024628, "sharpe_excess": 0.13819990465834603, "max_drawdown": -0.1274727889210232, "total_return": 0.19476879975938255, "turnover": 3.6254279992982616, "n_trades": 696}, "oos": {"cagr": 0.08423246451143385, "ann_vol": 0.05304886684825127, "sharpe": 1.55121237056208, "sharpe_excess": 0.6867850576143575, "max_drawdown": -0.044603958954184675, "total_return": 0.1748057531605005, "turnover": 6.869082199234199, "n_trades": 127}, "full": {"cagr": 0.026974850155191188, "ann_vol": 0.05942639312827597, "sharpe": 0.47770133733127795, "sharpe_excess": 0.2146662975818373, "max_drawdown": -0.1274727889210232, "total_return": 0.4036212596539921, "turnover": 4.1326910548645674, "n_trades": 823}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12913939264614283, "ann_vol": 0.1715726624976817, "sharpe": 0.7942011007594497, "sharpe_excess": 0.7356334091187822, "max_drawdown": -0.33717263786002816, "total_return": 2.6883059903374407, "turnover": 0.09296464244765575, "n_trades": 1}, "oos": {"cagr": 0.21342928859990096, "ann_vol": 0.16367622743590823, "sharpe": 1.2634487127777467, "sharpe_excess": 0.9827955985735437, "max_drawdown": -0.1875522908467665, "total_return": 0.4701517496363101, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14192419763046682, "ann_vol": 0.1703446787411999, "sharpe": 0.8646800309073114, "sharpe_excess": 0.7727884494009095, "max_drawdown": -0.33717263786002816, "total_return": 4.422369504888681, "turnover": 0.07842624665054572, "n_trades": 1}}}
```
