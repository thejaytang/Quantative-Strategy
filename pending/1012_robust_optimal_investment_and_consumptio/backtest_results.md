# backtest_results — 1012_robust_optimal_investment_and_consumptio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C432；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1012_robust_optimal_investment_and_consumptio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 01:21:27 CET；耗时：8s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1012_robust_optimal_investment_and_consumptio/logs/run_20261129_012127.log
- 日志 sha256：a5bfc8d7661eefce025ab1d390983187e13d707b06f95d4a5f318a90c692bb7d
- 全样本 n_trades：475
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:48:45+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, ex-date distributions applied separately
STRATEGY IS 2010-01-04..2019-12-31 {"cagr": 0.06924600706143225, "ann_vol": 0.08716534911628372, "sharpe": 0.811895038329269, "sharpe_excess": 0.7640630215165134, "max_drawdown": -0.14297007038714615, "total_return": 0.9512585607269202, "turnover": 33.85983077904128, "n_trades": 307}
STRATEGY OOS 2020-01-02..2025-12-31 {"cagr": 0.1456571039940624, "ann_vol": 0.10861541496751119, "sharpe": 1.3066596311685839, "sharpe_excess": 1.0668522028709477, "max_drawdown": -0.14658845454351654, "total_return": 1.2562672474500514, "turnover": 16.716551444508067, "n_trades": 168}
STRATEGY FULL 2010-01-04..2025-12-31 {"cagr": 0.09726510558202639, "ann_vol": 0.09577963406234968, "sharpe": 1.0172755596126497, "sharpe_excess": 0.8882287086990922, "max_drawdown": -0.14658845454351643, "total_return": 3.40256078187464, "turnover": 50.576382223549345, "n_trades": 475}
BENCHMARK IS 2010-01-04..2019-12-31 {"cagr": 0.0839774163649456, "ann_vol": 0.07644612455913308, "sharpe": 1.0932385778291436, "sharpe_excess": 1.0383438102046425, "max_drawdown": -0.11595731213335891, "total_return": 1.2368994623085028, "turnover": 4.177036043573564, "n_trades": 360}
BENCHMARK OOS 2020-01-02..2025-12-31 {"cagr": 0.0992039565889804, "ann_vol": 0.1108363711220716, "sharpe": 0.9089368215545782, "sharpe_excess": 0.673118445629764, "max_drawdown": -0.230078843995278, "total_return": 0.761236436361121, "turnover": 1.8197225513684823, "n_trades": 216}
BENCHMARK FULL 2010-01-04..2025-12-31 {"cagr": 0.08965871585938667, "ann_vol": 0.0908597221331781, "sharpe": 0.9906272110935187, "sharpe_excess": 0.8541215351155539, "max_drawdown": -0.2300788439952769, "total_return": 2.939708837494363, "turnover": 5.996758594942046, "n_trades": 576}
ROBUSTNESS IS ONLY
mean_uncertainty_radius=0.25 {"cagr": 0.07176199497446567, "ann_vol": 0.09062154203104972, "sharpe": 0.8102692248517754, "sharpe_excess": 0.7642915486426358, "max_drawdown": -0.1338754547481319, "total_return": 0.9975873354260187, "turnover": 35.854128578782564, "n_trades": 312}
mean_uncertainty_radius=0.75 {"cagr": 0.06491017336954297, "ann_vol": 0.08304129581133787, "sharpe": 0.7990350790072291, "sharpe_excess": 0.7488305941625726, "max_drawdown": -0.16252139983445135, "total_return": 0.873683449208343, "turnover": 33.9776354094695, "n_trades": 318}
shock_ambiguity_scale=0.5 {"cagr": 0.0689929929775881, "ann_vol": 0.08937816825815303, "sharpe": 0.7913381024600179, "sharpe_excess": 0.7447246131479558, "max_drawdown": -0.1397519390947416, "total_return": 0.9466535527291211, "turnover": 35.84051752512114, "n_trades": 302}
shock_ambiguity_scale=1.5 {"cagr": 0.0689737709360021, "ann_vol": 0.08505274299112607, "sharpe": 0.8269212667267919, "sharpe_excess": 0.7778877304539028, "max_drawdown": -0.14656842911940815, "total_return": 0.9463041000798278, "turnover": 32.837820528831394, "n_trades": 314}
cost_and_slippage_multiplier=3.0 {"cagr": 0.06563005591745563, "ann_vol": 0.08722317138388139, "sharpe": 0.7725683756930195, "sharpe_excess": 0.7248002749429531, "max_drawdown": -0.15126766167928496, "total_return": 0.886367972649716, "turnover": 33.848411009065096, "n_trades": 307}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1012_robust_optimal_investment_and_consumptio", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.06924600706143225, "ann_vol": 0.08716534911628372, "sharpe": 0.811895038329269, "sharpe_excess": 0.7640630215165134, "max_drawdown": -0.14297007038714615, "total_return": 0.9512585607269202, "turnover": 33.85983077904128, "n_trades": 307}, "oos": {"cagr": 0.1456571039940624, "ann_vol": 0.10861541496751119, "sharpe": 1.3066596311685839, "sharpe_excess": 1.0668522028709477, "max_drawdown": -0.14658845454351654, "total_return": 1.2562672474500514, "turnover": 16.716551444508067, "n_trades": 168}, "full": {"cagr": 0.09726510558202639, "ann_vol": 0.09577963406234968, "sharpe": 1.0172755596126497, "sharpe_excess": 0.8882287086990922, "max_drawdown": -0.14658845454351643, "total_return": 3.40256078187464, "turnover": 50.576382223549345, "n_trades": 475}, "benchmark": {"name": "Equal-weight risk ETFs, same monthly execution", "is": {"cagr": 0.0839774163649456, "ann_vol": 0.07644612455913308, "sharpe": 1.0932385778291436, "sharpe_excess": 1.0383438102046425, "max_drawdown": -0.11595731213335891, "total_return": 1.2368994623085028, "turnover": 4.177036043573564, "n_trades": 360}, "oos": {"cagr": 0.0992039565889804, "ann_vol": 0.1108363711220716, "sharpe": 0.9089368215545782, "sharpe_excess": 0.673118445629764, "max_drawdown": -0.230078843995278, "total_return": 0.761236436361121, "turnover": 1.8197225513684823, "n_trades": 216}, "full": {"cagr": 0.08965871585938667, "ann_vol": 0.0908597221331781, "sharpe": 0.9906272110935187, "sharpe_excess": 0.8541215351155539, "max_drawdown": -0.2300788439952769, "total_return": 2.939708837494363, "turnover": 5.996758594942046, "n_trades": 576}}}
```
