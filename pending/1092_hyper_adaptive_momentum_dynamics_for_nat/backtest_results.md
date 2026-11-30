# backtest_results — 1092_hyper_adaptive_momentum_dynamics_for_nat

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C552；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1092_hyper_adaptive_momentum_dynamics_for_nat && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:45:44 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1092_hyper_adaptive_momentum_dynamics_for_nat/logs/run_20261129_144544.log
- 日志 sha256：5d156ae4165d2dc3c429545ae08cd58da3f39e767fa4fa5470267c2856aeec52
- 全样本 n_trades：953
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:31:40+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, explicit ex-date cash distributions
ROBUSTNESS (IS only)
  cubic_weight=0.75, friction_multiplier=1 {"cagr": 0.07988797696272809, "ann_vol": 0.07663401599207416, "sharpe": 1.0414251903396894, "sharpe_excess": 1.034037566541187, "max_drawdown": -0.08556992394968477, "total_return": 0.8477035021536281, "turnover": 6.424272520751629, "n_trades": 483}
  cubic_weight=1.25, friction_multiplier=1 {"cagr": 0.07988797696272809, "ann_vol": 0.07663401599207416, "sharpe": 1.0414251903396894, "sharpe_excess": 1.034037566541187, "max_drawdown": -0.08556992394968477, "total_return": 0.8477035021536281, "turnover": 6.424272520751629, "n_trades": 483}
  cubic_weight=0, friction_multiplier=1 {"cagr": 0.08020355363693499, "ann_vol": 0.07667361714286437, "sharpe": 1.044738739759146, "sharpe_excess": 1.0373239084824373, "max_drawdown": -0.08556992394969065, "total_return": 0.8520211297597835, "turnover": 6.425255647634876, "n_trades": 483}
  cubic_weight=1, friction_multiplier=2 {"cagr": 0.07642371017512861, "ann_vol": 0.07666038935664601, "sharpe": 0.9991669709387748, "sharpe_excess": 0.9918506007035424, "max_drawdown": -0.08688725588079449, "total_return": 0.8008821335916971, "turnover": 6.423080001819631, "n_trades": 483}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.07988797696272809, "ann_vol": 0.07663401599207416, "sharpe": 1.0414251903396894, "sharpe_excess": 1.034037566541187, "max_drawdown": -0.08556992394968477, "total_return": 0.8477035021536281, "turnover": 6.424272520751629, "n_trades": 483}
OOS: {"cagr": 0.09712009627023255, "ann_vol": 0.10462091270360355, "sharpe": 0.9385235990682109, "sharpe_excess": 0.7063961670532598, "max_drawdown": -0.14424953398234297, "total_return": 1.095244300630121, "turnover": 5.558684393288965, "n_trades": 470}
FULL: {"cagr": 0.088465653566006, "ann_vol": 0.09168499293581744, "sharpe": 0.9706531518006007, "sharpe_excess": 0.8353484816726559, "max_drawdown": -0.14424953398234186, "total_return": 2.8713902321417586, "turnover": 5.9916935634138015, "n_trades": 953}
BENCHMARK: {"name": "monthly equal weight (same ETF universe)", "cagr": 0.08504414774671432, "ann_vol": 0.1174356596377079, "sharpe": 0.7540299176624349, "sharpe_excess": 0.6481647883397088, "max_drawdown": -0.2649430031695893, "total_return": 2.6815714031531996, "turnover": 0.3704966706396024, "n_trades": 3840}
已回测，待审
RESULTS_JSON: {"strategy": "1092_hyper_adaptive_momentum_dynamics_for_nat", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.07988797696272809, "ann_vol": 0.07663401599207416, "sharpe": 1.0414251903396894, "sharpe_excess": 1.034037566541187, "max_drawdown": -0.08556992394968477, "total_return": 0.8477035021536281, "turnover": 6.424272520751629, "n_trades": 483}, "oos": {"cagr": 0.09712009627023255, "ann_vol": 0.10462091270360355, "sharpe": 0.9385235990682109, "sharpe_excess": 0.7063961670532598, "max_drawdown": -0.14424953398234297, "total_return": 1.095244300630121, "turnover": 5.558684393288965, "n_trades": 470}, "full": {"cagr": 0.088465653566006, "ann_vol": 0.09168499293581744, "sharpe": 0.9706531518006007, "sharpe_excess": 0.8353484816726559, "max_drawdown": -0.14424953398234186, "total_return": 2.8713902321417586, "turnover": 5.9916935634138015, "n_trades": 953}, "benchmark": {"name": "monthly equal weight (same ETF universe)", "cagr": 0.08504414774671432, "ann_vol": 0.1174356596377079, "sharpe": 0.7540299176624349, "sharpe_excess": 0.6481647883397088, "max_drawdown": -0.2649430031695893, "total_return": 2.6815714031531996, "turnover": 0.3704966706396024, "n_trades": 3840}}
```
