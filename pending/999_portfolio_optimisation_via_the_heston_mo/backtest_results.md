# backtest_results — 999_portfolio_optimisation_via_the_heston_mo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C415；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/999_portfolio_optimisation_via_the_heston_mo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 22:12:47 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/999_portfolio_optimisation_via_the_heston_mo/logs/run_20261128_221247.log
- 日志 sha256：4c1627547aec877c805b9c281346fe838df4a8850752195ab2ad1ab0fd50c4bf
- 全样本 n_trades：145
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T19:09:40+00:00
PRICE_ADJUSTMENT: yfinance split-normalized OHLC, auto_adjust=False; explicit ex-date distributions; opening prices without an Adj Close factor
ROBUSTNESS (IS only)
Default cagr=0.065987 ann_vol=0.122390 sharpe=0.583618 sharpe_excess=0.544839 max_drawdown=-0.218299 total_return=1.468212 turnover=69.131847 n_trades=124
Lookback 210 sessions cagr=0.082489 ann_vol=0.121070 sharpe=0.715551 sharpe_excess=0.676313 max_drawdown=-0.218299 total_return=2.066966 turnover=53.163596 n_trades=111
Lookback 294 sessions cagr=0.075446 ann_vol=0.120635 sharpe=0.663574 sharpe_excess=0.624219 max_drawdown=-0.218299 total_return=1.796597 turnover=61.133028 n_trades=116
Volatility limit 18% cagr=0.069688 ann_vol=0.113143 sharpe=0.652280 sharpe_excess=0.610314 max_drawdown=-0.187710 total_return=1.592181 turnover=65.136438 n_trades=120
Volatility limit 22% cagr=0.070123 ann_vol=0.124706 sharpe=0.606131 sharpe_excess=0.568096 max_drawdown=-0.218299 total_return=1.607113 turnover=67.138205 n_trades=122
Commission and slippage x3 cagr=0.060786 ann_vol=0.122420 sharpe=0.543544 sharpe_excess=0.504771 max_drawdown=-0.221420 total_return=1.303291 turnover=69.062821 n_trades=124
Trailing realized volatility 21 sessions cagr=0.087144 ann_vol=0.123285 sharpe=0.739672 sharpe_excess=0.700958 max_drawdown=-0.218299 total_return=2.258816 turnover=59.135342 n_trades=109
PARAM_COMBOS_TRIED: 7
Official dates 2009-01-02 to 2025-12-31; OOS from 2023-03-01
IS cagr=0.065987 ann_vol=0.122390 sharpe=0.583618 sharpe_excess=0.544839 max_drawdown=-0.218299 total_return=1.468212 turnover=69.131847 n_trades=124
IS ETF_SWITCHES: 34
SPY benchmark IS cagr=0.131529 ann_vol=0.183607 sharpe=0.765256 sharpe_excess=0.738828 max_drawdown=-0.336892 total_return=4.738133 turnover=1.269080 n_trades=57
OOS cagr=0.202800 ann_vol=0.149076 sharpe=1.313094 sharpe_excess=0.996561 max_drawdown=-0.187526 total_return=0.686153 turnover=10.024737 n_trades=21
OOS ETF_SWITCHES: 5
SPY benchmark OOS cagr=0.228436 ann_vol=0.152984 sharpe=1.421345 sharpe_excess=1.112810 max_drawdown=-0.187526 total_return=0.789828 turnover=0.036299 n_trades=11
FULL cagr=0.087668 ann_vol=0.127244 sharpe=0.724274 sharpe_excess=0.631490 max_drawdown=-0.218299 total_return=3.161782 turnover=79.156584 n_trades=145
FULL ETF_SWITCHES: 39
SPY benchmark FULL cagr=0.147139 ann_vol=0.178858 sharpe=0.857301 sharpe_excess=0.790719 max_drawdown=-0.336892 total_return=9.270273 turnover=1.305379 n_trades=68
RESULTS_JSON: {"strategy": "999_ portfolio_optimisation_via_the_heston_mo", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.06598722229260723, "ann_vol": 0.1223902188254408, "sharpe": 0.5836180362095513, "sharpe_excess": 0.5448388836401511, "max_drawdown": -0.2182988637868617, "total_return": 1.4682118302577805, "turnover": 69.13184687943715, "n_trades": 124}, "oos": {"cagr": 0.2028003861464105, "ann_vol": 0.14907645624931729, "sharpe": 1.3130936250145275, "sharpe_excess": 0.996560577330263, "max_drawdown": -0.18752587507408625, "total_return": 0.6861525164190874, "turnover": 10.024736770912984, "n_trades": 21}, "full": {"cagr": 0.0876679888110552, "ann_vol": 0.12724363303025418, "sharpe": 0.7242735527851153, "sharpe_excess": 0.6314895469478415, "max_drawdown": -0.2182988637868617, "total_return": 3.161781588644523, "turnover": 79.15658365035013, "n_trades": 145}, "benchmark": {"cagr": 0.14713927794279602, "ann_vol": 0.1788582574503095, "sharpe": 0.8573005016963892, "sharpe_excess": 0.790718639979474, "max_drawdown": -0.3368918857462415, "total_return": 9.270272753251314, "turnover": 1.3053788117183487, "n_trades": 68}}
```
