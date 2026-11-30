# backtest_results — 872_simple_portfolios_that_deliver_consisten

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C119；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/872_simple_portfolios_that_deliver_consisten && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:12:20 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/872_simple_portfolios_that_deliver_consisten/logs/run_20261128_051220.log
- 日志 sha256：b79463cc5d3314996b6fe32f58751f2d6c1efebf42f2e192fec3e870fd513d0f
- 全样本 n_trades：715
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:04:58+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close, auto_adjust=False; explicit ex-date distributions, delayed cash receipt
IS: {"cagr": 0.06109200936101211, "ann_vol": 0.05298464940635657, "sharpe": 1.145874659259459, "sharpe_excess": 0.8761939562693523, "max_drawdown": -0.1627826960950619, "total_return": 0.8081058724562582, "turnover": 0.3302791564416556, "n_trades": 355}
OOS: {"cagr": 0.05094213121698132, "ann_vol": 0.06003911030677861, "sharpe": 0.8577536767272643, "sharpe_excess": 0.5588239511679384, "max_drawdown": -0.1635431260107003, "total_return": 0.6422735846996772, "turnover": 0.27810411795192874, "n_trades": 360}
FULL: {"cagr": 0.056005884139739504, "ann_vol": 0.05661626819476179, "sharpe": 0.9910081429898603, "sharpe_excess": 0.7063085575649409, "max_drawdown": -0.16354312601069976, "total_return": 1.9694045126753141, "turnover": 0.3041968204909001, "n_trades": 715}
BENCHMARK: {"cagr": 0.07556891064450721, "ann_vol": 0.11393409725765113, "sharpe": 0.6964671234116897, "sharpe_excess": 0.5550417016150495, "max_drawdown": -0.3559688750741109, "total_return": 3.284360125767889, "turnover": 0.12459689310699207, "n_trades": 480}
ROBUSTNESS (IS ONLY)
vol_halflife=32: {"cagr": 0.06133459112856787, "ann_vol": 0.05284143004473698, "sharpe": 1.1531673630650172, "sharpe_excess": 0.882739727274693, "max_drawdown": -0.16291373357963745, "total_return": 0.8122388008748032, "turnover": 0.37191710951132095, "n_trades": 355}
vol_halflife=52: {"cagr": 0.061062471421986286, "ann_vol": 0.05321208370223844, "sharpe": 1.1406779065000283, "sharpe_excess": 0.8721596838006823, "max_drawdown": -0.16277237582750836, "total_return": 0.807603206646418, "turnover": 0.3029551887221752, "n_trades": 355}
corr_halflife=105: {"cagr": 0.06081586616076051, "ann_vol": 0.05296762383599541, "sharpe": 1.141309154680755, "sharpe_excess": 0.8715426013219717, "max_drawdown": -0.16335903143774355, "total_return": 0.8034114738125628, "turnover": 0.3334477199404204, "n_trades": 355}
corr_halflife=147: {"cagr": 0.061313128474946854, "ann_vol": 0.05298338438662132, "sharpe": 1.1498358589956528, "sharpe_excess": 0.8801476251045595, "max_drawdown": -0.16234313049234028, "total_return": 0.8118727935906636, "turnover": 0.328248224399677, "n_trades": 355}
cost_and_slippage_x2: {"cagr": 0.06091710649964566, "ann_vol": 0.052985728295737756, "sharpe": 1.1427405402649953, "sharpe_excess": 0.8730653749191442, "max_drawdown": -0.1628304346236088, "total_return": 0.805131271501502, "turnover": 0.3302556539138016, "n_trades": 355}
PARAM_COMBOS_TRIED: 6
已回测
RESULTS_JSON: {"strategy": "872_simple_portfolios_that_deliver_consisten", "data_range": ["2005-01-03", "2024-12-31"], "is": {"cagr": 0.06109200936101211, "ann_vol": 0.05298464940635657, "sharpe": 1.145874659259459, "sharpe_excess": 0.8761939562693523, "max_drawdown": -0.1627826960950619, "total_return": 0.8081058724562582, "turnover": 0.3302791564416556, "n_trades": 355}, "oos": {"cagr": 0.05094213121698132, "ann_vol": 0.06003911030677861, "sharpe": 0.8577536767272643, "sharpe_excess": 0.5588239511679384, "max_drawdown": -0.1635431260107003, "total_return": 0.6422735846996772, "turnover": 0.27810411795192874, "n_trades": 360}, "full": {"cagr": 0.056005884139739504, "ann_vol": 0.05661626819476179, "sharpe": 0.9910081429898603, "sharpe_excess": 0.7063085575649409, "max_drawdown": -0.16354312601069976, "total_return": 1.9694045126753141, "turnover": 0.3041968204909001, "n_trades": 715}, "benchmark": {"cagr": 0.07556891064450721, "ann_vol": 0.11393409725765113, "sharpe": 0.6964671234116897, "sharpe_excess": 0.5550417016150495, "max_drawdown": -0.3559688750741109, "total_return": 3.284360125767889, "turnover": 0.12459689310699207, "n_trades": 480}}
```
