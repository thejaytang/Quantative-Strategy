# backtest_results — 646_dynamic_factor_models_with_forward_looki

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C230；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/646_dynamic_factor_models_with_forward_looki && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:58:23 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/646_dynamic_factor_models_with_forward_looki/logs/run_20261127_185823.log
- 日志 sha256：1d95018969ceaaf41a4544a37cdbb5815cadbf5903da3f1458ea01702d98df18
- 全样本 n_trades：576
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:54:44.285885+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close; total return with ex-date cash distributions reinvested at the open
IS: {"cagr": 0.11973068049211455, "ann_vol": 0.09832300182562637, "sharpe": 1.1996095932313076, "sharpe_excess": 1.1448493535193949, "max_drawdown": -0.11633691712686611, "total_return": 1.4667721883345735, "turnover": 3.82341265327743, "n_trades": 330}
OOS: {"cagr": 0.030475622134800817, "ann_vol": 0.14892621958926544, "sharpe": 0.2762929314375173, "sharpe_excess": 0.10069433236170039, "max_drawdown": -0.29756672946974916, "total_return": 0.19679394992857135, "turnover": 4.2778421264402295, "n_trades": 246}
FULL: {"cagr": 0.0805835537782622, "ann_vol": 0.12259058874156305, "sharpe": 0.6937446146040503, "sharpe_excess": 0.5773840528682476, "max_drawdown": -0.2975667294697495, "total_return": 1.9522180308508403, "turnover": 4.018094370757403, "n_trades": 576}
BENCHMARK: {"ticker": "SPY", "cagr": 0.1474188397626952, "ann_vol": 0.16667154441532644, "sharpe": 0.9088178576610646, "sharpe_excess": 0.8232847190143778, "max_drawdown": -0.3372273754869102, "total_return": 5.82671439301491, "turnover": 0.07151937183922691, "n_trades": 1}
ROBUSTNESS (IS only; the default is fixed)
default: {"cagr": 0.11973068049211455, "ann_vol": 0.09832300182562637, "sharpe": 1.1996095932313076, "sharpe_excess": 1.1448493535193949, "max_drawdown": -0.11633691712686611, "total_return": 1.4667721883345735, "turnover": 3.82341265327743, "n_trades": 330}
lookback_months=30: {"cagr": 0.12067087397412157, "ann_vol": 0.0978857810182891, "sharpe": 1.213112735089491, "sharpe_excess": 1.1579691208471148, "max_drawdown": -0.11890455985433335, "total_return": 1.4833578888034844, "turnover": 4.439553033967525, "n_trades": 333}
lookback_months=42: {"cagr": 0.11791704463888686, "ann_vol": 0.09835504568461298, "sharpe": 1.1827630173095685, "sharpe_excess": 1.1281726376877277, "max_drawdown": -0.11633581702740825, "total_return": 1.4350518680515996, "turnover": 3.692323367784191, "n_trades": 330}
without_views: {"cagr": 0.11268801702241271, "ann_vol": 0.09395681925648823, "sharpe": 1.1837155955288723, "sharpe_excess": 1.1263790201721626, "max_drawdown": -0.1189056567565765, "total_return": 1.3455851421854255, "turnover": 3.19280825946234, "n_trades": 333}
PARAM_COMBOS_TRIED: 4
FILLS: 576 across 168 scheduled rebalances
STATUS: 已回测 | pending review
RESULTS_JSON: {"strategy": "646_ dynamic_factor_models_with_forward_looki", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.11973068049211455, "ann_vol": 0.09832300182562637, "sharpe": 1.1996095932313076, "sharpe_excess": 1.1448493535193949, "max_drawdown": -0.11633691712686611, "total_return": 1.4667721883345735, "turnover": 3.82341265327743, "n_trades": 330}, "oos": {"cagr": 0.030475622134800817, "ann_vol": 0.14892621958926544, "sharpe": 0.2762929314375173, "sharpe_excess": 0.10069433236170039, "max_drawdown": -0.29756672946974916, "total_return": 0.19679394992857135, "turnover": 4.2778421264402295, "n_trades": 246}, "full": {"cagr": 0.0805835537782622, "ann_vol": 0.12259058874156305, "sharpe": 0.6937446146040503, "sharpe_excess": 0.5773840528682476, "max_drawdown": -0.2975667294697495, "total_return": 1.9522180308508403, "turnover": 4.018094370757403, "n_trades": 576}, "benchmark": {"ticker": "SPY", "cagr": 0.1474188397626952, "ann_vol": 0.16667154441532644, "sharpe": 0.9088178576610646, "sharpe_excess": 0.8232847190143778, "max_drawdown": -0.3372273754869102, "total_return": 5.82671439301491, "turnover": 0.07151937183922691, "n_trades": 1}}
```
