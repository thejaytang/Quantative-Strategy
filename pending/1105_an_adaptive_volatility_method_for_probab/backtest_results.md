# backtest_results — 1105_an_adaptive_volatility_method_for_probab

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C565；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1105_an_adaptive_volatility_method_for_probab && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:15:13 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1105_an_adaptive_volatility_method_for_probab/logs/run_20261129_151513.log
- 日志 sha256：1bec0b24233b4e367c67f4eb046035505ca36fb90cb9b8043f2691a9e5a2197f
- 全样本 n_trades：1944
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:14:32+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted open/close, ex-date cash distributions (auto_adjust=False)
ROBUSTNESS (IS only)
default: {"cagr": 0.08469318162701467, "ann_vol": 0.1793001194032139, "sharpe": 0.5432258533251672, "sharpe_excess": 0.5280300095825913, "max_drawdown": -0.48696710420608, "total_return": 1.2531436871082455, "turnover": 1.5038087600824634, "n_trades": 1080}
learning_rate_0.05: {"cagr": 0.08610134049039608, "ann_vol": 0.17921656972909347, "sharpe": 0.5506451196967104, "sharpe_excess": 0.5354083210725499, "max_drawdown": -0.4870745425879335, "total_return": 1.2825421801186074, "turnover": 1.3963761979723714, "n_trades": 1080}
learning_rate_0.15: {"cagr": 0.08457010761852812, "ann_vol": 0.179166077854468, "sharpe": 0.5428600795640101, "sharpe_excess": 0.5276453459004806, "max_drawdown": -0.4852545969884723, "total_return": 1.2505905039640717, "turnover": 1.5131236932973848, "n_trades": 1080}
correlation_42_sessions: {"cagr": 0.08542869461171465, "ann_vol": 0.17900512859408088, "sharpe": 0.5476156656534911, "sharpe_excess": 0.5323747297882284, "max_drawdown": -0.48665372212077196, "total_return": 1.268456391839155, "turnover": 1.5845952855741123, "n_trades": 1080}
correlation_84_sessions: {"cagr": 0.085395085127278, "ann_vol": 0.17947188258535343, "sharpe": 0.5464830112123868, "sharpe_excess": 0.5312856767053978, "max_drawdown": -0.4855367994752595, "total_return": 1.2677546365220964, "turnover": 1.4636027035054722, "n_trades": 1080}
fixed_garch_coefficients: {"cagr": 0.08475882587679107, "ann_vol": 0.18120390746832946, "sharpe": 0.5397652857210217, "sharpe_excess": 0.5247882550756318, "max_drawdown": -0.49262091711924905, "total_return": 1.2545065495536094, "turnover": 0.7683658574363339, "n_trades": 1080}
doubled_friction: {"cagr": 0.08388112895658706, "ann_vol": 0.17929856532995495, "sharpe": 0.5390511098726656, "sharpe_excess": 0.5238785661208553, "max_drawdown": -0.4877136768054422, "total_return": 1.2363455930910097, "turnover": 1.5028241583967565, "n_trades": 1080}
STRATEGY IS: {"cagr": 0.08469318162701467, "ann_vol": 0.1793001194032139, "sharpe": 0.5432258533251672, "sharpe_excess": 0.5280300095825913, "max_drawdown": -0.48696710420608, "total_return": 1.2531436871082455, "turnover": 1.5038087600824634, "n_trades": 1080}
STRATEGY OOS: {"cagr": 0.11259805114399302, "ann_vol": 0.1746225411011346, "sharpe": 0.6988348386557504, "sharpe_excess": 0.5596530684975939, "max_drawdown": -0.3548900752270686, "total_return": 1.3430790906525996, "turnover": 1.152458591261053, "n_trades": 864}
STRATEGY FULL: {"cagr": 0.09699626023428842, "ann_vol": 0.17722060517467872, "sharpe": 0.6113153617955671, "sharpe_excess": 0.5418138855580303, "max_drawdown": -0.48696710420608, "total_return": 4.279293861499226, "turnover": 1.3477996654699977, "n_trades": 1944}
BENCHMARK (equal weight) IS: {"cagr": 0.08509427208067888, "ann_vol": 0.1963373454679789, "sharpe": 0.5143156368219537, "sharpe_excess": 0.500739055541354, "max_drawdown": -0.5177766785172877, "total_return": 1.2614824498914925, "turnover": 0.37344418686043956, "n_trades": 1080}
BENCHMARK (equal weight) OOS: {"cagr": 0.11704194549749602, "ann_vol": 0.18430628500050242, "sharpe": 0.6932223502486317, "sharpe_excess": 0.561349774192966, "max_drawdown": -0.3663830828390986, "total_return": 1.4188118726937318, "turnover": 0.32230307144168935, "n_trades": 864}
BENCHMARK (equal weight) FULL: {"cagr": 0.09916555086286882, "ann_vol": 0.19106978090930588, "sharpe": 0.5907424273039663, "sharpe_excess": 0.5263991273997816, "max_drawdown": -0.5177766785172877, "total_return": 4.470100599686054, "turnover": 0.35073613141616783, "n_trades": 1944}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1105_an_adaptive_volatility_method_for_probab", "data_range": {"history_start": "1998-12-22", "start": "2008-01-02", "is_end": "2017-12-29", "oos_start": "2018-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08469318162701467, "ann_vol": 0.1793001194032139, "sharpe": 0.5432258533251672, "sharpe_excess": 0.5280300095825913, "max_drawdown": -0.48696710420608, "total_return": 1.2531436871082455, "turnover": 1.5038087600824634, "n_trades": 1080}, "oos": {"cagr": 0.11259805114399302, "ann_vol": 0.1746225411011346, "sharpe": 0.6988348386557504, "sharpe_excess": 0.5596530684975939, "max_drawdown": -0.3548900752270686, "total_return": 1.3430790906525996, "turnover": 1.152458591261053, "n_trades": 864}, "full": {"cagr": 0.09699626023428842, "ann_vol": 0.17722060517467872, "sharpe": 0.6113153617955671, "sharpe_excess": 0.5418138855580303, "max_drawdown": -0.48696710420608, "total_return": 4.279293861499226, "turnover": 1.3477996654699977, "n_trades": 1944}, "benchmark": {"cagr": 0.09916555086286882, "ann_vol": 0.19106978090930588, "sharpe": 0.5907424273039663, "sharpe_excess": 0.5263991273997816, "max_drawdown": -0.5177766785172877, "total_return": 4.470100599686054, "turnover": 0.35073613141616783, "n_trades": 1944}}
```
