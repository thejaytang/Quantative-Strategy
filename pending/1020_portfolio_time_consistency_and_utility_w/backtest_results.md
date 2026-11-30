# backtest_results — 1020_portfolio_time_consistency_and_utility_w

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C443；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1020_portfolio_time_consistency_and_utility_w && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 01:26:37 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1020_portfolio_time_consistency_and_utility_w/logs/run_20261129_012637.log
- 日志 sha256：4a3ca763995e6a8d42c91454cdfd40aeea02e324cac6689b60bb8bf63edaf2f6
- 全样本 n_trades：216
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T00:23:19.266300+00:00
SOURCE_FETCHED_AT: yahoo=2026-11-29T00:23:17.372459+00:00, fred=2026-11-29T00:23:19.266300+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with explicit ex-date cash distributions
ROBUSTNESS: IS only, default fixed before the backtest
  default: mean absolute target difference 0.0000 bps | {"cagr": 0.048028257906504335, "ann_vol": 0.06989264330479537, "sharpe": 0.7062352779039165, "sharpe_excess": 0.6659602936676974, "max_drawdown": -0.10197750436077113, "total_return": 0.5979685813530218, "turnover": 5.454534538058153, "n_trades": 120}
  lookback_45: mean absolute target difference 152.6477 bps | {"cagr": 0.046362998283182355, "ann_vol": 0.06849062044685159, "sharpe": 0.6960448527512995, "sharpe_excess": 0.6552801947139636, "max_drawdown": -0.0982424390002643, "total_return": 0.5727783672707496, "turnover": 5.948100017950408, "n_trades": 120}
  lookback_75: mean absolute target difference 173.8187 bps | {"cagr": 0.04766281707699083, "ann_vol": 0.06890721664157624, "sharpe": 0.7102786211047186, "sharpe_excess": 0.6692128171592411, "max_drawdown": -0.10197750436077102, "total_return": 0.5924097085666529, "turnover": 4.68182432525054, "n_trades": 120}
  exponential_discount: mean absolute target difference 1.8506 bps | {"cagr": 0.04804659347220297, "ann_vol": 0.06992189065954833, "sharpe": 0.7062194254440771, "sharpe_excess": 0.6659600475149219, "max_drawdown": -0.10200972473751513, "total_return": 0.5982479507971383, "turnover": 5.455282023919635, "n_trades": 120}
  refined_grid: mean absolute target difference 1.0266 bps | {"cagr": 0.04802399054505546, "ann_vol": 0.06987618390226202, "sharpe": 0.7063268469583418, "sharpe_excess": 0.6660416209781328, "max_drawdown": -0.10195522100096666, "total_return": 0.5979035680984557, "turnover": 5.452306484890894, "n_trades": 120}
IS 2008-01-02 to 2017-12-29: {"cagr": 0.048028257906504335, "ann_vol": 0.06989264330479537, "sharpe": 0.7062352779039165, "sharpe_excess": 0.6659602936676974, "max_drawdown": -0.10197750436077113, "total_return": 0.5979685813530218, "turnover": 5.454534538058153, "n_trades": 120}
OOS 2018-01-02 to 2025-12-31: {"cagr": 0.06960303513865229, "ann_vol": 0.07813749638958171, "sharpe": 0.9003534287843094, "sharpe_excess": 0.5894531418052807, "max_drawdown": -0.13785468106938614, "total_return": 0.71080771065102, "turnover": 5.331218648815961, "n_trades": 96}
FULL 2008-01-02 to 2025-12-31: {"cagr": 0.057553805706314964, "ann_vol": 0.07366216231293114, "sharpe": 0.7966247466573031, "sharpe_excess": 0.6293935490966199, "max_drawdown": -0.13785468106938548, "total_return": 1.733816970356807, "turnover": 10.785753186874114, "n_trades": 216}
BENCHMARK SPY buy and hold: {"ticker": "SPY", "cagr": 0.0974572567004397, "ann_vol": 0.18311055277050536, "sharpe": 0.5995364365484812, "sharpe_excess": 0.531888394834159, "max_drawdown": -0.5166605081537827, "total_return": 4.319308558620924, "turnover": 0.9995002498750626, "n_trades": 1}
LOOK_AHEAD_CHECK: IS signals and daily results match the run on the IS-only prefix
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1020_portfolio_time_consistency_and_utility_w", "data_range": {"start": "2008-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.048028257906504335, "ann_vol": 0.06989264330479537, "sharpe": 0.7062352779039165, "sharpe_excess": 0.6659602936676974, "max_drawdown": -0.10197750436077113, "total_return": 0.5979685813530218, "turnover": 5.454534538058153, "n_trades": 120}, "oos": {"cagr": 0.06960303513865229, "ann_vol": 0.07813749638958171, "sharpe": 0.9003534287843094, "sharpe_excess": 0.5894531418052807, "max_drawdown": -0.13785468106938614, "total_return": 0.71080771065102, "turnover": 5.331218648815961, "n_trades": 96}, "full": {"cagr": 0.057553805706314964, "ann_vol": 0.07366216231293114, "sharpe": 0.7966247466573031, "sharpe_excess": 0.6293935490966199, "max_drawdown": -0.13785468106938548, "total_return": 1.733816970356807, "turnover": 10.785753186874114, "n_trades": 216}, "benchmark": {"ticker": "SPY", "cagr": 0.0974572567004397, "ann_vol": 0.18311055277050536, "sharpe": 0.5995364365484812, "sharpe_excess": 0.531888394834159, "max_drawdown": -0.5166605081537827, "total_return": 4.319308558620924, "turnover": 0.9995002498750626, "n_trades": 1}}
```
