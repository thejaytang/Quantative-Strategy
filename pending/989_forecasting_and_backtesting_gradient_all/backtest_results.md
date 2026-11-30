# backtest_results — 989_forecasting_and_backtesting_gradient_all

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C402；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/989_forecasting_and_backtesting_gradient_all && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 17:16:37 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/989_forecasting_and_backtesting_gradient_all/logs/run_20261128_171637.log
- 日志 sha256：1f4e4e237740f164af41889fe44bfc9a244aae6074422c7f3533baa45274be93
- 全样本 n_trades：1620
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T16:12:06+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close plus cash distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
IS configured reference 2011-01-03 to 2017-12-29 {"cagr": 0.12722313714504185, "ann_vol": 0.1342606837863777, "sharpe": 0.9594355856763508, "sharpe_excess": 0.9539373662516002, "max_drawdown": -0.17599020252431208, "total_return": 1.3091391025140973, "turnover": 0.5868657255308943, "n_trades": 756}
IS empirical lookback 378 2011-01-03 to 2017-12-29 {"cagr": 0.12754017026323283, "ann_vol": 0.13397591806084416, "sharpe": 0.9632903300673444, "sharpe_excess": 0.9577866312747766, "max_drawdown": -0.17518903613410364, "total_return": 1.313681335181681, "turnover": 0.5996624987587332, "n_trades": 756}
IS empirical lookback 630 2011-01-03 to 2017-12-29 {"cagr": 0.12947672134837762, "ann_vol": 0.13422122599764355, "sharpe": 0.9745647927280693, "sharpe_excess": 0.9690853033808984, "max_drawdown": -0.1751250458292909, "total_return": 1.3415934787109127, "turnover": 0.549945132118166, "n_trades": 756}
IS empirical shares only 2011-01-03 to 2017-12-29 {"cagr": 0.12734664353928538, "ann_vol": 0.13385831684626598, "sharpe": 0.9627341946823762, "sharpe_excess": 0.9572184156498094, "max_drawdown": -0.17460537490299877, "total_return": 1.3109077078517344, "turnover": 0.5940893659334932, "n_trades": 756}
IS friction x2 2011-01-03 to 2017-12-29 {"cagr": 0.1268937921598543, "ann_vol": 0.13426199725502194, "sharpe": 0.9572500828790611, "sharpe_excess": 0.9517531516291511, "max_drawdown": -0.17604554285906415, "total_return": 1.3044285681463288, "turnover": 0.5865258057898101, "n_trades": 756}
LOOK_AHEAD_CHECK: identical IS weights with prices truncated at the IS end
PARAM_COMBOS_TRIED: 5
EXECUTION: 1 session(s) after signal close at the open, 2 bp costs plus 3 bp slippage per side
COMPOSITION: 180 monthly fits, 0 empirical fallbacks, minimum 13 training exceedances
IS 2011-01-03 to 2017-12-29 {"cagr": 0.12722313714504185, "ann_vol": 0.1342606837863777, "sharpe": 0.9594355856763508, "sharpe_excess": 0.9539373662516002, "max_drawdown": -0.17599020252431208, "total_return": 1.3091391025140973, "turnover": 0.5868657255308943, "n_trades": 756}
OOS 2018-01-02 to 2025-12-31 {"cagr": 0.11745879787393698, "ann_vol": 0.17825245814042975, "sharpe": 0.7126614078940399, "sharpe_excess": 0.5763307925747041, "max_drawdown": -0.3595664670311731, "total_return": 1.4260244769555892, "turnover": 0.6015736409516794, "n_trades": 864}
FULL 2011-01-03 to 2025-12-31 {"cagr": 0.12200681678944036, "ann_vol": 0.15921385010893285, "sharpe": 0.8031025436095633, "sharpe_excess": 0.7196616366575729, "max_drawdown": -0.3595664670311729, "total_return": 4.602027983394509, "turnover": 0.5947070876494518, "n_trades": 1620}
BENCHMARK monthly equal weight 2011-01-03 to 2025-12-31 {"cagr": 0.12290369357528763, "ann_vol": 0.16468703999566225, "sharpe": 0.7866752039405446, "sharpe_excess": 0.7060141929105975, "max_drawdown": -0.3665910562037936, "total_return": 4.669431084420134, "turnover": 0.34512537004769134, "n_trades": 1620}
RESULTS_JSON: {"strategy": "989_forecasting_and_backtesting_gradient_all", "data_range": ["2011-01-03", "2025-12-31"], "is": {"cagr": 0.12722313714504185, "ann_vol": 0.1342606837863777, "sharpe": 0.9594355856763508, "sharpe_excess": 0.9539373662516002, "max_drawdown": -0.17599020252431208, "total_return": 1.3091391025140973, "turnover": 0.5868657255308943, "n_trades": 756}, "oos": {"cagr": 0.11745879787393698, "ann_vol": 0.17825245814042975, "sharpe": 0.7126614078940399, "sharpe_excess": 0.5763307925747041, "max_drawdown": -0.3595664670311731, "total_return": 1.4260244769555892, "turnover": 0.6015736409516794, "n_trades": 864}, "full": {"cagr": 0.12200681678944036, "ann_vol": 0.15921385010893285, "sharpe": 0.8031025436095633, "sharpe_excess": 0.7196616366575729, "max_drawdown": -0.3595664670311729, "total_return": 4.602027983394509, "turnover": 0.5947070876494518, "n_trades": 1620}, "benchmark": {"cagr": 0.12290369357528763, "ann_vol": 0.16468703999566225, "sharpe": 0.7866752039405446, "sharpe_excess": 0.7060141929105975, "max_drawdown": -0.3665910562037936, "total_return": 4.669431084420134, "turnover": 0.34512537004769134, "n_trades": 1620}}
```
