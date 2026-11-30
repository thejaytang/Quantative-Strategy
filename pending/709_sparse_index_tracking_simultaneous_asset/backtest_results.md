# backtest_results — 709_sparse_index_tracking_simultaneous_asset

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C273；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/709_sparse_index_tracking_simultaneous_asset && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:18:54 CET；耗时：17s；退出码：0
- 日志路径：/workspace/investment-system/strategies/709_sparse_index_tracking_simultaneous_asset/logs/run_20261127_191854.log
- 日志 sha256：f363f638235c83ad3324b9579dfac19c6c84f493395aaef54bff13fc677de4b3
- 全样本 n_trades：159
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:15:34+00:00
PRICE_ADJUSTMENT: yfinance split-normalized Open/Close (auto_adjust=False); total returns with explicit ex-date cash distributions
ROBUSTNESS (IS only)
  default: {"tracking_error": 0.0227647715698384, "cagr": 0.07817361657229993, "ann_vol": 0.25063349913408456, "sharpe": 0.42609218660441306, "sharpe_excess": 0.40350974913848, "max_drawdown": -0.32677773267159305, "total_return": 0.2533319206091851, "turnover": 1.214520614307552, "n_trades": 79}
  five_sectors: {"tracking_error": 0.028424774363931822, "cagr": 0.09594429774489255, "ann_vol": 0.25118166183149115, "sharpe": 0.49077748105412344, "sharpe_excess": 0.468242255275568, "max_drawdown": -0.31976543626109044, "total_return": 0.31633201488142704, "turnover": 1.1356805279190938, "n_trades": 65}
  seven_sectors: {"tracking_error": 0.018985848795388737, "cagr": 0.07574701695977515, "ann_vol": 0.2505434583519965, "sharpe": 0.4172168375584265, "sharpe_excess": 0.39461669148310957, "max_drawdown": -0.3320649894641923, "total_return": 0.2448884895000223, "turnover": 0.9443038049000799, "n_trades": 88}
  longer_window: {"tracking_error": 0.02338718566327317, "cagr": 0.07624401243605661, "ann_vol": 0.25061029363298565, "sharpe": 0.4189663364937587, "sharpe_excess": 0.39637898573098435, "max_drawdown": -0.3267048830100694, "total_return": 0.2466147034428312, "turnover": 1.122136407242581, "n_trades": 78}
  higher_cost: {"tracking_error": 0.022806998466976112, "cagr": 0.07686850361829323, "ann_vol": 0.25064803414729897, "sharpe": 0.4212492642466679, "sharpe_excess": 0.3986684564236195, "max_drawdown": -0.3267777326715928, "total_return": 0.2487860094663008, "turnover": 1.2139571176508597, "n_trades": 79}
LOOK_AHEAD_CHECK: 24 lagged open rebalances, after-close input, split-normalized quantities, exact IS-only prefix match, nonnegative cash
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.07817361657229993, "ann_vol": 0.25063349913408456, "sharpe": 0.42609218660441306, "sharpe_excess": 0.40350974913848, "max_drawdown": -0.32677773267159305, "total_return": 0.2533319206091851, "turnover": 1.214520614307552, "n_trades": 79}
IS BENCHMARK: {"cagr": 0.07432408383543332, "ann_vol": 0.24983828003549588, "sharpe": 0.4125061371194028, "sharpe_excess": 0.3898221639611781, "max_drawdown": -0.33699813656214483, "total_return": 0.2399550312202503, "turnover": 0.33316672997834035, "n_trades": 1}
IS TRACKING_ERROR: 0.02276477
OOS: {"cagr": 0.22192315271953222, "ann_vol": 0.15059965341400858, "sharpe": 1.406357361464152, "sharpe_excess": 1.0948437738837429, "max_drawdown": -0.17919774385842901, "total_return": 0.8186537912044771, "turnover": 0.9826197495709135, "n_trades": 80}
OOS BENCHMARK: {"cagr": 0.23007383754307442, "ann_vol": 0.15342819216207138, "sharpe": 1.4263825644480819, "sharpe_excess": 1.1208131756003181, "max_drawdown": -0.1875531771978487, "total_return": 0.8550946189573827, "turnover": 0.0, "n_trades": 0}
OOS TRACKING_ERROR: 0.02126106
FULL: {"cagr": 0.14760969338495533, "ann_vol": 0.20684426333877376, "sharpe": 0.7694469662249683, "sharpe_excess": 0.6428759549625979, "max_drawdown": -0.32677773267159305, "total_return": 1.2793768490534805, "turnover": 1.0988777427677958, "n_trades": 159}
FULL BENCHMARK: {"cagr": 0.1493578544412555, "ann_vol": 0.20740317021554144, "sharpe": 0.7753015372987213, "sharpe_excess": 0.649072157338426, "max_drawdown": -0.33699813656214483, "total_return": 1.3002339061658148, "turnover": 0.16702523067879663, "n_trades": 1}
FULL TRACKING_ERROR: 0.02202306
RESULTS_JSON: {"strategy": "709_sparse_index_tracking_simultaneous_asset", "data_range": {"warmup_start": "2018-10-01", "start": "2020-01-02", "is_end": "2022-12-30", "oos_start": "2023-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.07817361657229993, "ann_vol": 0.25063349913408456, "sharpe": 0.42609218660441306, "sharpe_excess": 0.40350974913848, "max_drawdown": -0.32677773267159305, "total_return": 0.2533319206091851, "turnover": 1.214520614307552, "n_trades": 79}, "oos": {"cagr": 0.22192315271953222, "ann_vol": 0.15059965341400858, "sharpe": 1.406357361464152, "sharpe_excess": 1.0948437738837429, "max_drawdown": -0.17919774385842901, "total_return": 0.8186537912044771, "turnover": 0.9826197495709135, "n_trades": 80}, "full": {"cagr": 0.14760969338495533, "ann_vol": 0.20684426333877376, "sharpe": 0.7694469662249683, "sharpe_excess": 0.6428759549625979, "max_drawdown": -0.32677773267159305, "total_return": 1.2793768490534805, "turnover": 1.0988777427677958, "n_trades": 159}, "benchmark": {"name": "SPY", "is": {"cagr": 0.07432408383543332, "ann_vol": 0.24983828003549588, "sharpe": 0.4125061371194028, "sharpe_excess": 0.3898221639611781, "max_drawdown": -0.33699813656214483, "total_return": 0.2399550312202503, "turnover": 0.33316672997834035, "n_trades": 1}, "oos": {"cagr": 0.23007383754307442, "ann_vol": 0.15342819216207138, "sharpe": 1.4263825644480819, "sharpe_excess": 1.1208131756003181, "max_drawdown": -0.1875531771978487, "total_return": 0.8550946189573827, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1493578544412555, "ann_vol": 0.20740317021554144, "sharpe": 0.7753015372987213, "sharpe_excess": 0.649072157338426, "max_drawdown": -0.33699813656214483, "total_return": 1.3002339061658148, "turnover": 0.16702523067879663, "n_trades": 1}}}
```
