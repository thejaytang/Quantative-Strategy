# backtest_results — 620_dynamic_causal_portfolio_choice_hedging

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C211；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/620_dynamic_causal_portfolio_choice_hedging && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:29:09 CET；耗时：12s；退出码：0
- 日志路径：/workspace/investment-system/strategies/620_dynamic_causal_portfolio_choice_hedging/logs/run_20261127_182909.log
- 日志 sha256：1bedcc16fd5eb0a1716bf02216a27cb4ad5705c39953e41147b01c60b70f6bd5
- 全样本 n_trades：1338
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:22:41+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and dividend-adjusted total-return OHLC
ROBUSTNESS (IS ONLY)
beta_window_210: {"cagr": 0.060010302141238814, "ann_vol": 0.07585505611252366, "sharpe": 0.80631092606167, "sharpe_excess": 0.7992714760041262, "max_drawdown": -0.12647968340176008, "total_return": 0.5928665002720637, "turnover": 0.8753997356443581, "n_trades": 670}
beta_window_294: {"cagr": 0.06035973682199036, "ann_vol": 0.07590801610718537, "sharpe": 0.8101448453054906, "sharpe_excess": 0.8029956775445363, "max_drawdown": -0.14138892113592194, "total_return": 0.597065818649908, "turnover": 0.711363896082675, "n_trades": 671}
hedge_strength_0.5: {"cagr": 0.06004628299751302, "ann_vol": 0.07595804138658874, "sharpe": 0.8057667240144267, "sharpe_excess": 0.7986477737203928, "max_drawdown": -0.1316421915117123, "total_return": 0.5932984523121945, "turnover": 0.7263812199785525, "n_trades": 670}
hedge_strength_1.5: {"cagr": 0.060072221632026856, "ann_vol": 0.07592508769717081, "sharpe": 0.8064057585328068, "sharpe_excess": 0.7992876865201531, "max_drawdown": -0.13160007630519588, "total_return": 0.5936099105210932, "turnover": 0.8305837724975255, "n_trades": 670}
static_only: {"cagr": 0.06001099670970156, "ann_vol": 0.07597633312619166, "sharpe": 0.8051528240954565, "sharpe_excess": 0.7980337302116058, "max_drawdown": -0.13167369215748093, "total_return": 0.5928748376325748, "turnover": 0.6994107679462664, "n_trades": 670}
double_cost_and_slippage: {"cagr": 0.05940799062851343, "ann_vol": 0.07593932337400447, "sharpe": 0.7980132049776912, "sharpe_excess": 0.7909084770758491, "max_drawdown": -0.1321771576838866, "total_return": 0.5856509147074003, "turnover": 0.7728961650769526, "n_trades": 670}
IS STRATEGY: {"cagr": 0.06006389192101702, "ann_vol": 0.07594094697400822, "sharpe": 0.8061497556499249, "sharpe_excess": 0.7990311364234369, "max_drawdown": -0.1316192900578642, "total_return": 0.593509885693279, "turnover": 0.7734474616742153, "n_trades": 670}
IS EQUAL-WEIGHT BENCHMARK: {"cagr": 0.06243917311094083, "ann_vol": 0.10814934127162469, "sharpe": 0.6141850897540062, "sharpe_excess": 0.6088931329824345, "max_drawdown": -0.17789399968423714, "total_return": 0.622256255526513, "turnover": 0.45014557096678204, "n_trades": 672}
OOS STRATEGY: {"cagr": 0.060070268236348756, "ann_vol": 0.10027247866322266, "sharpe": 0.6320761298495, "sharpe_excess": 0.3898049506008207, "max_drawdown": -0.2299580855475477, "total_return": 0.5928488289556899, "turnover": 0.9657352530248543, "n_trades": 668}
OOS EQUAL-WEIGHT BENCHMARK: {"cagr": 0.07800373323944965, "ann_vol": 0.12128108403171746, "sharpe": 0.6803018079598433, "sharpe_excess": 0.4799375709932538, "max_drawdown": -0.23661835720594515, "total_return": 0.8210207371029594, "turnover": 0.3186038504753049, "n_trades": 672}
FULL STRATEGY: {"cagr": 0.060067078489316916, "ann_vol": 0.08892564974087439, "sharpe": 0.7005770712005329, "sharpe_excess": 0.5611079015412576, "max_drawdown": -0.22995808554754948, "total_return": 1.5382203553558376, "turnover": 0.8695435721131156, "n_trades": 1338}
FULL EQUAL-WEIGHT BENCHMARK: {"cagr": 0.07018928988597795, "ann_vol": 0.11488653831397899, "sharpe": 0.6481327653777111, "sharpe_excess": 0.5399928303739836, "max_drawdown": -0.23661835720594537, "total_return": 1.9541622822087978, "turnover": 0.3844074000154002, "n_trades": 1344}
LOOK_AHEAD_CHECK: past-only rolling fits, lagged public market closes, next-session open sizing, split/dividend-adjusted price ratios, and IS-only variants
PARAM_COMBOS_TRIED: 7
STATUS: 已回测 · 待审
RESULTS_JSON: {"strategy": "620_dynamic_causal_portfolio_choice_hedging", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.06006389192101702, "ann_vol": 0.07594094697400822, "sharpe": 0.8061497556499249, "sharpe_excess": 0.7990311364234369, "max_drawdown": -0.1316192900578642, "total_return": 0.593509885693279, "turnover": 0.7734474616742153, "n_trades": 670}, "oos": {"cagr": 0.060070268236348756, "ann_vol": 0.10027247866322266, "sharpe": 0.6320761298495, "sharpe_excess": 0.3898049506008207, "max_drawdown": -0.2299580855475477, "total_return": 0.5928488289556899, "turnover": 0.9657352530248543, "n_trades": 668}, "full": {"cagr": 0.060067078489316916, "ann_vol": 0.08892564974087439, "sharpe": 0.7005770712005329, "sharpe_excess": 0.5611079015412576, "max_drawdown": -0.22995808554754948, "total_return": 1.5382203553558376, "turnover": 0.8695435721131156, "n_trades": 1338}, "benchmark": {"cagr": 0.07018928988597795, "ann_vol": 0.11488653831397899, "sharpe": 0.6481327653777111, "sharpe_excess": 0.5399928303739836, "max_drawdown": -0.23661835720594537, "total_return": 1.9541622822087978, "turnover": 0.3844074000154002, "n_trades": 1344}}
```
