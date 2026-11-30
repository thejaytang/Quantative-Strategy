# backtest_results — 997_application_of_black_litterman_bayesian

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C413；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/997_application_of_black_litterman_bayesian && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 20:44:09 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/997_application_of_black_litterman_bayesian/logs/run_20261128_204409.log
- 日志 sha256：5c0048d2a77176929726dbed8525da61f59cca27e3866f1e78d08523c912914b
- 全样本 n_trades：964
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T19:05:26+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close (auto_adjust=False); cash distributions credited/debited on ex-date
ROBUSTNESS (IS only, official parameters fixed)
IS official parameters: {"cagr": 0.07141791388569474, "ann_vol": 0.19227721866724728, "sharpe": 0.4548269188318315, "sharpe_excess": 0.4337578106542743, "max_drawdown": -0.5050574015714668, "total_return": 1.1339846143466707, "turnover": 17.892160338853397, "n_trades": 592}
entry_score_1.1: {"cagr": 0.07052216698357361, "ann_vol": 0.1919605325259182, "sharpe": 0.45089873075854503, "sharpe_excess": 0.4298105720209423, "max_drawdown": -0.49938080420443987, "total_return": 1.1144624666660792, "turnover": 21.603649173275407, "n_trades": 669}
entry_score_1.5: {"cagr": 0.07246800029433254, "ann_vol": 0.19335021704080876, "sharpe": 0.4584455673076618, "sharpe_excess": 0.43748347577677765, "max_drawdown": -0.500327781853551, "total_return": 1.1570790086649758, "turnover": 12.397615863016297, "n_trades": 472}
pair_window_75: {"cagr": 0.07215698609161292, "ann_vol": 0.1887608623473146, "sharpe": 0.46346477179379064, "sharpe_excess": 0.44206057630222384, "max_drawdown": -0.4769574741779298, "total_return": 1.1502153533847177, "turnover": 31.704631311912095, "n_trades": 955}
double_execution_cost: {"cagr": 0.07019902472047779, "ann_vol": 0.19228269523816757, "sharpe": 0.44889851257503166, "sharpe_excess": 0.42786186600324017, "max_drawdown": -0.5066551152128222, "total_return": 1.1074597605162229, "turnover": 17.90110299717049, "n_trades": 601}
LOOK_AHEAD_PREFIX_CHECK: identical IS weights and fills with OOS removed
PARAM_COMBOS_TRIED: 5
PAIR_LEG_FILLS: {"is": 236, "oos": 156, "full": 392}
is: {"cagr": 0.07141791388569474, "ann_vol": 0.19227721866724728, "sharpe": 0.4548269188318315, "sharpe_excess": 0.4337578106542743, "max_drawdown": -0.5050574015714668, "total_return": 1.1339846143466707, "turnover": 17.892160338853397, "n_trades": 592}
SPY is: {"cagr": 0.07277575390898816, "ann_vol": 0.20058678711215766, "sharpe": 0.45045996390657705, "sharpe_excess": 0.4303022919119531, "max_drawdown": -0.5191632505697792, "total_return": 1.1638903047071625, "turnover": 1.2262775623742583, "n_trades": 45}
oos: {"cagr": 0.1680365267097741, "ann_vol": 0.18826902401596907, "sharpe": 0.9195211820091339, "sharpe_excess": 0.7850887498209385, "max_drawdown": -0.321818836491942, "total_return": 1.9588587444721872, "turnover": 8.687401970925318, "n_trades": 372}
SPY oos: {"cagr": 0.17233297442023066, "ann_vol": 0.19774146893350433, "sharpe": 0.9034230140400658, "sharpe_excess": 0.7754392555752606, "max_drawdown": -0.33699015195380044, "total_return": 2.0357137459041117, "turnover": 0.1064634464809057, "n_trades": 28}
full: {"cagr": 0.10797686779321025, "ann_vol": 0.19072689123849312, "sharpe": 0.6330657300311034, "sharpe_excess": 0.5680985756656171, "max_drawdown": -0.5050574015714668, "total_return": 5.314159036728732, "turnover": 26.579562309778716, "n_trades": 964}
SPY full: {"cagr": 0.11041838348676891, "ann_vol": 0.19948243425328874, "sharpe": 0.6249451630058536, "sharpe_excess": 0.5628693655902435, "max_drawdown": -0.5191632505697792, "total_return": 5.568951542628132, "turnover": 1.3327410088551643, "n_trades": 73}
RESULTS_JSON: {"strategy": "997_application_of_black_litterman_bayesian", "data_range": ["2008-01-02", "2025-12-31"], "is": {"cagr": 0.07141791388569474, "ann_vol": 0.19227721866724728, "sharpe": 0.4548269188318315, "sharpe_excess": 0.4337578106542743, "max_drawdown": -0.5050574015714668, "total_return": 1.1339846143466707, "turnover": 17.892160338853397, "n_trades": 592}, "oos": {"cagr": 0.1680365267097741, "ann_vol": 0.18826902401596907, "sharpe": 0.9195211820091339, "sharpe_excess": 0.7850887498209385, "max_drawdown": -0.321818836491942, "total_return": 1.9588587444721872, "turnover": 8.687401970925318, "n_trades": 372}, "full": {"cagr": 0.10797686779321025, "ann_vol": 0.19072689123849312, "sharpe": 0.6330657300311034, "sharpe_excess": 0.5680985756656171, "max_drawdown": -0.5050574015714668, "total_return": 5.314159036728732, "turnover": 26.579562309778716, "n_trades": 964}, "benchmark": {"name": "SPY", "cagr": 0.11041838348676891, "ann_vol": 0.19948243425328874, "sharpe": 0.6249451630058536, "sharpe_excess": 0.5628693655902435, "max_drawdown": -0.5191632505697792, "total_return": 5.568951542628132, "turnover": 1.3327410088551643, "n_trades": 73}}
```
