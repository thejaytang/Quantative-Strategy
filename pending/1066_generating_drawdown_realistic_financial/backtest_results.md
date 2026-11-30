# backtest_results — 1066_generating_drawdown_realistic_financial

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C508；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1066_generating_drawdown_realistic_financial && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:56:25 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1066_generating_drawdown_realistic_financial/logs/run_20261129_105625.log
- 日志 sha256：7d409bd55d4eafff18c8040042da7ec2f79608490a0959abbea96ed79e9763e4
- 全样本 n_trades：901
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:52:53+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC, causal ex-date distribution adjustment
ROBUSTNESS (IS only)
Default IS {"cagr": 0.0717875212149186, "ann_vol": 0.07670174947561052, "sharpe": 0.942344849176172, "sharpe_excess": 0.9338590867991545, "max_drawdown": -0.0919221376632835, "total_return": 0.7398472988196523, "turnover": 3.3480653854553375, "n_trades": 459}
neighbors=16 {"cagr": 0.06999970876985762, "ann_vol": 0.07780186620311795, "sharpe": 0.9086543015054988, "sharpe_excess": 0.900534178879592, "max_drawdown": -0.09254373991973774, "total_return": 0.7167990739817345, "turnover": 3.323516225260948, "n_trades": 459}
neighbors=32 {"cagr": 0.0751481062507049, "ann_vol": 0.07790693210498932, "sharpe": 0.9691491398670462, "sharpe_excess": 0.960672603003253, "max_drawdown": -0.09194808207489613, "total_return": 0.7839050371931138, "turnover": 2.8613889337179903, "n_trades": 463}
average_drawdown_budget=0.015 {"cagr": 0.05828368533013073, "ann_vol": 0.062498753643187424, "sharpe": 0.937760698721709, "sharpe_excess": 0.9274326034651097, "max_drawdown": -0.08115342225212074, "total_return": 0.5722584085583897, "turnover": 4.156401405590468, "n_trades": 476}
average_drawdown_budget=0.025 {"cagr": 0.07969426137177105, "ann_vol": 0.08518367426102148, "sharpe": 0.9428782064607005, "sharpe_excess": 0.9351842731160317, "max_drawdown": -0.09379771341963739, "total_return": 0.8450575061052563, "turnover": 1.7857102714812862, "n_trades": 426}
cost_multiplier=2.0 {"cagr": 0.06999727002046408, "ann_vol": 0.07670054049297215, "sharpe": 0.9205571749813877, "sharpe_excess": 0.912120787856105, "max_drawdown": -0.0924459953873541, "total_return": 0.7167678173079026, "turnover": 3.3457560817954555, "n_trades": 459}
IS: {"cagr": 0.0717875212149186, "ann_vol": 0.07670174947561052, "sharpe": 0.942344849176172, "sharpe_excess": 0.9338590867991545, "max_drawdown": -0.0919221376632835, "total_return": 0.7398472988196523, "turnover": 3.3480653854553375, "n_trades": 459}
OOS: {"cagr": 0.08416464660786604, "ann_vol": 0.10556600608837424, "sharpe": 0.8186050758436074, "sharpe_excess": 0.5885152827201423, "max_drawdown": -0.21488882119310215, "total_return": 0.9057485429767564, "turnover": 2.754343024037954, "n_trades": 442}
FULL: {"cagr": 0.07795524397200482, "ann_vol": 0.09225206962374663, "sharpe": 0.8600855302382819, "sharpe_excess": 0.7252953865777282, "max_drawdown": -0.21488882119310226, "total_return": 2.3157114547275683, "turnover": 3.051351750065089, "n_trades": 901}
BENCHMARK: {"cagr": 0.08919420012374135, "ann_vol": 0.10181353748323996, "sharpe": 0.8903203521056186, "sharpe_excess": 0.7681116646828291, "max_drawdown": -0.21488882119310249, "total_return": 2.9129759149865624, "turnover": 0.3500066703304204, "n_trades": 768}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1066_generating_drawdown_realistic_financial", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.0717875212149186, "ann_vol": 0.07670174947561052, "sharpe": 0.942344849176172, "sharpe_excess": 0.9338590867991545, "max_drawdown": -0.0919221376632835, "total_return": 0.7398472988196523, "turnover": 3.3480653854553375, "n_trades": 459}, "oos": {"cagr": 0.08416464660786604, "ann_vol": 0.10556600608837424, "sharpe": 0.8186050758436074, "sharpe_excess": 0.5885152827201423, "max_drawdown": -0.21488882119310215, "total_return": 0.9057485429767564, "turnover": 2.754343024037954, "n_trades": 442}, "full": {"cagr": 0.07795524397200482, "ann_vol": 0.09225206962374663, "sharpe": 0.8600855302382819, "sharpe_excess": 0.7252953865777282, "max_drawdown": -0.21488882119310226, "total_return": 2.3157114547275683, "turnover": 3.051351750065089, "n_trades": 901}, "benchmark": {"cagr": 0.08919420012374135, "ann_vol": 0.10181353748323996, "sharpe": 0.8903203521056186, "sharpe_excess": 0.7681116646828291, "max_drawdown": -0.21488882119310249, "total_return": 2.9129759149865624, "turnover": 0.3500066703304204, "n_trades": 768}}
```
