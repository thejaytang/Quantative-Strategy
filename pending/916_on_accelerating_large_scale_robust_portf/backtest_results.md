# backtest_results — 916_on_accelerating_large_scale_robust_portf

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C341；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/916_on_accelerating_large_scale_robust_portf && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:08:12 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/916_on_accelerating_large_scale_robust_portf/logs/run_20261128_060812.log
- 日志 sha256：00c058d3099d7c3c9f54a1132dc3f26291f3efc37704eaa55d9dcf43ef5265ec
- 全样本 n_trades：152
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:56:38+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (auto_adjust=False); total return with reported ex-date cash distributions reinvested at the open
ROBUSTNESS (IS only)
{"case": "ambiguity=0.05", "is": {"cagr": 0.09428102775243641, "ann_vol": 0.1494228252274099, "sharpe": 0.6780641293466858, "sharpe_excess": 0.6501603540936862, "max_drawdown": -0.3152121507517488, "total_return": 1.4584852289102184, "turnover": 0.47550194493750236, "n_trades": 207}}
{"case": "ambiguity=0.15", "is": {"cagr": -0.009512231330951249, "ann_vol": 0.03652719260796393, "sharpe": -0.24330380264068757, "sharpe_excess": -0.3556057045653449, "max_drawdown": -0.13951024522360145, "total_return": -0.09101428966102687, "turnover": 0.09481230874305593, "n_trades": 8}}
{"case": "lookback_days=105", "is": {"cagr": -0.0011412907098210523, "ann_vol": 0.04224825751029469, "sharpe": -0.005893193983799146, "sharpe_excess": -0.10340825696273037, "max_drawdown": -0.13552669874921797, "total_return": -0.011336550208892238, "turnover": 0.3068368951033227, "n_trades": 32}}
{"case": "lookback_days=147", "is": {"cagr": -0.017711768006464568, "ann_vol": 0.04901979798393995, "sharpe": -0.33982330183261583, "sharpe_excess": -0.4240119320954742, "max_drawdown": -0.17440264565551034, "total_return": -0.1634101274716332, "turnover": 0.15301916425446088, "n_trades": 12}}
{"case": "higher_friction", "is": {"cagr": 0.0, "ann_vol": 0.0, "sharpe": null, "sharpe_excess": -1.594221470804022, "max_drawdown": 0.0, "total_return": 0.0, "turnover": 0.0, "n_trades": 0}}
PARAM_COMBOS_TRIED: 6
IS: {"cagr": -0.010709925625614347, "ann_vol": 0.08778273321840514, "sharpe": -0.07846765365099363, "sharpe_excess": -0.12542323832093938, "max_drawdown": -0.23686009100411332, "total_return": -0.10192884902626942, "turnover": 0.37152007610507554, "n_trades": 54}
OOS: {"cagr": 0.08503125934150013, "ann_vol": 0.13345845712843127, "sharpe": 0.6783847463915695, "sharpe_excess": 0.4822079304374407, "max_drawdown": -0.19836755055018152, "total_return": 0.6296371854866185, "turnover": 0.6983281961365235, "n_trades": 98}
FULL: {"cagr": 0.024137235265860646, "ann_vol": 0.10722940506673435, "sharpe": 0.27624690802268004, "sharpe_excess": 0.16072371046823328, "max_drawdown": -0.23686009100411332, "total_return": 0.4635301428395384, "turnover": 0.49399190637531, "n_trades": 152}
BENCHMARK: {"ticker": "SPY", "is": {"cagr": 0.13346895669460368, "ann_vol": 0.14690784727232847, "sharpe": 0.9266102609171122, "sharpe_excess": 0.8978649024343208, "max_drawdown": -0.19351847234803532, "total_return": 2.4932740467587036, "turnover": 0.10003893578897691, "n_trades": 1}, "oos": {"cagr": 0.15035271956882235, "ann_vol": 0.20744531436948352, "sharpe": 0.779359940527102, "sharpe_excess": 0.6531625108342735, "max_drawdown": -0.3372273754869105, "total_return": 1.3121742991252723, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13976694325800643, "ann_vol": 0.17208387250657037, "sharpe": 0.846683428509131, "sharpe_excess": 0.7743950350546026, "max_drawdown": -0.3372273754869105, "total_return": 7.077058470716837, "turnover": 0.06254919543863466, "n_trades": 1}}
已回测 · pending review
RESULTS_JSON: {"strategy": "916_ on_accelerating_large_scale_robust_portf", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": -0.010709925625614347, "ann_vol": 0.08778273321840514, "sharpe": -0.07846765365099363, "sharpe_excess": -0.12542323832093938, "max_drawdown": -0.23686009100411332, "total_return": -0.10192884902626942, "turnover": 0.37152007610507554, "n_trades": 54}, "oos": {"cagr": 0.08503125934150013, "ann_vol": 0.13345845712843127, "sharpe": 0.6783847463915695, "sharpe_excess": 0.4822079304374407, "max_drawdown": -0.19836755055018152, "total_return": 0.6296371854866185, "turnover": 0.6983281961365235, "n_trades": 98}, "full": {"cagr": 0.024137235265860646, "ann_vol": 0.10722940506673435, "sharpe": 0.27624690802268004, "sharpe_excess": 0.16072371046823328, "max_drawdown": -0.23686009100411332, "total_return": 0.4635301428395384, "turnover": 0.49399190637531, "n_trades": 152}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.13346895669460368, "ann_vol": 0.14690784727232847, "sharpe": 0.9266102609171122, "sharpe_excess": 0.8978649024343208, "max_drawdown": -0.19351847234803532, "total_return": 2.4932740467587036, "turnover": 0.10003893578897691, "n_trades": 1}, "oos": {"cagr": 0.15035271956882235, "ann_vol": 0.20744531436948352, "sharpe": 0.779359940527102, "sharpe_excess": 0.6531625108342735, "max_drawdown": -0.3372273754869105, "total_return": 1.3121742991252723, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13976694325800643, "ann_vol": 0.17208387250657037, "sharpe": 0.846683428509131, "sharpe_excess": 0.7743950350546026, "max_drawdown": -0.3372273754869105, "total_return": 7.077058470716837, "turnover": 0.06254919543863466, "n_trades": 1}}}
```
