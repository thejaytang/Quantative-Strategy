# backtest_results — 1103_implementing_portfolio_risk_management_a

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C563；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1103_implementing_portfolio_risk_management_a && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:58:00 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1103_implementing_portfolio_risk_management_a/logs/run_20261129_145800.log
- 日志 sha256：62d5de4b961a0a84b196761f96c60779c84a876833d79cc4a5d5f99f68889976
- 全样本 n_trades：1308
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:55:22+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus explicit ex-date cash distributions
ROBUSTNESS (IS ONLY)
  lookback=210 {"cagr": 0.08086836989049462, "ann_vol": 0.05223805782228324, "sharpe": 1.5149969156122047, "sharpe_excess": 1.5013559592315115, "max_drawdown": -0.05558043258730905, "total_return": 0.8611458437410615, "turnover": 0.1949838326296609, "n_trades": 660}
  lookback=294 {"cagr": 0.08203396235728277, "ann_vol": 0.052481115286954594, "sharpe": 1.5287661861608206, "sharpe_excess": 1.5151299156706743, "max_drawdown": -0.05622145572725212, "total_return": 0.8772387467695115, "turnover": 0.1959828947921408, "n_trades": 571}
  equity_beta_cap=0.45 {"cagr": 0.08226164986773155, "ann_vol": 0.05225735633221336, "sharpe": 1.5391151087345671, "sharpe_excess": 1.525432132027217, "max_drawdown": -0.05488331279026504, "total_return": 0.8803965159790883, "turnover": 0.19413623802221022, "n_trades": 659}
  equity_beta_cap=0.55 {"cagr": 0.08226164986773155, "ann_vol": 0.05225735633221336, "sharpe": 1.5391151087345671, "sharpe_excess": 1.525432132027217, "max_drawdown": -0.05488331279026504, "total_return": 0.8803965159790883, "turnover": 0.19413623802221022, "n_trades": 659}
  cost_and_slippage_multiplier=2.0 {"cagr": 0.07939806156429285, "ann_vol": 0.05165183948808216, "sharpe": 1.505240050693422, "sharpe_excess": 1.491606397986904, "max_drawdown": -0.0551258568476124, "total_return": 0.8410180689398887, "turnover": 0.18662588486237933, "n_trades": 659}
BENCHMARK: monthly rebalanced 60% SPY/40% IEF
IS: {"cagr": 0.08226164986773155, "ann_vol": 0.05225735633221336, "sharpe": 1.5391151087345671, "sharpe_excess": 1.525432132027217, "max_drawdown": -0.05488331279026504, "total_return": 0.8803965159790883, "turnover": 0.19413623802221022, "n_trades": 659}
BENCHMARK_IS: {"cagr": 0.10198562298688318, "ann_vol": 0.07792103141649459, "sharpe": 1.2855115253743923, "sharpe_excess": 1.2768055239169651, "max_drawdown": -0.08303352355126248, "total_return": 1.1722276325541876, "turnover": 0.3227872202618216, "n_trades": 192}
OOS: {"cagr": 0.06498097189130947, "ann_vol": 0.08388404192609596, "sharpe": 0.7925698890095215, "sharpe_excess": 0.5030364910163635, "max_drawdown": -0.19542359862212555, "total_return": 0.6526933862697089, "turnover": 0.09334518767870532, "n_trades": 649}
BENCHMARK_OOS: {"cagr": 0.09258040819044733, "ann_vol": 0.11473103639213324, "sharpe": 0.8292849685336325, "sharpe_excess": 0.6175012403909942, "max_drawdown": -0.21187936419953068, "total_return": 1.0270492679978616, "turnover": 0.234049162639704, "n_trades": 192}
FULL: {"cagr": 0.07359083662299781, "ann_vol": 0.06986838109893327, "sharpe": 1.051412539071427, "sharpe_excess": 0.8733883471112422, "max_drawdown": -0.19542359862212688, "total_return": 2.1077188855231914, "turnover": 0.1437657603281773, "n_trades": 1308}
BENCHMARK_FULL: {"cagr": 0.09727527587495821, "ann_vol": 0.09804754258061252, "sharpe": 0.9960249873044638, "sharpe_excess": 0.8690884455925961, "max_drawdown": -0.2118793641995298, "total_return": 3.4032124324936657, "turnover": 0.27844024365196113, "n_trades": 384}
状态：已回测，待审查
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1103_implementing_portfolio_risk_management_a", "data_range": {"start": "2010-01-04", "is_end": "2017-12-29", "oos_start": "2018-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08226164986773155, "ann_vol": 0.05225735633221336, "sharpe": 1.5391151087345671, "sharpe_excess": 1.525432132027217, "max_drawdown": -0.05488331279026504, "total_return": 0.8803965159790883, "turnover": 0.19413623802221022, "n_trades": 659}, "oos": {"cagr": 0.06498097189130947, "ann_vol": 0.08388404192609596, "sharpe": 0.7925698890095215, "sharpe_excess": 0.5030364910163635, "max_drawdown": -0.19542359862212555, "total_return": 0.6526933862697089, "turnover": 0.09334518767870532, "n_trades": 649}, "full": {"cagr": 0.07359083662299781, "ann_vol": 0.06986838109893327, "sharpe": 1.051412539071427, "sharpe_excess": 0.8733883471112422, "max_drawdown": -0.19542359862212688, "total_return": 2.1077188855231914, "turnover": 0.1437657603281773, "n_trades": 1308}, "benchmark": {"name": "monthly rebalanced 60% SPY/40% IEF", "cagr": 0.09727527587495821, "ann_vol": 0.09804754258061252, "sharpe": 0.9960249873044638, "sharpe_excess": 0.8690884455925961, "max_drawdown": -0.2118793641995298, "total_return": 3.4032124324936657, "turnover": 0.27844024365196113, "n_trades": 384}}
```
