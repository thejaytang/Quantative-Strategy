# backtest_results — 1130_comparing_deep_learning_models_for_the_t

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C590；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1130_comparing_deep_learning_models_for_the_t && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:35:38 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1130_comparing_deep_learning_models_for_the_t/logs/run_20261129_153538.log
- 日志 sha256：956ea0f3f7a46ecece390b1ff0ee8032720977d5d699a3fde7918a4c9dc44bf5
- 全样本 n_trades：3655
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:34:02+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False); cash distributions explicitly credited on ex-date
ROBUSTNESS (IS only)
ridge_alpha=10 {"cagr": 0.030772191584574227, "ann_vol": 0.11020655235961552, "sharpe": 0.3302065709184393, "sharpe_excess": 0.30151026966629446, "max_drawdown": -0.2210032687937653, "total_return": 0.23574801955821423, "turnover": 4.805073342490896, "n_trades": 1830}
ridge_alpha=3 {"cagr": 0.030238423120960478, "ann_vol": 0.11027173680043921, "sharpe": 0.3253794253806313, "sharpe_excess": 0.29670227121321324, "max_drawdown": -0.21974814873961135, "total_return": 0.23128571268610565, "turnover": 4.878394493840856, "n_trades": 1830}
ridge_alpha=30 {"cagr": 0.031269030645270535, "ann_vol": 0.1101095399363878, "sharpe": 0.33477611393997225, "sharpe_excess": 0.3060536499404529, "max_drawdown": -0.2236267493089984, "total_return": 0.23991404075833556, "turnover": 4.7017430638744315, "n_trades": 1830}
trailing_volatility {"cagr": 0.03268518518918495, "ann_vol": 0.10918981458437958, "sharpe": 0.3492228501998013, "sharpe_excess": 0.32029693969818757, "max_drawdown": -0.24167274367810032, "total_return": 0.2518546693433614, "turnover": 4.450532107463583, "n_trades": 1830}
FORECAST_LOG_VOL_RMSE IS: 0.413193
FORECAST_LOG_VOL_RMSE OOS: 0.524677
PARAM_COMBOS_TRIED: 4
LOOKAHEAD CHECK: lagged closes; only published session bars; split-adjusted OHLC with dated payouts; complete IS labels, frozen OOS model, and IS prefix reproduced
IS {"cagr": 0.030772191584574227, "ann_vol": 0.11020655235961552, "sharpe": 0.3302065709184393, "sharpe_excess": 0.30151026966629446, "max_drawdown": -0.2210032687937653, "total_return": 0.23574801955821423, "turnover": 4.805073342490896, "n_trades": 1830}
OOS {"cagr": 0.19938904026538284, "ann_vol": 0.15343187364611088, "sharpe": 1.2623948214246083, "sharpe_excess": 1.0974554225625068, "max_drawdown": -0.2644596345146063, "total_return": 2.560140992724098, "turnover": 5.676194181600963, "n_trades": 1825}
FULL {"cagr": 0.11188887466188313, "ann_vol": 0.13365214373914497, "sharpe": 0.8607513656077224, "sharpe_excess": 0.7543104784125922, "max_drawdown": -0.2644596345146064, "total_return": 3.399437181106843, "turnover": 5.240633762045929, "n_trades": 3655}
BENCHMARK {"cagr": 0.08914780534428401, "ann_vol": 0.1541922362465445, "sharpe": 0.6313855774489283, "sharpe_excess": 0.5391036839310818, "max_drawdown": -0.3246946903217335, "total_return": 2.2963865270603456, "turnover": 1.0267843121081364, "n_trades": 3655}
RESULTS_JSON: {"strategy": "1130_ comparing_deep_learning_models_for_the_t", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.030772191584574227, "ann_vol": 0.11020655235961552, "sharpe": 0.3302065709184393, "sharpe_excess": 0.30151026966629446, "max_drawdown": -0.2210032687937653, "total_return": 0.23574801955821423, "turnover": 4.805073342490896, "n_trades": 1830}, "oos": {"cagr": 0.19938904026538284, "ann_vol": 0.15343187364611088, "sharpe": 1.2623948214246083, "sharpe_excess": 1.0974554225625068, "max_drawdown": -0.2644596345146063, "total_return": 2.560140992724098, "turnover": 5.676194181600963, "n_trades": 1825}, "full": {"cagr": 0.11188887466188313, "ann_vol": 0.13365214373914497, "sharpe": 0.8607513656077224, "sharpe_excess": 0.7543104784125922, "max_drawdown": -0.2644596345146064, "total_return": 3.399437181106843, "turnover": 5.240633762045929, "n_trades": 3655}, "benchmark": {"cagr": 0.08914780534428401, "ann_vol": 0.1541922362465445, "sharpe": 0.6313855774489283, "sharpe_excess": 0.5391036839310818, "max_drawdown": -0.3246946903217335, "total_return": 2.2963865270603456, "turnover": 1.0267843121081364, "n_trades": 3655}}
```
