# backtest_results — 766_optimal_investment_and_consumption_in_a

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C309；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/766_optimal_investment_and_consumption_in_a && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:44:22 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/766_optimal_investment_and_consumption_in_a/logs/run_20261127_194422.log
- 日志 sha256：ae4ac333c25b7904d1805f3de0560ffa491dc3a2c0ad09376a6ffa6c665f95d9
- 全样本 n_trades：104
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:40:57.057668+00:00
DATA_SOURCES: SPY=2026-11-27T18:40:56.813722+00:00 ^IRX=2026-11-27T18:40:57.057668+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at the open
CALIBRATION_LAST_OPEN: 2009-12-01
MODEL_ANNUAL_VOL_CUTOFFS: [0.13271040463009692, 0.20793763397878132]
MODEL_STATES_OBSERVATIONS: [43, 42, 43]
MODEL_SPY_WEIGHTS: [1.0, 0.8845822519131696, 0.385041029728696]
ROBUSTNESS: IS only, official specification fixed in config.yaml
  default {"cagr": 0.11942116208872483, "ann_vol": 0.12396844042158764, "sharpe": 0.9723121934334581, "sharpe_excess": 0.9563087714093158, "max_drawdown": -0.1622260827924792, "total_return": 1.4624354003449491, "turnover": 0.6887072617432585, "n_trades": 43}
  risk_aversion=1.5 {"cagr": 0.12606795588821243, "ann_vol": 0.13322145649539152, "sharpe": 0.9582012937689979, "sharpe_excess": 0.943304962439767, "max_drawdown": -0.17312112294307636, "total_return": 1.5816831272185323, "turnover": 0.5046687102699581, "n_trades": 14}
  risk_aversion=2.5 {"cagr": 0.11179704742028665, "ann_vol": 0.11295894102051032, "sharpe": 0.9949648071463766, "sharpe_excess": 0.9774084846352076, "max_drawdown": -0.1477132821572832, "total_return": 1.3316116038786867, "turnover": 0.8832980730792402, "n_trades": 43}
  myopic {"cagr": 0.11987148670779174, "ann_vol": 0.12482328336768743, "sharpe": 0.9697327303145354, "sharpe_excess": 0.9538384977596206, "max_drawdown": -0.16385942832883293, "total_return": 1.4703595152057332, "turnover": 0.6777068108525646, "n_trades": 43}
  cost_and_slippage_x3 {"cagr": 0.11865048492516257, "ann_vol": 0.12395387342937303, "sharpe": 0.9668536744980597, "sharpe_excess": 0.9508483188548348, "max_drawdown": -0.16318142841464645, "total_return": 1.448925798933777, "turnover": 0.688497686601192, "n_trades": 43}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.11942116208872483, "ann_vol": 0.12396844042158764, "sharpe": 0.9723121934334581, "sharpe_excess": 0.9563087714093158, "max_drawdown": -0.1622260827924792, "total_return": 1.4624354003449491, "turnover": 0.6887072617432585, "n_trades": 43}
OOS: {"cagr": 0.10284593293491075, "ann_vol": 0.15581127174089401, "sharpe": 0.706578420463565, "sharpe_excess": 0.5395913698154219, "max_drawdown": -0.3120151322590835, "total_return": 1.184113579220377, "turnover": 0.8625926360991766, "n_trades": 61}
FULL: {"cagr": 0.11110675871830435, "ann_vol": 0.1407679995128332, "sharpe": 0.8191993199005064, "sharpe_excess": 0.7197568566767052, "max_drawdown": -0.3120151322590835, "total_return": 4.378238595846368, "turnover": 0.7756067368500557, "n_trades": 104}
BENCHMARK (SPY buy and hold, full): {"cagr": 0.1398168658586174, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610578, "sharpe_excess": 0.7655712646408234, "max_drawdown": -0.3372273754869103, "total_return": 7.082709586088469, "turnover": 0.06259295799416395, "n_trades": 1}
RESULTS_JSON: {"strategy": "766_optimal_investment_and_consumption_in_a", "data_range": "2010-01-04..2025-12-31", "is": {"cagr": 0.11942116208872483, "ann_vol": 0.12396844042158764, "sharpe": 0.9723121934334581, "sharpe_excess": 0.9563087714093158, "max_drawdown": -0.1622260827924792, "total_return": 1.4624354003449491, "turnover": 0.6887072617432585, "n_trades": 43}, "oos": {"cagr": 0.10284593293491075, "ann_vol": 0.15581127174089401, "sharpe": 0.706578420463565, "sharpe_excess": 0.5395913698154219, "max_drawdown": -0.3120151322590835, "total_return": 1.184113579220377, "turnover": 0.8625926360991766, "n_trades": 61}, "full": {"cagr": 0.11110675871830435, "ann_vol": 0.1407679995128332, "sharpe": 0.8191993199005064, "sharpe_excess": 0.7197568566767052, "max_drawdown": -0.3120151322590835, "total_return": 4.378238595846368, "turnover": 0.7756067368500557, "n_trades": 104}, "benchmark": {"cagr": 0.1398168658586174, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610578, "sharpe_excess": 0.7655712646408234, "max_drawdown": -0.3372273754869103, "total_return": 7.082709586088469, "turnover": 0.06259295799416395, "n_trades": 1}}
```
