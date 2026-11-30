# backtest_results — 771_comparative_statics_of_trading_boundary

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C310；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/771_comparative_statics_of_trading_boundary && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:47:17 CET；耗时：79s；退出码：0
- 日志路径：/workspace/investment-system/strategies/771_comparative_statics_of_trading_boundary/logs/run_20261127_194717.log
- 日志 sha256：fe902a6d1c60a56370a8c0255ef88253586a1ae4c3256af9e2f522b514f5c8a4
- 全样本 n_trades：103
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:43:04+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-normalized quotes; ex-date open reinvestment of distributions
ROBUSTNESS (IS only)
default: {"cagr": 0.09348852117808781, "ann_vol": 0.13767707437195198, "sharpe": 0.7182503890651644, "sharpe_excess": 0.7002055037713355, "max_drawdown": -0.19351847234803576, "total_return": 1.4407662271113626, "turnover": 0.6183539855549386, "n_trades": 68}
shorter_lookback: {"cagr": 0.0895559547036977, "ann_vol": 0.13138139271589452, "sharpe": 0.7188230392208467, "sharpe_excess": 0.700062301880367, "max_drawdown": -0.19762466113402122, "total_return": 1.3545294299546273, "turnover": 1.0711514609238006, "n_trades": 44}
longer_lookback: {"cagr": 0.09396507486594663, "ann_vol": 0.13929314603075652, "sharpe": 0.7146513719725773, "sharpe_excess": 0.6968068941292906, "max_drawdown": -0.19351847234803543, "total_return": 1.4514072714934323, "turnover": 0.47600495219889705, "n_trades": 30}
double_friction: {"cagr": 0.092967412340341, "ann_vol": 0.13767759423176798, "sharpe": 0.7147851026431835, "sharpe_excess": 0.6967435733402487, "max_drawdown": -0.193518472348035, "total_return": 1.4291778939560817, "turnover": 0.6106554495053667, "n_trades": 71}
finer_grid: {"cagr": 0.09346476059278541, "ann_vol": 0.13764434987518986, "sharpe": 0.7182303820482431, "sharpe_excess": 0.7001812772053515, "max_drawdown": -0.19351847234803576, "total_return": 1.4402367626717725, "turnover": 0.6203411495349536, "n_trades": 71}
LOOK_AHEAD_CHECK: prior-session signals; FRED observation cutoff; split-free SPY, split-normalized BIL and ex-date distributions; exact independent IS prefix
PARAM_COMBOS_TRIED: 5
IS 2009-01-02 to 2018-12-31: {"cagr": 0.09348852117808781, "ann_vol": 0.13767707437195198, "sharpe": 0.7182503890651644, "sharpe_excess": 0.7002055037713355, "max_drawdown": -0.19351847234803576, "total_return": 1.4407662271113626, "turnover": 0.6183539855549386, "n_trades": 68}
OOS 2019-01-02 to 2025-12-31: {"cagr": 0.10952350745523365, "ann_vol": 0.17019800171561902, "sharpe": 0.696243216017486, "sharpe_excess": 0.5475878616355182, "max_drawdown": -0.33722737548690984, "total_return": 1.0665175784399121, "turnover": 1.0268361257310543, "n_trades": 35}
FULL 2009-01-02 to 2025-12-31: {"cagr": 0.10006026102474386, "ann_vol": 0.15189018290472456, "sharpe": 0.7041873651786901, "sharpe_excess": 0.6260634299218851, "max_drawdown": -0.33722737548690984, "total_return": 4.0438863131881275, "turnover": 0.7864850816049769, "n_trades": 103}
BENCHMARK (SPY buy and hold): {"cagr": 0.14714155092732262, "ann_vol": 0.17899258112349903, "sharpe": 0.8568006010891699, "sharpe_excess": 0.7902701646442398, "max_drawdown": -0.33722737548690995, "total_return": 9.270618061007088, "turnover": 0.058886473608765005, "n_trades": 1}
RESULTS_JSON: {"strategy": "771_comparative_statics_of_trading_boundary", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.09348852117808781, "ann_vol": 0.13767707437195198, "sharpe": 0.7182503890651644, "sharpe_excess": 0.7002055037713355, "max_drawdown": -0.19351847234803576, "total_return": 1.4407662271113626, "turnover": 0.6183539855549386, "n_trades": 68}, "oos": {"cagr": 0.10952350745523365, "ann_vol": 0.17019800171561902, "sharpe": 0.696243216017486, "sharpe_excess": 0.5475878616355182, "max_drawdown": -0.33722737548690984, "total_return": 1.0665175784399121, "turnover": 1.0268361257310543, "n_trades": 35}, "full": {"cagr": 0.10006026102474386, "ann_vol": 0.15189018290472456, "sharpe": 0.7041873651786901, "sharpe_excess": 0.6260634299218851, "max_drawdown": -0.33722737548690984, "total_return": 4.0438863131881275, "turnover": 0.7864850816049769, "n_trades": 103}, "benchmark": {"cagr": 0.14714155092732262, "ann_vol": 0.17899258112349903, "sharpe": 0.8568006010891699, "sharpe_excess": 0.7902701646442398, "max_drawdown": -0.33722737548690995, "total_return": 9.270618061007088, "turnover": 0.058886473608765005, "n_trades": 1}}
```
