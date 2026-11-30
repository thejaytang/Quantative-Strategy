# backtest_results — 705_doubly_robust_mean_cvar_portfolio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C272；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/705_doubly_robust_mean_cvar_portfolio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:17:06 CET；耗时：15s；退出码：0
- 日志路径：/workspace/investment-system/strategies/705_doubly_robust_mean_cvar_portfolio/logs/run_20261127_191706.log
- 日志 sha256：b98d30dab73992acdbe2712a3f1c390c5b48fba97a1a5dafe0e8e297a4647535
- 全样本 n_trades：506
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:13:02+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return Open and Close
ROBUSTNESS (IS only)
  mean_confidence=0.90: {"cagr": 0.04763454236814835, "ann_vol": 0.07539976380713252, "sharpe": 0.6549643864709503, "sharpe_excess": 0.6047441640113833, "max_drawdown": -0.10677888826558912, "total_return": 0.3215952266082356, "turnover": 1.3615100862784388, "n_trades": 230}
  mean_confidence=0.99: {"cagr": 0.047634542368145016, "ann_vol": 0.07539976380713267, "sharpe": 0.6549643864709398, "sharpe_excess": 0.6047441640113729, "max_drawdown": -0.10677888826559345, "total_return": 0.32159522660821005, "turnover": 1.361510086278433, "n_trades": 230}
  cost_bps=4, slippage_bps=6: {"cagr": 0.04620905186422264, "ann_vol": 0.07539496571505543, "sharpe": 0.6369385086092086, "sharpe_excess": 0.5867403414622591, "max_drawdown": -0.10722457917455541, "total_return": 0.3108564560347542, "turnover": 1.3613248324547527, "n_trades": 230}
LOOKAHEAD_SELF_CHECK signal_lag: trailing closes only, earlier than fill open
LOOKAHEAD_SELF_CHECK availability: prior-session prices for signals, BIL for ex-post metrics only
LOOKAHEAD_SELF_CHECK adjustment: price ratios cancel adjustment factors common to both endpoints
LOOKAHEAD_SELF_CHECK split: IS-only variants, fixed default carries positions into OOS
PARAM_COMBOS_TRIED: 4
IS 2013-01-02 to 2018-12-31: {'cagr': 0.047634542368148125, 'ann_vol': 0.07539976380713262, 'sharpe': 0.6549643864709441, 'sharpe_excess': 0.6047441640113771, 'max_drawdown': -0.10677888826558968, 'total_return': 0.32159522660823403, 'turnover': 1.361510086278321, 'n_trades': 230}
OOS 2019-01-02 to 2025-12-31: {'cagr': 0.15858936994112272, 'ann_vol': 0.12244515861909618, 'sharpe': 1.2638097387621239, 'sharpe_excess': 1.0576220341486926, 'max_drawdown': -0.20988671676570592, 'total_return': 1.7957093705483262, 'turnover': 0.5110373644211169, 'n_trades': 276}
FULL: {'cagr': 0.1059638151750677, 'ann_vol': 0.10345369812421679, 'sharpe': 1.0255159562312701, 'sharpe_excess': 0.877413225945391, 'max_drawdown': -0.20988671676570603, 'total_return': 2.6947961591006004, 'turnover': 0.9037633002022724, 'n_trades': 506}
BENCHMARK: {'name': 'equal_weight_monthly', 'cagr': 0.12033363186552193, 'ann_vol': 0.11662403740235873, 'sharpe': 1.0329162651518922, 'sharpe_excess': 0.9013172564703636, 'max_drawdown': -0.2340558815316408, 'total_return': 3.3685862822322603, 'turnover': 0.18479673293564108, 'n_trades': 780}
RESULTS_JSON: {"strategy": "705_doubly_robust_mean_cvar_portfolio", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.047634542368148125, "ann_vol": 0.07539976380713262, "sharpe": 0.6549643864709441, "sharpe_excess": 0.6047441640113771, "max_drawdown": -0.10677888826558968, "total_return": 0.32159522660823403, "turnover": 1.361510086278321, "n_trades": 230}, "oos": {"cagr": 0.15858936994112272, "ann_vol": 0.12244515861909618, "sharpe": 1.2638097387621239, "sharpe_excess": 1.0576220341486926, "max_drawdown": -0.20988671676570592, "total_return": 1.7957093705483262, "turnover": 0.5110373644211169, "n_trades": 276}, "full": {"cagr": 0.1059638151750677, "ann_vol": 0.10345369812421679, "sharpe": 1.0255159562312701, "sharpe_excess": 0.877413225945391, "max_drawdown": -0.20988671676570603, "total_return": 2.6947961591006004, "turnover": 0.9037633002022724, "n_trades": 506}, "benchmark": {"name": "equal_weight_monthly", "cagr": 0.12033363186552193, "ann_vol": 0.11662403740235873, "sharpe": 1.0329162651518922, "sharpe_excess": 0.9013172564703636, "max_drawdown": -0.2340558815316408, "total_return": 3.3685862822322603, "turnover": 0.18479673293564108, "n_trades": 780}}
```
