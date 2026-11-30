# backtest_results — 593_deeparies_adaptive_rebalancing_interval

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C194；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/593_deeparies_adaptive_rebalancing_interval && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:27:56 CET；耗时：14s；退出码：0
- 日志路径：/workspace/investment-system/strategies/593_deeparies_adaptive_rebalancing_interval/logs/run_20261127_182756.log
- 日志 sha256：d16acb84ab395392a6054ee23260e7f88e3c6b3d467262b93230340d7e55c958
- 全样本 n_trades：4770
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:22:40.941323+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; ex-date distributions reinvested at open
ROBUSTNESS (IS only)
  Default: {"cagr": 0.06374646156473585, "ann_vol": 0.05869999726697874, "sharpe": 1.0822283903367909, "sharpe_excess": 1.0709373337366395, "max_drawdown": -0.08952549066137971, "total_return": 0.6382701797179435, "turnover": 1.6538794652335556, "n_trades": 2034}
  volatility_ratios=[1.0, 1.3]: {"cagr": 0.06352548909644562, "ann_vol": 0.058614930184761986, "sharpe": 1.0801696014088806, "sharpe_excess": 1.0688528759511953, "max_drawdown": -0.09076146537811913, "total_return": 0.635553655410886, "turnover": 1.7908889810637185, "n_trades": 2610}
  volatility_ratios=[1.2, 1.5]: {"cagr": 0.06416569900671365, "ann_vol": 0.05865378093871068, "sharpe": 1.0897539092302766, "sharpe_excess": 1.0784158854653274, "max_drawdown": -0.08861353678560568, "total_return": 0.6434349237150705, "turnover": 1.5584391842644063, "n_trades": 1758}
  weight_drifts=[0.02, 0.05]: {"cagr": 0.0640175964887677, "ann_vol": 0.05860973746504167, "sharpe": 1.0881539549338393, "sharpe_excess": 1.076845512653053, "max_drawdown": -0.0893856600520363, "total_return": 0.6416087682285967, "turnover": 1.7877814507244878, "n_trades": 2322}
  weight_drifts=[0.04, 0.07]: {"cagr": 0.06518841707235845, "ann_vol": 0.058556042807031285, "sharpe": 1.1078852246856763, "sharpe_excess": 1.096519592331154, "max_drawdown": -0.08886454668688848, "total_return": 0.6560939735299725, "turnover": 1.5688855310244065, "n_trades": 1938}
  cost_and_slippage_x2: {"cagr": 0.06234090835729833, "ann_vol": 0.05870221543192106, "sharpe": 1.0596606691553512, "sharpe_excess": 1.048412238687849, "max_drawdown": -0.09050344522971843, "total_return": 0.6210580921485853, "turnover": 1.6527733905063404, "n_trades": 2034}
REBALANCE_GAPS: {1: 420, 2: 13, 3: 11, 4: 6, 5: 130, 6: 21, 7: 17, 8: 19, 9: 9, 10: 12, 11: 11, 12: 11, 13: 10, 14: 10, 15: 13, 16: 9, 17: 8, 18: 6, 19: 8, 20: 50}
LOOK_AHEAD_CHECK: close signals, 1-session lag to opening fills with opening values; market data only; split continuity checked; exact IS-prefix replay passed
PARAM_COMBOS_TRIED: 7
BENCHMARK: Fixed 20-session equal risk contribution
IS: {"cagr": 0.06374646156473585, "ann_vol": 0.05869999726697874, "sharpe": 1.0822283903367909, "sharpe_excess": 1.0709373337366395, "max_drawdown": -0.08952549066137971, "total_return": 0.6382701797179435, "turnover": 1.6538794652335556, "n_trades": 2034}
BENCHMARK IS: {"cagr": 0.06586179143899296, "ann_vol": 0.05902942949237536, "sharpe": 1.1101782010209282, "sharpe_excess": 1.0988032309668523, "max_drawdown": -0.08838661064419029, "total_return": 0.6644753969618071, "turnover": 1.1948340919742388, "n_trades": 606}
OOS: {"cagr": 0.06064093715424712, "ann_vol": 0.0811313090778917, "sharpe": 0.7662907018911279, "sharpe_excess": 0.4671745605480411, "max_drawdown": -0.20708793087608024, "total_return": 0.5997045276903881, "turnover": 1.850086238679111, "n_trades": 2736}
BENCHMARK OOS: {"cagr": 0.056809741044604456, "ann_vol": 0.08229906815477377, "sharpe": 0.7126093671337304, "sharpe_excess": 0.4177591598712174, "max_drawdown": -0.21117792050322115, "total_return": 0.5541693302736377, "turnover": 1.1416303534817687, "n_trades": 606}
FULL: {"cagr": 0.06219333616090661, "ann_vol": 0.07079523518168443, "sharpe": 0.8877549829683613, "sharpe_excess": 0.712197460425851, "max_drawdown": -0.20708793087608224, "total_return": 1.6207482240749012, "turnover": 1.7519340928178029, "n_trades": 4770}
BENCHMARK FULL: {"cagr": 0.06132836517956797, "ann_vol": 0.071601395239673, "sharpe": 0.8671876770928874, "sharpe_excess": 0.6936289981761147, "max_drawdown": -0.21117792050322093, "total_return": 1.58687661295306, "turnover": 1.1682454443329966, "n_trades": 1212}
RESULTS_JSON: {"strategy": "593_deeparies_adaptive_rebalancing_interval", "data_range": "2010-01-04 to 2025-12-31", "is": {"cagr": 0.06374646156473585, "ann_vol": 0.05869999726697874, "sharpe": 1.0822283903367909, "sharpe_excess": 1.0709373337366395, "max_drawdown": -0.08952549066137971, "total_return": 0.6382701797179435, "turnover": 1.6538794652335556, "n_trades": 2034}, "oos": {"cagr": 0.06064093715424712, "ann_vol": 0.0811313090778917, "sharpe": 0.7662907018911279, "sharpe_excess": 0.4671745605480411, "max_drawdown": -0.20708793087608024, "total_return": 0.5997045276903881, "turnover": 1.850086238679111, "n_trades": 2736}, "full": {"cagr": 0.06219333616090661, "ann_vol": 0.07079523518168443, "sharpe": 0.8877549829683613, "sharpe_excess": 0.712197460425851, "max_drawdown": -0.20708793087608224, "total_return": 1.6207482240749012, "turnover": 1.7519340928178029, "n_trades": 4770}, "benchmark": {"name": "Fixed 20-session equal risk contribution", "is": {"cagr": 0.06586179143899296, "ann_vol": 0.05902942949237536, "sharpe": 1.1101782010209282, "sharpe_excess": 1.0988032309668523, "max_drawdown": -0.08838661064419029, "total_return": 0.6644753969618071, "turnover": 1.1948340919742388, "n_trades": 606}, "oos": {"cagr": 0.056809741044604456, "ann_vol": 0.08229906815477377, "sharpe": 0.7126093671337304, "sharpe_excess": 0.4177591598712174, "max_drawdown": -0.21117792050322115, "total_return": 0.5541693302736377, "turnover": 1.1416303534817687, "n_trades": 606}, "full": {"cagr": 0.06132836517956797, "ann_vol": 0.071601395239673, "sharpe": 0.8671876770928874, "sharpe_excess": 0.6936289981761147, "max_drawdown": -0.21117792050322093, "total_return": 1.58687661295306, "turnover": 1.1682454443329966, "n_trades": 1212}}}
```
