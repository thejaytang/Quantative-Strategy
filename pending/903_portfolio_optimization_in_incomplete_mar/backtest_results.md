# backtest_results — 903_portfolio_optimization_in_incomplete_mar

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C311；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/903_portfolio_optimization_in_incomplete_mar && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:42:15 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/903_portfolio_optimization_in_incomplete_mar/logs/run_20261128_054215.log
- 日志 sha256：69db49f02b0d43239976ec9360ba501ca61fd07e162febe43eaf7dae35dcd3cb
- 全样本 n_trades：476
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:31:06.288823+00:00
PRICE_ADJUSTMENT: Yahoo Finance Adj Close / Close applied to OHLC, total-return
ROBUSTNESS (IS only)
  MEM_48m {"cagr": 0.05554244913565354, "ann_vol": 0.039361026680581036, "sharpe": 1.3931292186122959, "sharpe_excess": 1.2074998887427053, "max_drawdown": -0.04749355145321976, "total_return": 0.3825088020035132, "turnover": 0.7205044233923097, "n_trades": 221}
  MEM_72m {"cagr": 0.056592517901579154, "ann_vol": 0.03960749280852307, "sharpe": 1.4098158362108573, "sharpe_excess": 1.2257055502901135, "max_drawdown": -0.045971700430820106, "total_return": 0.39077041464893725, "turnover": 0.6760284963506837, "n_trades": 221}
  market_close_60m {"cagr": 0.06131127737821296, "ann_vol": 0.04165982238874007, "sharpe": 1.4493527024298252, "sharpe_excess": 1.274099416972936, "max_drawdown": -0.04457945736070845, "total_return": 0.42840569388203487, "turnover": 0.5204857965529208, "n_trades": 194}
PARAM_COMBOS_TRIED: 4
MEM_BAND_SLACK: 144/144 signals; median largest gap 2.89%; max 10.69% of signal close
IS: {"cagr": 0.055686720591684, "ann_vol": 0.03958136523648256, "sharpe": 1.3890471521991696, "sharpe_excess": 1.204493330308722, "max_drawdown": -0.04637253101684724, "total_return": 0.3836414558063861, "turnover": 0.7369119164834945, "n_trades": 220}
OOS: {"cagr": 0.01842973445360152, "ann_vol": 0.07162552042744141, "sharpe": 0.29076763495754665, "sharpe_excess": -0.07441675817354976, "max_drawdown": -0.2192657807945514, "total_return": 0.1154767788840736, "turnover": 0.8454777010421342, "n_trades": 256}
FULL: {"cagr": 0.036903248200507166, "ann_vol": 0.057855997398475606, "sharpe": 0.6553287712656285, "sharpe_excess": 0.36692804599918516, "max_drawdown": -0.2192657807945516, "total_return": 0.5434199142533822, "turnover": 0.7911588360045112, "n_trades": 476}
BENCHMARK SPY: {"is": {"cagr": 0.11945268531514008, "ann_vol": 0.13077542125947528, "sharpe": 0.9285404429643423, "sharpe_excess": 0.8729791699656743, "max_drawdown": -0.19348885427497353, "total_return": 0.9662807173091241, "turnover": 0.16672069652202104, "n_trades": 1}, "oos": {"cagr": 0.15034305918309565, "ann_vol": 0.20744344357038966, "sharpe": 0.7793244820420354, "sharpe_excess": 0.6530930354233274, "max_drawdown": -0.3371724729089588, "total_return": 1.312058107259511, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13478253312899113, "ann_vol": 0.1733509223397919, "sharpe": 0.8164633747032463, "sharpe_excess": 0.7200297615974335, "max_drawdown": -0.3371724729089588, "total_return": 3.5461552736026016, "turnover": 0.08341559037384089, "n_trades": 1}}
已回测
RESULTS_JSON: {"strategy": "903_portfolio_optimization_in_incomplete_mar", "data_range": {"start": "2007-11-01", "end": "2025-12-31", "backtest_start": "2014-01-02", "oos_start": "2020-01-02"}, "is": {"cagr": 0.055686720591684, "ann_vol": 0.03958136523648256, "sharpe": 1.3890471521991696, "sharpe_excess": 1.204493330308722, "max_drawdown": -0.04637253101684724, "total_return": 0.3836414558063861, "turnover": 0.7369119164834945, "n_trades": 220}, "oos": {"cagr": 0.01842973445360152, "ann_vol": 0.07162552042744141, "sharpe": 0.29076763495754665, "sharpe_excess": -0.07441675817354976, "max_drawdown": -0.2192657807945514, "total_return": 0.1154767788840736, "turnover": 0.8454777010421342, "n_trades": 256}, "full": {"cagr": 0.036903248200507166, "ann_vol": 0.057855997398475606, "sharpe": 0.6553287712656285, "sharpe_excess": 0.36692804599918516, "max_drawdown": -0.2192657807945516, "total_return": 0.5434199142533822, "turnover": 0.7911588360045112, "n_trades": 476}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.11945268531514008, "ann_vol": 0.13077542125947528, "sharpe": 0.9285404429643423, "sharpe_excess": 0.8729791699656743, "max_drawdown": -0.19348885427497353, "total_return": 0.9662807173091241, "turnover": 0.16672069652202104, "n_trades": 1}, "oos": {"cagr": 0.15034305918309565, "ann_vol": 0.20744344357038966, "sharpe": 0.7793244820420354, "sharpe_excess": 0.6530930354233274, "max_drawdown": -0.3371724729089588, "total_return": 1.312058107259511, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13478253312899113, "ann_vol": 0.1733509223397919, "sharpe": 0.8164633747032463, "sharpe_excess": 0.7200297615974335, "max_drawdown": -0.3371724729089588, "total_return": 3.5461552736026016, "turnover": 0.08341559037384089, "n_trades": 1}}}
```
