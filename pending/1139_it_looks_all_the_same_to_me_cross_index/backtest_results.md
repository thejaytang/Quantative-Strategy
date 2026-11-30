# backtest_results — 1139_it_looks_all_the_same_to_me_cross_index

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C599；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1139_it_looks_all_the_same_to_me_cross_index && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:40:56 CET；耗时：0s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1139_it_looks_all_the_same_to_me_cross_index/logs/run_20261129_154056.log
- 日志 sha256：a61d6fec95256e00daebccd7db0cd441ace80a1c89c8d7165db5604f31bf030c
- 全样本 n_trades：571
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:38:27+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC; distributions reinvested at ex-date open
IS: {"cagr": 0.08310212109594217, "ann_vol": 0.14628780110302164, "sharpe": 0.6191671740731142, "sharpe_excess": 0.6152890980169455, "max_drawdown": -0.1946974979323064, "total_return": 0.8920931771859226, "turnover": 1.790417542682764, "n_trades": 283}
OOS: {"cagr": 0.06659253185221292, "ann_vol": 0.1757505473697332, "sharpe": 0.4552272446293098, "sharpe_excess": 0.3169981948646481, "max_drawdown": -0.33440883283964684, "total_return": 0.6727567124571028, "turnover": 0.34590141933483903, "n_trades": 288}
FULL: {"cagr": 0.07481973046955925, "ann_vol": 0.16166459582577025, "sharpe": 0.5275994243585442, "sharpe_excess": 0.45074868494014647, "max_drawdown": -0.3344088328396476, "total_return": 2.165011562732008, "turnover": 1.06851845618856, "n_trades": 571}
BENCHMARK equal-weight targets, full: {"cagr": 0.08704036336202425, "ann_vol": 0.1717286402943368, "sharpe": 0.5722687177702956, "sharpe_excess": 0.4998159185480368, "max_drawdown": -0.33440883283964873, "total_return": 2.7912294525434347, "turnover": 0.2666868872459681, "n_trades": 576}
ROBUSTNESS (IS only, fixed alternatives)
lookback_25: {"cagr": 0.07639242208733665, "ann_vol": 0.14635277040065672, "sharpe": 0.5764894863047517, "sharpe_excess": 0.5726516494250771, "max_drawdown": -0.19469749793230906, "total_return": 0.8004640335768172, "turnover": 1.8748042637210214, "n_trades": 284}
lookback_35: {"cagr": 0.07561411817019148, "ann_vol": 0.14671502541161857, "sharpe": 0.5704798945527639, "sharpe_excess": 0.566603021334625, "max_drawdown": -0.19469749793230717, "total_return": 0.790090917164489, "turnover": 2.037338396040326, "n_trades": 283}
same_market: {"cagr": 0.05896346815406783, "ann_vol": 0.12744783656610825, "sharpe": 0.5134591178154163, "sharpe_excess": 0.5089118625739416, "max_drawdown": -0.2063828446545214, "total_return": 0.5803439689445853, "turnover": 3.7439412364523967, "n_trades": 262}
higher_cost: {"cagr": 0.08213843600052706, "ann_vol": 0.1462954078046366, "sharpe": 0.6130564888729718, "sharpe_excess": 0.6091807135486446, "max_drawdown": -0.19473799923330193, "total_return": 0.8786871020552516, "turnover": 1.790193024429912, "n_trades": 283}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_SELF_CHECK: prior-close inputs; fills sized at open; ex-date distributions; completed labels only and fitting frozen before OOS; BIL used for scoring only
RESULTS_JSON: {"strategy": "1139_ it_looks_all_the_same_to_me_cross_index", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.08310212109594217, "ann_vol": 0.14628780110302164, "sharpe": 0.6191671740731142, "sharpe_excess": 0.6152890980169455, "max_drawdown": -0.1946974979323064, "total_return": 0.8920931771859226, "turnover": 1.790417542682764, "n_trades": 283}, "oos": {"cagr": 0.06659253185221292, "ann_vol": 0.1757505473697332, "sharpe": 0.4552272446293098, "sharpe_excess": 0.3169981948646481, "max_drawdown": -0.33440883283964684, "total_return": 0.6727567124571028, "turnover": 0.34590141933483903, "n_trades": 288}, "full": {"cagr": 0.07481973046955925, "ann_vol": 0.16166459582577025, "sharpe": 0.5275994243585442, "sharpe_excess": 0.45074868494014647, "max_drawdown": -0.3344088328396476, "total_return": 2.165011562732008, "turnover": 1.06851845618856, "n_trades": 571}, "benchmark": {"cagr": 0.08704036336202425, "ann_vol": 0.1717286402943368, "sharpe": 0.5722687177702956, "sharpe_excess": 0.4998159185480368, "max_drawdown": -0.33440883283964873, "total_return": 2.7912294525434347, "turnover": 0.2666868872459681, "n_trades": 576}}
```
