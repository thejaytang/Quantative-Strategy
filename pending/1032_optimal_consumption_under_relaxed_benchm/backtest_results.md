# backtest_results — 1032_optimal_consumption_under_relaxed_benchm

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C459；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1032_optimal_consumption_under_relaxed_benchm && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 07:16:03 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1032_optimal_consumption_under_relaxed_benchm/logs/run_20261129_071603.log
- 日志 sha256：7b5ce6cdc8eb8c4a38dc916fd167693447bbf21abe806f42c4ed9943a7188e13
- 全样本 n_trades：224
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T03:44:41+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (yfinance auto_adjust=False); ex-date distributions on prior units reinvested at the close
ROBUSTNESS (IS only)
beta_1.5: {"cagr": 0.10438765220921775, "ann_vol": 0.13827143378132215, "sharpe": 0.7875259655473108, "sharpe_excess": 0.7705853628087233, "max_drawdown": -0.19339002366040492, "total_return": 1.6948273972101342, "turnover": 0.7806585584700091, "n_trades": 137}
beta_2.5: {"cagr": 0.12184209260707313, "ann_vol": 0.14673499027960368, "sharpe": 0.8572283033510305, "sharpe_excess": 0.8410802169978421, "max_drawdown": -0.1933893345865918, "total_return": 2.151553936466126, "turnover": 0.37788206593323237, "n_trades": 126}
lambda_0.30: {"cagr": 0.12173839029949263, "ann_vol": 0.14651983048742678, "sharpe": 0.8576415501660715, "sharpe_excess": 0.8414682151253109, "max_drawdown": -0.19338950124145482, "total_return": 2.1486464935378677, "turnover": 0.37870146231231505, "n_trades": 127}
higher_cost: {"cagr": 0.1206437221991743, "ann_vol": 0.14506533703682195, "sharpe": 0.8580409680509906, "sharpe_excess": 0.8417589666771446, "max_drawdown": -0.19339290608200566, "total_return": 2.1181027789447535, "turnover": 0.3767835712422, "n_trades": 128}
IS: {"cagr": 0.12173859303219503, "ann_vol": 0.14651982588513113, "sharpe": 0.8576428064447381, "sharpe_excess": 0.8414694708405867, "max_drawdown": -0.1933894782717719, "total_return": 2.148652175084544, "turnover": 0.37833354884210674, "n_trades": 127}
OOS: {"cagr": 0.12909653868487858, "ann_vol": 0.18498008875701522, "sharpe": 0.7494281210487249, "sharpe_excess": 0.6126445055009855, "max_drawdown": -0.3369988494795837, "total_return": 1.3349658389852208, "turnover": 1.9367965734050459, "n_trades": 97}
FULL: {"cagr": 0.1247612965284921, "ann_vol": 0.16342938617818606, "sharpe": 0.8015641457122866, "sharpe_excess": 0.7293830685101291, "max_drawdown": -0.3369988494795836, "total_return": 6.351995267668914, "turnover": 1.0197963466042144, "n_trades": 224}
BENCHMARK: {"cagr": 0.14724513031882114, "ann_vol": 0.1789858565713259, "sharpe": 0.8573304777416642, "sharpe_excess": 0.7911750078991681, "max_drawdown": -0.3369981365621445, "total_return": 9.286365255696985, "turnover": 0.05890413072229086, "n_trades": 1}
BENCHMARK IS: {"cagr": 0.13001646352455554, "ann_vol": 0.16462921167631042, "sharpe": 0.8250449848645246, "sharpe_excess": 0.8102086955736733, "max_drawdown": -0.2713170030935492, "total_return": 2.388481301666218, "turnover": 0.10010892804789971, "n_trades": 1}
BENCHMARK OOS: {"cagr": 0.17233144034579295, "ann_vol": 0.1977454090586149, "sharpe": 0.9034023094109241, "sharpe_excess": 0.7754211692343783, "max_drawdown": -0.3369981365621444, "total_return": 2.03568600205611, "turnover": 0.0, "n_trades": 0}
MODEL DIAGNOSTICS: {"withdrawals": 204, "spending_floor_misses": 0, "max_shadow_shortfall_bil": 3.6966156764393956, "min_cash": 0.0, "mean_equity_weight": 0.9557888666073862}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1032_ optimal_consumption_under_relaxed_benchm", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.12173859303219503, "ann_vol": 0.14651982588513113, "sharpe": 0.8576428064447381, "sharpe_excess": 0.8414694708405867, "max_drawdown": -0.1933894782717719, "total_return": 2.148652175084544, "turnover": 0.37833354884210674, "n_trades": 127}, "oos": {"cagr": 0.12909653868487858, "ann_vol": 0.18498008875701522, "sharpe": 0.7494281210487249, "sharpe_excess": 0.6126445055009855, "max_drawdown": -0.3369988494795837, "total_return": 1.3349658389852208, "turnover": 1.9367965734050459, "n_trades": 97}, "full": {"cagr": 0.1247612965284921, "ann_vol": 0.16342938617818606, "sharpe": 0.8015641457122866, "sharpe_excess": 0.7293830685101291, "max_drawdown": -0.3369988494795836, "total_return": 6.351995267668914, "turnover": 1.0197963466042144, "n_trades": 224}, "benchmark": {"cagr": 0.14724513031882114, "ann_vol": 0.1789858565713259, "sharpe": 0.8573304777416642, "sharpe_excess": 0.7911750078991681, "max_drawdown": -0.3369981365621445, "total_return": 9.286365255696985, "turnover": 0.05890413072229086, "n_trades": 1}}
```
