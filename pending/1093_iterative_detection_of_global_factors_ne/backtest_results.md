# backtest_results — 1093_iterative_detection_of_global_factors_ne

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C553；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1093_iterative_detection_of_global_factors_ne && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:46:52 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1093_iterative_detection_of_global_factors_ne/logs/run_20261129_144652.log
- 日志 sha256：595db1a439e0fac4d43113da8cd3bf330844be6bb94111b5352f26a6c22a1718
- 全样本 n_trades：3082
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:46:14+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close plus ex-date cash distributions (auto_adjust=False)
ROBUSTNESS (IS only)
  participation_threshold=0.25: {"cagr": 0.038111360027732744, "ann_vol": 0.11698941512103413, "sharpe": 0.3783702654652139, "sharpe_excess": 0.32058074814106075, "max_drawdown": -0.26798648659854496, "total_return": 0.2991016809079228, "turnover": 11.121373387413696, "n_trades": 1769}
  participation_threshold=0.35: {"cagr": 0.04684323768568066, "ann_vol": 0.11871705546824268, "sharpe": 0.4451964822934586, "sharpe_excess": 0.3881600313075779, "max_drawdown": -0.1954048310601394, "total_return": 0.3775033647272621, "turnover": 13.437209379325925, "n_trades": 1848}
  execution_cost_multiple=2: {"cagr": 0.021859458738532123, "ann_vol": 0.11802137855676587, "sharpe": 0.2423973470843614, "sharpe_excess": 0.1850916057025571, "max_drawdown": -0.24160920474812553, "total_return": 0.1633246176268779, "turnover": 12.52861918796842, "n_trades": 1830}
  leading_component_only: {"cagr": 0.04197711361958345, "ann_vol": 0.11801761806414617, "sharpe": 0.40763501748930986, "sharpe_excess": 0.3502209466919947, "max_drawdown": -0.20019122492217223, "total_return": 0.3333261431928498, "turnover": 9.14738492758372, "n_trades": 1477}
IGF: 144 rebalance signals, 144 with multiple retained components
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.0308637584082041, "ann_vol": 0.11789623206231466, "sharpe": 0.31694922636401185, "sharpe_excess": 0.2595849207183358, "max_drawdown": -0.2292476927806505, "total_return": 0.23696244751818218, "turnover": 12.537560060464838, "n_trades": 1830}
OOS: {"cagr": 0.0930380831497939, "ann_vol": 0.13847874909224606, "sharpe": 0.7117729302905644, "sharpe_excess": 0.4906048484776805, "max_drawdown": -0.20536924045593752, "total_return": 0.5574348743311748, "turnover": 12.839204078673173, "n_trades": 1252}
FULL: {"cagr": 0.05627672978929521, "ann_vol": 0.1268535272663976, "sharpe": 0.49518307000247325, "sharpe_excess": 0.3636751336553754, "max_drawdown": -0.2292476927806505, "total_return": 0.9264884540028699, "turnover": 12.662995197261214, "n_trades": 3082}
BENCHMARK: {"name": "SPY", "cagr": 0.12427300035574995, "ann_vol": 0.1592296391708767, "sharpe": 0.8156242025190679, "sharpe_excess": 0.7106485642171461, "max_drawdown": -0.31105519965933726, "total_return": 3.0667749571573832, "turnover": 0.08344059754593257, "n_trades": 1}
RESULTS_JSON: {"strategy": "1093_ iterative_detection_of_global_factors_ne", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.0308637584082041, "ann_vol": 0.11789623206231466, "sharpe": 0.31694922636401185, "sharpe_excess": 0.2595849207183358, "max_drawdown": -0.2292476927806505, "total_return": 0.23696244751818218, "turnover": 12.537560060464838, "n_trades": 1830}, "oos": {"cagr": 0.0930380831497939, "ann_vol": 0.13847874909224606, "sharpe": 0.7117729302905644, "sharpe_excess": 0.4906048484776805, "max_drawdown": -0.20536924045593752, "total_return": 0.5574348743311748, "turnover": 12.839204078673173, "n_trades": 1252}, "full": {"cagr": 0.05627672978929521, "ann_vol": 0.1268535272663976, "sharpe": 0.49518307000247325, "sharpe_excess": 0.3636751336553754, "max_drawdown": -0.2292476927806505, "total_return": 0.9264884540028699, "turnover": 12.662995197261214, "n_trades": 3082}, "benchmark": {"name": "SPY", "cagr": 0.12427300035574995, "ann_vol": 0.1592296391708767, "sharpe": 0.8156242025190679, "sharpe_excess": 0.7106485642171461, "max_drawdown": -0.31105519965933726, "total_return": 3.0667749571573832, "turnover": 0.08344059754593257, "n_trades": 1}}
```
