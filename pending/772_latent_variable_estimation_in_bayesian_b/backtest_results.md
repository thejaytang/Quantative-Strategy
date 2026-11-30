# backtest_results — 772_latent_variable_estimation_in_bayesian_b

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C313；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/772_latent_variable_estimation_in_bayesian_b && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:48:21 CET；耗时：18s；退出码：0
- 日志路径：/workspace/investment-system/strategies/772_latent_variable_estimation_in_bayesian_b/logs/run_20261127_194821.log
- 日志 sha256：138a1adae65bfbdf6f3fc6cb6d9828a9684ff214deb7f721c47879f5f2e144bb
- 全样本 n_trades：997
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:44:13.754230+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, auto_adjust=False | explicit ex-date cash distributions with delayed settlement
ROBUSTNESS (IS only)
  default: {"cagr": 0.020504714011180925, "ann_vol": 0.19619106201182607, "sharpe": 0.20184890048392853, "sharpe_excess": 0.134392871962178, "max_drawdown": -0.4573350307244247, "total_return": 0.2669861967136511, "turnover": 14.940536253965385, "n_trades": 541}
  lookback_sessions=80: {"cagr": 0.01972041807515068, "ann_vol": 0.2046120905483032, "sharpe": 0.19796517789944915, "sharpe_excess": 0.13330448092435668, "max_drawdown": -0.5720455819095718, "total_return": 0.2556801688174646, "turnover": 15.08062231674405, "n_trades": 520}
  lookback_sessions=120: {"cagr": 0.04205045691370235, "ann_vol": 0.192916204266939, "sharpe": 0.31034544818742393, "sharpe_excess": 0.241743690384305, "max_drawdown": -0.5149384971189699, "total_return": 0.6164418652319814, "turnover": 14.011410689935074, "n_trades": 571}
  tau=0.025: {"cagr": 0.017621830684835027, "ann_vol": 0.17944948758823337, "sharpe": 0.18714383090478273, "sharpe_excess": 0.11339612986150899, "max_drawdown": -0.511312134976462, "total_return": 0.22588002170542132, "turnover": 12.73516097494943, "n_trades": 525}
  tau=0.1: {"cagr": 0.03030896865023469, "ann_vol": 0.1926751068313616, "sharpe": 0.2517134987212701, "sharpe_excess": 0.18302160641723253, "max_drawdown": -0.4703393365855675, "total_return": 0.41639489765062065, "turnover": 16.70093162893107, "n_trades": 543}
  friction_x2: {"cagr": 0.005386967231968187, "ann_vol": 0.19641009526842665, "sharpe": 0.12587889510546166, "sharpe_excess": 0.05850150016153594, "max_drawdown": -0.4709268627851422, "total_return": 0.06463991886680676, "turnover": 14.929031569716098, "n_trades": 541}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: signal lag, completed labels, prior-date ^IRX, fill-day close/distribution isolation, split units (1 reported split events), identical truncated IS replay
SAMPLE: 2004-05-03 to 2024-02-22 | IS through 2015-12-31
MIN_CASH: strategy=0 | benchmark=1.61329283266e-16
已回测 | 确有交易 | 待审查
IS: {"cagr": 0.020504714011180925, "ann_vol": 0.19619106201182607, "sharpe": 0.20184890048392853, "sharpe_excess": 0.134392871962178, "max_drawdown": -0.4573350307244247, "total_return": 0.2669861967136511, "turnover": 14.940536253965385, "n_trades": 541}
OOS: {"cagr": 0.17679727794679012, "ann_vol": 0.19788487220389753, "sharpe": 0.9222506752500297, "sharpe_excess": 0.8374514464897161, "max_drawdown": -0.3112248783658782, "total_return": 2.7548382142603014, "turnover": 14.034849241027528, "n_trades": 456}
FULL: {"cagr": 0.08201917892107113, "ann_vol": 0.19691856304388652, "sharpe": 0.49917348905625025, "sharpe_excess": 0.4245938442804951, "max_drawdown": -0.4573350307244247, "total_return": 3.7573281883607876, "turnover": 14.568525222578156, "n_trades": 997}
BENCHMARK: {"name": "SPY with monthly dividend reinvestment", "cagr": 0.10020495317054179, "ann_vol": 0.18993617218697711, "sharpe": 0.597964300326665, "sharpe_excess": 0.5206264724612035, "max_drawdown": -0.5508391212417054, "total_return": 5.615835795260408, "turnover": 0.06933893792154744, "n_trades": 81}
RESULTS_JSON: {"strategy": "772_latent_variable_estimation_in_bayesian_b", "data_range": ["2004-05-03", "2024-02-22"], "is": {"cagr": 0.020504714011180925, "ann_vol": 0.19619106201182607, "sharpe": 0.20184890048392853, "sharpe_excess": 0.134392871962178, "max_drawdown": -0.4573350307244247, "total_return": 0.2669861967136511, "turnover": 14.940536253965385, "n_trades": 541}, "oos": {"cagr": 0.17679727794679012, "ann_vol": 0.19788487220389753, "sharpe": 0.9222506752500297, "sharpe_excess": 0.8374514464897161, "max_drawdown": -0.3112248783658782, "total_return": 2.7548382142603014, "turnover": 14.034849241027528, "n_trades": 456}, "full": {"cagr": 0.08201917892107113, "ann_vol": 0.19691856304388652, "sharpe": 0.49917348905625025, "sharpe_excess": 0.4245938442804951, "max_drawdown": -0.4573350307244247, "total_return": 3.7573281883607876, "turnover": 14.568525222578156, "n_trades": 997}, "benchmark": {"name": "SPY with monthly dividend reinvestment", "cagr": 0.10020495317054179, "ann_vol": 0.18993617218697711, "sharpe": 0.597964300326665, "sharpe_excess": 0.5206264724612035, "max_drawdown": -0.5508391212417054, "total_return": 5.615835795260408, "turnover": 0.06933893792154744, "n_trades": 81}}
```
