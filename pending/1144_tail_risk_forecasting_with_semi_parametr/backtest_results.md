# backtest_results — 1144_tail_risk_forecasting_with_semi_parametr

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C604；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1144_tail_risk_forecasting_with_semi_parametr && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:48:27 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1144_tail_risk_forecasting_with_semi_parametr/logs/run_20261129_154827.log
- 日志 sha256：6b33e881d1dbea4330f622bdd413fe3cd4db6389f27265e88e1877f1a69549c4
- 全样本 n_trades：250
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:44:40+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with forward ex-date open reinvestment
ROBUSTNESS IS only
ROBUSTNESS IS tail_04: {"cagr": 0.0692728034103649, "ann_vol": 0.11065272034592567, "sharpe": 0.660774330429161, "sharpe_excess": 0.6546873836325351, "max_drawdown": -0.20152477012839654, "total_return": 0.5968839426859336, "turnover": 27.89478843068101, "n_trades": 195}
ROBUSTNESS IS tail_06: {"cagr": 0.09963914564672494, "ann_vol": 0.10944098853633259, "sharpe": 0.922792219494246, "sharpe_excess": 0.9162344280486328, "max_drawdown": -0.16778846422451532, "total_return": 0.9420493801142471, "turnover": 25.89208207769856, "n_trades": 181}
ROBUSTNESS IS threshold_75: {"cagr": 0.08559571151041312, "ann_vol": 0.10641312111590921, "sharpe": 0.8251656987621901, "sharpe_excess": 0.8185995626493298, "max_drawdown": -0.1729845067268987, "total_return": 0.775220125456026, "turnover": 27.322586615543162, "n_trades": 191}
ROBUSTNESS IS threshold_85: {"cagr": 0.09789700157301962, "ann_vol": 0.11509829635008534, "sharpe": 0.8692038786243836, "sharpe_excess": 0.8630045370560328, "max_drawdown": -0.19544335218220232, "total_return": 0.9206503812172118, "turnover": 21.028366649026903, "n_trades": 147}
ROBUSTNESS IS double_execution_costs: {"cagr": 0.0625919636965826, "ann_vol": 0.11193548413856926, "sharpe": 0.5984767785381864, "sharpe_excess": 0.5924609245312882, "max_drawdown": -0.25405714127562073, "total_return": 0.5284519914394763, "turnover": 23.02297274821383, "n_trades": 161}
STRATEGY IS: {"cagr": 0.07986771188378827, "ann_vol": 0.11180716512177401, "sharpe": 0.7433129121834464, "sharpe_excess": 0.7371520322110385, "max_drawdown": -0.22314865072908874, "total_return": 0.7107896847814745, "turnover": 23.03107300200935, "n_trades": 161}
BENCHMARK IS: {"cagr": 0.1353217959175308, "ann_vol": 0.14103475636534699, "sharpe": 0.9707734559523803, "sharpe_excess": 0.9656409854774415, "max_drawdown": -0.1861109083075162, "total_return": 1.4275973256667105, "turnover": 0.1430003964956672, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.10867947677408685, "ann_vol": 0.12457822063875182, "sharpe": 0.8909264818131133, "sharpe_excess": 0.8177971268560986, "max_drawdown": -0.19046407417403444, "total_return": 0.5882389059288147, "turnover": 19.840922762894053, "n_trades": 89}
BENCHMARK OOS: {"cagr": 0.10107032116410575, "ann_vol": 0.21370371391830947, "sharpe": 0.5581044993453332, "sharpe_excess": 0.5150073637352558, "max_drawdown": -0.3372273754869106, "total_return": 0.5399407930555407, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.09103908959788942, "ann_vol": 0.11694701180964386, "sharpe": 0.8038343441133279, "sharpe_excess": 0.7698092790795977, "max_drawdown": -0.22314865072908874, "total_return": 1.7171427372316135, "turnover": 21.78414468301928, "n_trades": 250}
BENCHMARK FULL: {"cagr": 0.12180893954452743, "ann_vol": 0.1730744552731539, "sharpe": 0.7512165766826151, "sharpe_excess": 0.7280311048115146, "max_drawdown": -0.33722737548691006, "total_return": 2.7383561509066845, "turnover": 0.0871060872462366, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
已回测 | 仅供研究 | 待审查
RESULTS_JSON: {"strategy": "1144_ tail_risk_forecasting_with_semi_parametr", "data_range": ["2011-01-03", "2022-06-28"], "is": {"cagr": 0.07986771188378827, "ann_vol": 0.11180716512177401, "sharpe": 0.7433129121834464, "sharpe_excess": 0.7371520322110385, "max_drawdown": -0.22314865072908874, "total_return": 0.7107896847814745, "turnover": 23.03107300200935, "n_trades": 161}, "oos": {"cagr": 0.10867947677408685, "ann_vol": 0.12457822063875182, "sharpe": 0.8909264818131133, "sharpe_excess": 0.8177971268560986, "max_drawdown": -0.19046407417403444, "total_return": 0.5882389059288147, "turnover": 19.840922762894053, "n_trades": 89}, "full": {"cagr": 0.09103908959788942, "ann_vol": 0.11694701180964386, "sharpe": 0.8038343441133279, "sharpe_excess": 0.7698092790795977, "max_drawdown": -0.22314865072908874, "total_return": 1.7171427372316135, "turnover": 21.78414468301928, "n_trades": 250}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.1353217959175308, "ann_vol": 0.14103475636534699, "sharpe": 0.9707734559523803, "sharpe_excess": 0.9656409854774415, "max_drawdown": -0.1861109083075162, "total_return": 1.4275973256667105, "turnover": 0.1430003964956672, "n_trades": 1}, "oos": {"cagr": 0.10107032116410575, "ann_vol": 0.21370371391830947, "sharpe": 0.5581044993453332, "sharpe_excess": 0.5150073637352558, "max_drawdown": -0.3372273754869106, "total_return": 0.5399407930555407, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.12180893954452743, "ann_vol": 0.1730744552731539, "sharpe": 0.7512165766826151, "sharpe_excess": 0.7280311048115146, "max_drawdown": -0.33722737548691006, "total_return": 2.7383561509066845, "turnover": 0.0871060872462366, "n_trades": 1}}}
```
