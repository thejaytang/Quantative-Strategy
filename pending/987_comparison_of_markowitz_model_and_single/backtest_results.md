# backtest_results — 987_comparison_of_markowitz_model_and_single

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C400；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/987_comparison_of_markowitz_model_and_single && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 17:16:51 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/987_comparison_of_markowitz_model_and_single/logs/run_20261128_171651.log
- 日志 sha256：20d887be4ea8f5cbc1b295f1d77799909c713cf6d20ae60e90154517f8b1a833
- 全样本 n_trades：284
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T16:07:50+00:00
PRICE_ADJUSTMENT: Yahoo Finance Adj Close ratios for signals; split-adjusted Open and Close for fills and marks, with reported cash dividends credited at ex-date close
IS: 2024-02-02 to 2025-06-30
OOS: 2025-07-01 to 2026-10-30
ROBUSTNESS (IS only)
  lookback=48m {"cagr": -0.007518841433222678, "ann_vol": 0.1083615793907268, "sharpe": -0.015397318848488295, "sharpe_excess": -0.4724136696718453, "max_drawdown": -0.14146858578182953, "total_return": -0.010249705851897661, "turnover": 1.8040083843988002, "n_trades": 136}
  lookback=72m {"cagr": 0.0071171312330085, "ann_vol": 0.10938381848978414, "sharpe": 0.11963605430965914, "sharpe_excess": -0.33289066767679837, "max_drawdown": -0.14452998462869715, "total_return": 0.009728051939600801, "turnover": 1.3314351013614067, "n_trades": 143}
  cost and slippage x2 {"cagr": 0.005846846228781288, "ann_vol": 0.11068168996025375, "sharpe": 0.10809115116963539, "sharpe_excess": -0.33918227853227334, "max_drawdown": -0.13912572008847468, "total_return": 0.007989917031850702, "turnover": 1.42305300010821, "n_trades": 140}
SINGLE_INDEX IS: {"cagr": 0.010153903047500412, "ann_vol": 0.11044040042935067, "sharpe": 0.14677551357036864, "sharpe_excess": -0.3014536499619813, "max_drawdown": -0.13760014038891422, "total_return": 0.013886519556063792, "turnover": 1.4253748566241367, "n_trades": 140}
MARKOWITZ IS: {"cagr": -0.017892775825823604, "ann_vol": 0.11315625112090022, "sharpe": -0.10285335950335198, "sharpe_excess": -0.5404067204068167, "max_drawdown": -0.1584363054736836, "total_return": -0.02434497903438504, "turnover": 1.3947393678720517, "n_trades": 102}
SINGLE_INDEX OOS: {"cagr": -0.003505359130478558, "ann_vol": 0.11937698512583148, "sharpe": 0.03008010687984227, "sharpe_excess": -0.298892985996499, "max_drawdown": -0.1641795894329675, "total_return": -0.004573988223617875, "turnover": 1.1995678324996304, "n_trades": 144}
MARKOWITZ OOS: {"cagr": 0.03158532349320131, "ann_vol": 0.12336383364694303, "sharpe": 0.31353643675514165, "sharpe_excess": -0.005135657879144739, "max_drawdown": -0.12958350041464317, "total_return": 0.04143394650689225, "turnover": 1.4489954109533731, "n_trades": 115}
SINGLE_INDEX FULL: {"cagr": 0.0034532580064527973, "ann_vol": 0.1148108498109859, "sharpe": 0.08745722298208401, "sharpe_excess": -0.3001357334611755, "max_drawdown": -0.16417958943296862, "total_return": 0.009249014555527735, "turnover": 1.3149877675647568, "n_trades": 284}
MARKOWITZ FULL: {"cagr": 0.005991114503961281, "ann_vol": 0.11817869876210131, "sharpe": 0.10966047876142805, "sharpe_excess": -0.2669210596502572, "max_drawdown": -0.1584363054736836, "total_return": 0.01608025891347964, "turnover": 1.4212627529742132, "n_trades": 217}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "987_comparison_of_markowitz_model_and_single", "data_range": {"start": "2024-02-02", "end": "2026-10-30"}, "is": {"cagr": 0.010153903047500412, "ann_vol": 0.11044040042935067, "sharpe": 0.14677551357036864, "sharpe_excess": -0.3014536499619813, "max_drawdown": -0.13760014038891422, "total_return": 0.013886519556063792, "turnover": 1.4253748566241367, "n_trades": 140}, "oos": {"cagr": -0.003505359130478558, "ann_vol": 0.11937698512583148, "sharpe": 0.03008010687984227, "sharpe_excess": -0.298892985996499, "max_drawdown": -0.1641795894329675, "total_return": -0.004573988223617875, "turnover": 1.1995678324996304, "n_trades": 144}, "full": {"cagr": 0.0034532580064527973, "ann_vol": 0.1148108498109859, "sharpe": 0.08745722298208401, "sharpe_excess": -0.3001357334611755, "max_drawdown": -0.16417958943296862, "total_return": 0.009249014555527735, "turnover": 1.3149877675647568, "n_trades": 284}, "benchmark": {"cagr": 0.005991114503961281, "ann_vol": 0.11817869876210131, "sharpe": 0.10966047876142805, "sharpe_excess": -0.2669210596502572, "max_drawdown": -0.1584363054736836, "total_return": 0.01608025891347964, "turnover": 1.4212627529742132, "n_trades": 217}}
```
