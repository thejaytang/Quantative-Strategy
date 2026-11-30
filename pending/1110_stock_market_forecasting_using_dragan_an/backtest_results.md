# backtest_results — 1110_stock_market_forecasting_using_dragan_an

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C570；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1110_stock_market_forecasting_using_dragan_an && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:19:22 CET；耗时：20s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1110_stock_market_forecasting_using_dragan_an/logs/run_20261129_151922.log
- 日志 sha256：0d5434a7330017d53e21858b87289fc19758c552790c34385c8e65c751c2d602
- 全样本 n_trades：394
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:13:17+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, distributions reinvested forward at the ex-date open
ROBUSTNESS (IS ONLY)
DEFAULT | {"cagr": 0.4613258414806176, "ann_vol": 0.3561650543579743, "sharpe": 1.2450871298247672, "sharpe_excess": 1.2223758571992245, "max_drawdown": -0.4566797409155663, "total_return": 8.72363453152111, "turnover": 13.50085818421074, "n_trades": 222}
WINDOW 2 | {"cagr": 0.6172555705946516, "ann_vol": 0.3571270213830209, "sharpe": 1.5261148141880325, "sharpe_excess": 1.5031902727596194, "max_drawdown": -0.45989127026174226, "total_return": 16.858437066393257, "turnover": 13.611092769491192, "n_trades": 223}
WINDOW 4 | {"cagr": 0.5816896618985157, "ann_vol": 0.34496551735801406, "sharpe": 1.503302784750956, "sharpe_excess": 1.47973902282886, "max_drawdown": -0.4549741251770899, "total_return": 14.629226765067026, "turnover": 13.40801213319317, "n_trades": 222}
FRICTION 2x | {"cagr": 0.44171702061153795, "ann_vol": 0.3562239071725111, "sharpe": 1.2069764729298154, "sharpe_excess": 1.1842748661085534, "max_drawdown": -0.4571213127057461, "total_return": 7.967051783708133, "turnover": 13.487023409710073, "n_trades": 222}
LOOKAHEAD_SELF_CHECK: month-end close signals fill at a later open; sizing and fees use that open.
LOOKAHEAD_SELF_CHECK: close and volume features use completed bars. Ex-date events enter on their dates. BIL enters metrics only.
LOOKAHEAD_SELF_CHECK: Yahoo bars and distributions are split-consistent; reinvestment is forward from ex-date opens.
LOOKAHEAD_SELF_CHECK: mature labels and fit-local scaling; OOS fit freezes at the IS cutoff; isolated IS matches the official prefix.
已回测 | 2015-01-02 to 2025-12-31
IS strategy | {"cagr": 0.4613258414806176, "ann_vol": 0.3561650543579743, "sharpe": 1.2450871298247672, "sharpe_excess": 1.2223758571992245, "max_drawdown": -0.4566797409155663, "total_return": 8.72363453152111, "turnover": 13.50085818421074, "n_trades": 222}
IS benchmark | {"cagr": 0.12571863367903946, "ann_vol": 0.1833711949300628, "sharpe": 0.7381604666000076, "sharpe_excess": 0.6942237969827073, "max_drawdown": -0.3372273754869104, "total_return": 1.0341128465919227, "turnover": 0.1666103169252672, "n_trades": 1}
OOS strategy | {"cagr": 0.3014084636927401, "ann_vol": 0.4351443470489564, "sharpe": 0.8225983757023216, "sharpe_excess": 0.752300026474658, "max_drawdown": -0.5627557924749161, "total_return": 2.7136247926907604, "turnover": 10.939812799453705, "n_trades": 172}
OOS benchmark | {"cagr": 0.1440071482391192, "ann_vol": 0.17115851724596556, "sharpe": 0.8715827010666359, "sharpe_excess": 0.6925012240201109, "max_drawdown": -0.24492340105042776, "total_return": 0.9542692126189289, "turnover": 0.0, "n_trades": 0}
FULL strategy | {"cagr": 0.3864671568801168, "ann_vol": 0.3939021649855923, "sharpe": 1.0273102762808846, "sharpe_excess": 0.980875716013646, "max_drawdown": -0.5627557924749156, "total_return": 35.10993027132079, "turnover": 12.338850968784104, "n_trades": 394}
FULL benchmark | {"cagr": 0.13398005152806403, "ann_vol": 0.17790268063292852, "sharpe": 0.7961008827892826, "sharpe_excess": 0.6931912257450392, "max_drawdown": -0.3372273754869104, "total_return": 2.975204111087221, "turnover": 0.09101525266597206, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1110_ stock_market_forecasting_using_dragan_an", "data_range": "2015-01-02 to 2025-12-31", "is": {"cagr": 0.4613258414806176, "ann_vol": 0.3561650543579743, "sharpe": 1.2450871298247672, "sharpe_excess": 1.2223758571992245, "max_drawdown": -0.4566797409155663, "total_return": 8.72363453152111, "turnover": 13.50085818421074, "n_trades": 222}, "oos": {"cagr": 0.3014084636927401, "ann_vol": 0.4351443470489564, "sharpe": 0.8225983757023216, "sharpe_excess": 0.752300026474658, "max_drawdown": -0.5627557924749161, "total_return": 2.7136247926907604, "turnover": 10.939812799453705, "n_trades": 172}, "full": {"cagr": 0.3864671568801168, "ann_vol": 0.3939021649855923, "sharpe": 1.0273102762808846, "sharpe_excess": 0.980875716013646, "max_drawdown": -0.5627557924749156, "total_return": 35.10993027132079, "turnover": 12.338850968784104, "n_trades": 394}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.12571863367903946, "ann_vol": 0.1833711949300628, "sharpe": 0.7381604666000076, "sharpe_excess": 0.6942237969827073, "max_drawdown": -0.3372273754869104, "total_return": 1.0341128465919227, "turnover": 0.1666103169252672, "n_trades": 1}, "oos": {"cagr": 0.1440071482391192, "ann_vol": 0.17115851724596556, "sharpe": 0.8715827010666359, "sharpe_excess": 0.6925012240201109, "max_drawdown": -0.24492340105042776, "total_return": 0.9542692126189289, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13398005152806403, "ann_vol": 0.17790268063292852, "sharpe": 0.7961008827892826, "sharpe_excess": 0.6931912257450392, "max_drawdown": -0.3372273754869104, "total_return": 2.975204111087221, "turnover": 0.09101525266597206, "n_trades": 1}}}
```
