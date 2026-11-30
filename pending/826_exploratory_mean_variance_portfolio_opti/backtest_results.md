# backtest_results — 826_exploratory_mean_variance_portfolio_opti

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C408；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/826_exploratory_mean_variance_portfolio_opti && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 03:56:19 CET；耗时：42s；退出码：0
- 日志路径：/workspace/investment-system/strategies/826_exploratory_mean_variance_portfolio_opti/logs/run_20261128_035619.log
- 日志 sha256：1939b8a0caadad0eceb1f56effb5b04a9371a03247d70ce595f97db7101091b0
- 全样本 n_trades：816
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T02:53:35.945050+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized open/close, explicit ex-date cash distributions
ALLOCATION_ACTIONS: 246
ROBUSTNESS (IS ONLY)
LOOKBACK 210 (model fallbacks 0): {"cagr": 0.05674184780041003, "ann_vol": 0.07820286407697608, "sharpe": 0.744908068569155, "sharpe_excess": 0.7365430395913458, "max_drawdown": -0.12948961007084026, "total_return": 0.6422331380256925, "turnover": 2.442852028131733, "n_trades": 432}
LOOKBACK 294 (model fallbacks 0): {"cagr": 0.058012340863349054, "ann_vol": 0.07622651486013936, "sharpe": 0.7779820951995086, "sharpe_excess": 0.7693783069333509, "max_drawdown": -0.11935065069676998, "total_return": 0.6600648136862639, "turnover": 1.9049043036269182, "n_trades": 432}
TEMPERATURE 0.015: {"cagr": 0.06274434154367214, "ann_vol": 0.0796199923836627, "sharpe": 0.8042229089953212, "sharpe_excess": 0.7960069334612486, "max_drawdown": -0.12527633516062353, "total_return": 0.7280033618773933, "turnover": 2.3598439383722423, "n_trades": 432}
TEMPERATURE 0.025: {"cagr": 0.06267141163895107, "ann_vol": 0.07581550402687014, "sharpe": 0.8397615895804096, "sharpe_excess": 0.8309474564837709, "max_drawdown": -0.1165277471578795, "total_return": 0.7269378211322657, "turnover": 1.7878334667313531, "n_trades": 432}
NO REGIME: {"cagr": 0.06451681809950904, "ann_vol": 0.07498005952094525, "sharpe": 0.8714336679384558, "sharpe_excess": 0.8623639864769933, "max_drawdown": -0.12930555393662846, "total_return": 0.7540804174120512, "turnover": 1.4687243390276203, "n_trades": 432}
COST AND SLIPPAGE x3: {"cagr": 0.06043644349622368, "ann_vol": 0.07735432313276928, "sharpe": 0.7973619452376812, "sharpe_excess": 0.7888675600972133, "max_drawdown": -0.12235047480381078, "total_return": 0.6945657014107789, "turnover": 2.0342324536448078, "n_trades": 432}
PARAM_COMBOS_TRIED: 7
MODEL_FALLBACKS: IS=0/108 OOS=1/96
IS: {"cagr": 0.06260069585382744, "ann_vol": 0.07735994576854496, "sharpe": 0.8236696627330542, "sharpe_excess": 0.8151195062266385, "max_drawdown": -0.12069570352659431, "total_return": 0.7259051873936322, "turnover": 2.0366625455343783, "n_trades": 432}
BENCHMARK EQUAL WEIGHT IS: {"cagr": 0.07087143716046573, "ann_vol": 0.07184443219409893, "sharpe": 0.9891088858235577, "sharpe_excess": 0.9780944802606402, "max_drawdown": -0.10247614526189952, "total_return": 0.8504697885849477, "turnover": 0.4045321578895599, "n_trades": 432}
OOS: {"cagr": 0.09121832323459711, "ann_vol": 0.09370398089517816, "sharpe": 0.9786193022689555, "sharpe_excess": 0.7199574266868723, "max_drawdown": -0.22134988591918725, "total_return": 1.006970474840029, "turnover": 2.1214827556242595, "n_trades": 384}
BENCHMARK EQUAL WEIGHT OOS: {"cagr": 0.07582825274464255, "ann_vol": 0.08709116458866946, "sharpe": 0.8828965122165666, "sharpe_excess": 0.6042681761633948, "max_drawdown": -0.2184673211966871, "total_return": 0.7918998859869766, "turnover": 0.269748161996966, "n_trades": 384}
FULL: {"cagr": 0.0759648433771789, "ann_vol": 0.08543118385225161, "sharpe": 0.8998905383112239, "sharpe_excess": 0.7625107983645035, "max_drawdown": -0.22134988591918658, "total_return": 2.4638407534722946, "turnover": 2.076553434797884, "n_trades": 816}
BENCHMARK EQUAL WEIGHT FULL: {"cagr": 0.07319977313540371, "ann_vol": 0.07937128313350275, "sharpe": 0.929858416279596, "sharpe_excess": 0.781196383541869, "max_drawdown": -0.21846732119668677, "total_return": 2.31585660318775, "turnover": 0.3411433328802039, "n_trades": 816}
RESULTS_JSON: {"strategy": "826_ exploratory_mean_variance_portfolio_opti", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.06260069585382744, "ann_vol": 0.07735994576854496, "sharpe": 0.8236696627330542, "sharpe_excess": 0.8151195062266385, "max_drawdown": -0.12069570352659431, "total_return": 0.7259051873936322, "turnover": 2.0366625455343783, "n_trades": 432}, "oos": {"cagr": 0.09121832323459711, "ann_vol": 0.09370398089517816, "sharpe": 0.9786193022689555, "sharpe_excess": 0.7199574266868723, "max_drawdown": -0.22134988591918725, "total_return": 1.006970474840029, "turnover": 2.1214827556242595, "n_trades": 384}, "full": {"cagr": 0.0759648433771789, "ann_vol": 0.08543118385225161, "sharpe": 0.8998905383112239, "sharpe_excess": 0.7625107983645035, "max_drawdown": -0.22134988591918658, "total_return": 2.4638407534722946, "turnover": 2.076553434797884, "n_trades": 816}, "benchmark": {"name": "Monthly equal weight", "cagr": 0.07319977313540371, "ann_vol": 0.07937128313350275, "sharpe": 0.929858416279596, "sharpe_excess": 0.781196383541869, "max_drawdown": -0.21846732119668677, "total_return": 2.31585660318775, "turnover": 0.3411433328802039, "n_trades": 816, "is": {"cagr": 0.07087143716046573, "ann_vol": 0.07184443219409893, "sharpe": 0.9891088858235577, "sharpe_excess": 0.9780944802606402, "max_drawdown": -0.10247614526189952, "total_return": 0.8504697885849477, "turnover": 0.4045321578895599, "n_trades": 432}, "oos": {"cagr": 0.07582825274464255, "ann_vol": 0.08709116458866946, "sharpe": 0.8828965122165666, "sharpe_excess": 0.6042681761633948, "max_drawdown": -0.2184673211966871, "total_return": 0.7918998859869766, "turnover": 0.269748161996966, "n_trades": 384}, "full": {"cagr": 0.07319977313540371, "ann_vol": 0.07937128313350275, "sharpe": 0.929858416279596, "sharpe_excess": 0.781196383541869, "max_drawdown": -0.21846732119668677, "total_return": 2.31585660318775, "turnover": 0.3411433328802039, "n_trades": 816}}}
```
