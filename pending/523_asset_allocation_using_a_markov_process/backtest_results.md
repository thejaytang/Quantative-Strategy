# backtest_results — 523_asset_allocation_using_a_markov_process

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C148；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/523_asset_allocation_using_a_markov_process && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:09:47 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/523_asset_allocation_using_a_markov_process/logs/run_20261127_090947.log
- 日志 sha256：49b730d01d09632176e33ddeb013a802b184fb2ce22ef733630b2edc88528aec
- 全样本 n_trades：782
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:06:29+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return
ROBUSTNESS (IS only, fixed cases)
  states=3, cost_bps=5, slippage_bps=5 {"cagr": 0.02027960053817246, "ann_vol": 0.10101620440183456, "sharpe": 0.2494211557165827, "sharpe_excess": 0.21504920444684994, "max_drawdown": -0.17926542901836295, "total_return": 0.13912405354251156, "turnover": 3.9623690642420115, "n_trades": 390}
  states=5, cost_bps=5, slippage_bps=5 {"cagr": 0.043796967686838606, "ann_vol": 0.07505213138664676, "sharpe": 0.6087633964200309, "sharpe_excess": 0.5624111415926083, "max_drawdown": -0.09953453440443283, "total_return": 0.3206343256763853, "turnover": 2.165732646691235, "n_trades": 390}
  states=4, cost_bps=10, slippage_bps=10 {"cagr": 0.03501649456134448, "ann_vol": 0.07505408399653747, "sharpe": 0.4961679273398393, "sharpe_excess": 0.44995083479436226, "max_drawdown": -0.11092508203878892, "total_return": 0.2501994909661833, "turnover": 1.740779412843737, "n_trades": 390}
PARAM_COMBOS_TRIED: 4
Date Range: 2012-07-02 to 2025-12-31
Price history: 2007-06-01 to 2025-12-31
IS: {"cagr": 0.036820387700287505, "ann_vol": 0.07504093843414322, "sharpe": 0.5194500504945431, "sharpe_excess": 0.4732063426199512, "max_drawdown": -0.10986780719090328, "total_return": 0.26440436971846015, "turnover": 1.7410533228053353, "n_trades": 390}
OOS: {"cagr": 0.1148799983107609, "ann_vol": 0.11831023022521416, "sharpe": 0.9785078996298219, "sharpe_excess": 0.7648916981089786, "max_drawdown": -0.2797806927668758, "total_return": 1.1372100868194739, "turnover": 1.9870920260477853, "n_trades": 392}
FULL: {"cagr": 0.07657967377198283, "ann_vol": 0.09985609600368774, "sharpe": 0.789009119575132, "sharpe_excess": 0.6411557890544498, "max_drawdown": -0.2797806927668759, "total_return": 1.702297772780915, "turnover": 1.868602105635, "n_trades": 782}
BENCHMARK IS: {"cagr": 0.04831345399858056, "ann_vol": 0.0790854800873091, "sharpe": 0.6362358938807523, "sharpe_excess": 0.5923935661714855, "max_drawdown": -0.0978676288137833, "total_return": 0.3581526791097207, "turnover": 0.432100560880751, "n_trades": 390}
BENCHMARK OOS: {"cagr": 0.1065694704666027, "ann_vol": 0.1244665674203304, "sharpe": 0.8761353917460986, "sharpe_excess": 0.6729592778719773, "max_drawdown": -0.2535979167101158, "total_return": 1.0283958560780206, "turnover": 0.31071397492952857, "n_trades": 420}
BENCHMARK FULL: {"cagr": 0.07812052392470603, "ann_vol": 0.10508824959489442, "sharpe": 0.7685400191499826, "sharpe_excess": 0.6279763884010029, "max_drawdown": -0.25359791671011445, "total_return": 1.7548712662274197, "turnover": 0.3691726105790864, "n_trades": 810}
RESULTS_JSON: {"strategy": "523_asset_allocation_using_a_markov_process", "data_range": "2012-07-02 to 2025-12-31", "is": {"cagr": 0.036820387700287505, "ann_vol": 0.07504093843414322, "sharpe": 0.5194500504945431, "sharpe_excess": 0.4732063426199512, "max_drawdown": -0.10986780719090328, "total_return": 0.26440436971846015, "turnover": 1.7410533228053353, "n_trades": 390}, "oos": {"cagr": 0.1148799983107609, "ann_vol": 0.11831023022521416, "sharpe": 0.9785078996298219, "sharpe_excess": 0.7648916981089786, "max_drawdown": -0.2797806927668758, "total_return": 1.1372100868194739, "turnover": 1.9870920260477853, "n_trades": 392}, "full": {"cagr": 0.07657967377198283, "ann_vol": 0.09985609600368774, "sharpe": 0.789009119575132, "sharpe_excess": 0.6411557890544498, "max_drawdown": -0.2797806927668759, "total_return": 1.702297772780915, "turnover": 1.868602105635, "n_trades": 782}, "benchmark": {"name": "Monthly equal weight, same ETFs, fills and costs", "cagr": 0.07812052392470603, "ann_vol": 0.10508824959489442, "sharpe": 0.7685400191499826, "sharpe_excess": 0.6279763884010029, "max_drawdown": -0.25359791671011445, "total_return": 1.7548712662274197, "turnover": 0.3691726105790864, "n_trades": 810}}
```
