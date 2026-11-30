# backtest_results — 909_optimal_two_parameter_portfolio_manageme

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C332；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/909_optimal_two_parameter_portfolio_manageme && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:46:07 CET；耗时：0s；退出码：0
- 日志路径：/workspace/investment-system/strategies/909_optimal_two_parameter_portfolio_manageme/logs/run_20261128_054607.log
- 日志 sha256：af26b6e710428e8c3920898ee0455e26fa923f4fa6f08d4205dc037dd7711dd6
- 全样本 n_trades：571
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:41:56+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; forward total-return factor from ex-date payouts and prior close
ROBUSTNESS (IS ONLY)
threshold=0.75 {"cagr": 0.022239389163142942, "ann_vol": 0.11004194375788434, "sharpe": 0.2550963515516879, "sharpe_excess": 0.23326223947023045, "max_drawdown": -0.2931118792758901, "total_return": 0.24558819625845407, "turnover": 49.95431129511911, "n_trades": 499}
threshold=1.25 {"cagr": 0.025874492295161033, "ann_vol": 0.10414275076724473, "sharpe": 0.29753326561331517, "sharpe_excess": 0.2741665712805217, "max_drawdown": -0.2416513684205721, "total_return": 0.29052438780932865, "turnover": 23.125115226308875, "n_trades": 231}
alpha=0.1 {"cagr": 0.03139207431842661, "ann_vol": 0.10988485232709651, "sharpe": 0.33636705220348506, "sharpe_excess": 0.3142953430959691, "max_drawdown": -0.19836698053279633, "total_return": 0.36152249668278524, "turnover": 33.136009281835086, "n_trades": 331}
alpha=0.2 {"cagr": 0.020496508923077972, "ann_vol": 0.11055877880362736, "sharpe": 0.23893262761428297, "sharpe_excess": 0.21705080663226772, "max_drawdown": -0.21348274898898667, "total_return": 0.224546744506801, "turnover": 30.53317682739827, "n_trades": 305}
costs_and_slippage_x2 {"cagr": -0.0015917426262439527, "ann_vol": 0.10890372760185306, "sharpe": 0.03998141154530859, "sharpe_excess": 0.018038279710117185, "max_drawdown": -0.23443591081587334, "total_return": -0.015779008274902084, "turnover": 35.72095355476681, "n_trades": 357}
unwhitened_trend {"cagr": 0.06522135626977232, "ann_vol": 0.1179494007303964, "sharpe": 0.5949593280890034, "sharpe_excess": 0.5741118259549649, "max_drawdown": -0.21681222937935363, "total_return": 0.8791571267608755, "turnover": 0.6006536433315725, "n_trades": 6}
PARAM_COMBOS_TRIED: 7
Strategy IS {"cagr": 0.03475397350396259, "ann_vol": 0.10857430683973206, "sharpe": 0.3691125636815456, "sharpe_excess": 0.34675243472755396, "max_drawdown": -0.1803297255153723, "total_return": 0.40648633907366993, "turnover": 35.7388417362719, "n_trades": 357}
Strategy OOS {"cagr": 0.025653072300028557, "ann_vol": 0.12870697626961702, "sharpe": 0.26133748963807735, "sharpe_excess": 0.06486389781125357, "max_drawdown": -0.2874189498060926, "total_return": 0.19351748568463156, "turnover": 30.625600119049103, "n_trades": 214}
Strategy FULL {"cagr": 0.03099830776991941, "ann_vol": 0.11726576585960038, "sharpe": 0.3191499556234461, "sharpe_excess": 0.21829219039795092, "max_drawdown": -0.28741894980609284, "total_return": 0.6786660390609811, "turnover": 33.6342333999033, "n_trades": 571}
SPY buy & hold IS {"cagr": 0.1299237991032418, "ann_vol": 0.1646285761006641, "sharpe": 0.8245494647044527, "sharpe_excess": 0.8090235615596666, "max_drawdown": -0.271317003093549, "total_return": 2.3857080871513334, "turnover": 0.10005889859860045, "n_trades": 1}
SPY buy & hold OOS {"cagr": 0.1722366022053501, "ann_vol": 0.1977576393991247, "sharpe": 0.9029496676711245, "sharpe_excess": 0.7749497860863019, "max_drawdown": -0.33717263923504404, "total_return": 2.0339712691843137, "turnover": 0.0, "n_trades": 0}
SPY buy & hold FULL {"cagr": 0.14715157520841782, "ann_vol": 0.1789910733432939, "sharpe": 0.8568551647370896, "sharpe_excess": 0.7903101987881241, "max_drawdown": -0.33717263923504404, "total_return": 9.272141062262113, "turnover": 0.05887469337560308, "n_trades": 1}
RESULTS_JSON: {"strategy": "909_optimal_two_parameter_portfolio_manageme", "data_range": "2009-01-02 to 2025-12-31", "is": {"cagr": 0.03475397350396259, "ann_vol": 0.10857430683973206, "sharpe": 0.3691125636815456, "sharpe_excess": 0.34675243472755396, "max_drawdown": -0.1803297255153723, "total_return": 0.40648633907366993, "turnover": 35.7388417362719, "n_trades": 357}, "oos": {"cagr": 0.025653072300028557, "ann_vol": 0.12870697626961702, "sharpe": 0.26133748963807735, "sharpe_excess": 0.06486389781125357, "max_drawdown": -0.2874189498060926, "total_return": 0.19351748568463156, "turnover": 30.625600119049103, "n_trades": 214}, "full": {"cagr": 0.03099830776991941, "ann_vol": 0.11726576585960038, "sharpe": 0.3191499556234461, "sharpe_excess": 0.21829219039795092, "max_drawdown": -0.28741894980609284, "total_return": 0.6786660390609811, "turnover": 33.6342333999033, "n_trades": 571}, "benchmark": {"name": "SPY buy & hold", "cagr": 0.14715157520841782, "ann_vol": 0.1789910733432939, "sharpe": 0.8568551647370896, "sharpe_excess": 0.7903101987881241, "max_drawdown": -0.33717263923504404, "total_return": 9.272141062262113, "turnover": 0.05887469337560308, "n_trades": 1, "is": {"cagr": 0.1299237991032418, "ann_vol": 0.1646285761006641, "sharpe": 0.8245494647044527, "sharpe_excess": 0.8090235615596666, "max_drawdown": -0.271317003093549, "total_return": 2.3857080871513334, "turnover": 0.10005889859860045, "n_trades": 1}, "oos": {"cagr": 0.1722366022053501, "ann_vol": 0.1977576393991247, "sharpe": 0.9029496676711245, "sharpe_excess": 0.7749497860863019, "max_drawdown": -0.33717263923504404, "total_return": 2.0339712691843137, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14715157520841782, "ann_vol": 0.1789910733432939, "sharpe": 0.8568551647370896, "sharpe_excess": 0.7903101987881241, "max_drawdown": -0.33717263923504404, "total_return": 9.272141062262113, "turnover": 0.05887469337560308, "n_trades": 1}}}
```
