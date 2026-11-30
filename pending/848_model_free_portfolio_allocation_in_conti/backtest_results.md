# backtest_results — 848_model_free_portfolio_allocation_in_conti

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C487；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/848_model_free_portfolio_allocation_in_conti && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:19:58 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/848_model_free_portfolio_allocation_in_conti/logs/run_20261128_041958.log
- 日志 sha256：2067d94b74e74ab3f39c7941b4db25602b603716d6b4f69531bf7674deaf9d0a
- 全样本 n_trades：2568
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:16:19+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (yfinance auto_adjust=False), forward total-return units with ex-date open reinvestment
PARAM_COMBOS_TRIED: 5
ROBUSTNESS (IS only): {"lookback_90": {"cagr": 0.044587956735284706, "ann_vol": 0.05653777020684629, "sharpe": 0.7999027204793253, "sharpe_excess": 0.756685152812869, "max_drawdown": -0.08975162321329755, "total_return": 0.545786215239384, "turnover": 0.32653807401955187, "n_trades": 1512}, "lookback_150": {"cagr": 0.04472684395586213, "ann_vol": 0.05659403793362177, "sharpe": 0.8015135140680236, "sharpe_excess": 0.7583353190396687, "max_drawdown": -0.08971427116700703, "total_return": 0.5478394386120791, "turnover": 0.3277293570802731, "n_trades": 1512}, "expanding_window": {"cagr": 0.04549057847529969, "ann_vol": 0.057894099250037016, "sharpe": 0.79742672536659, "sharpe_excess": 0.7552991811949126, "max_drawdown": -0.09281085874771255, "total_return": 0.5591739360471097, "turnover": 0.33158812509856933, "n_trades": 1512}, "friction_16_bps": {"cagr": 0.04441774065088899, "ann_vol": 0.05655840228888188, "sharpe": 0.7967499055230048, "sharpe_excess": 0.7535714036554044, "max_drawdown": -0.08992062378570886, "total_return": 0.5432731877889418, "turnover": 0.3277892815447784, "n_trades": 1512}}
IS: {"cagr": 0.0446916800803796, "ann_vol": 0.05655618139130094, "sharpe": 0.8014167997805742, "sharpe_excess": 0.758202645598099, "max_drawdown": -0.08978354279184675, "total_return": 0.5473193655958359, "turnover": 0.3278156716428946, "n_trades": 1512}
OOS: {"cagr": 0.0826729986370085, "ann_vol": 0.07164501815707096, "sharpe": 1.1446743227735183, "sharpe_excess": 0.7917839682555957, "max_drawdown": -0.15874241667194255, "total_return": 0.741540443242561, "turnover": 0.27443757507557553, "n_trades": 1056}
FULL: {"cagr": 0.060160708627760906, "ann_vol": 0.06320666158891243, "sharpe": 0.9559856786956701, "sharpe_excess": 0.7688595681237086, "max_drawdown": -0.15874241667193967, "total_return": 1.6947192537976004, "turnover": 0.3058452670688811, "n_trades": 2568}
BENCHMARK (fixed uniform-prior blend): {"is": {"cagr": 0.04452262640707061, "ann_vol": 0.05639822964785321, "sharpe": 0.800632936421241, "sharpe_excess": 0.7572998351708897, "max_drawdown": -0.08984140180243605, "total_return": 0.5448212596111115, "turnover": 0.3329896554473951, "n_trades": 1512}, "oos": {"cagr": 0.0821643081743264, "ann_vol": 0.07152298299429467, "sharpe": 1.1399313077224091, "sharpe_excess": 0.7864326935224119, "max_drawdown": -0.15955278827618613, "total_return": 0.7358336584911449, "turnover": 0.28385779850933535, "n_trades": 1056}, "full": {"cagr": 0.05985472912155543, "ann_vol": 0.06306643656201584, "sharpe": 0.9533921066897701, "sharpe_excess": 0.7658514830957117, "max_drawdown": -0.15955278827618602, "total_return": 1.6815527387856672, "turnover": 0.31276700151592063, "n_trades": 2568}}
RESULTS_JSON: {"strategy": "848_model_free_portfolio_allocation_in_conti", "data_range": "2009-01-02 to 2025-12-31", "is": {"cagr": 0.0446916800803796, "ann_vol": 0.05655618139130094, "sharpe": 0.8014167997805742, "sharpe_excess": 0.758202645598099, "max_drawdown": -0.08978354279184675, "total_return": 0.5473193655958359, "turnover": 0.3278156716428946, "n_trades": 1512}, "oos": {"cagr": 0.0826729986370085, "ann_vol": 0.07164501815707096, "sharpe": 1.1446743227735183, "sharpe_excess": 0.7917839682555957, "max_drawdown": -0.15874241667194255, "total_return": 0.741540443242561, "turnover": 0.27443757507557553, "n_trades": 1056}, "full": {"cagr": 0.060160708627760906, "ann_vol": 0.06320666158891243, "sharpe": 0.9559856786956701, "sharpe_excess": 0.7688595681237086, "max_drawdown": -0.15874241667193967, "total_return": 1.6947192537976004, "turnover": 0.3058452670688811, "n_trades": 2568}, "benchmark": {"cagr": 0.05985472912155543, "ann_vol": 0.06306643656201584, "sharpe": 0.9533921066897701, "sharpe_excess": 0.7658514830957117, "max_drawdown": -0.15955278827618602, "total_return": 1.6815527387856672, "turnover": 0.31276700151592063, "n_trades": 2568}}
```
