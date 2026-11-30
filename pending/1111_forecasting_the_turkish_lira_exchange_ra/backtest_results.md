# backtest_results — 1111_forecasting_the_turkish_lira_exchange_ra

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C571；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1111_forecasting_the_turkish_lira_exchange_ra && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:16:59 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1111_forecasting_the_turkish_lira_exchange_ra/logs/run_20261129_151659.log
- 日志 sha256：99e18612ec05a80ae3c5c63612a0c8b483c179db1938c4ed206ce3b971114ebf
- 全样本 n_trades：101
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
1111_ forecasting_the_turkish_lira_exchange_ra | 2016-01-04 to 2025-12-31 | 已回测
DATA_FETCHED_AT: 2026-11-29T14:14:16+00:00
DATA_FETCHED_AT_BY_SYMBOL: {"USDTRY=X": "2026-11-29T14:14:15+00:00", "UUP": "2026-11-29T14:14:15+00:00", "BIL": "2026-11-29T14:14:16+00:00"}
PRICE_ADJUSTMENT: yfinance auto_adjust=False; UUP split-adjusted OHLC and ex-date cash distributions; native FX Close; BIL adjusted-close total returns
Strategy IS | cagr=0.56% ann_vol=6.48% sharpe=0.118 sharpe_excess=-0.096 max_drawdown=-16.50% total_return=4.53% turnover=100.927 n_trades=101
UUP buy and hold IS | cagr=1.93% ann_vol=6.94% sharpe=0.310 sharpe_excess=0.111 max_drawdown=-13.83% total_return=16.48% turnover=0.999 n_trades=1
Strategy OOS | cagr=3.70% ann_vol=6.15% sharpe=0.621 sharpe_excess=-0.123 max_drawdown=-9.05% total_return=7.51% turnover=0.000 n_trades=0
UUP buy and hold OOS | cagr=3.60% ann_vol=5.99% sharpe=0.620 sharpe_excess=-0.144 max_drawdown=-8.83% total_return=7.30% turnover=0.000 n_trades=0
Strategy FULL | cagr=1.18% ann_vol=6.42% sharpe=0.214 sharpe_excess=-0.101 max_drawdown=-16.50% total_return=12.38% turnover=100.927 n_trades=101
UUP buy and hold FULL | cagr=2.26% ann_vol=6.76% sharpe=0.365 sharpe_excess=0.065 max_drawdown=-13.83% total_return=24.99% turnover=0.999 n_trades=1
ROBUSTNESS (IS only)
alpha=0.02, fee=5 bps, slippage=5 bps | cagr=0.33% ann_vol=6.56% sharpe=0.083 sharpe_excess=-0.128 max_drawdown=-16.53% total_return=2.68% turnover=84.935 n_trades=85
alpha=0.035, fee=5 bps, slippage=5 bps | cagr=-0.46% ann_vol=6.39% sharpe=-0.041 sharpe_excess=-0.257 max_drawdown=-18.45% total_return=-3.65% turnover=112.922 n_trades=113
alpha=0.026, fee=15 bps, slippage=15 bps | cagr=-1.96% ann_vol=6.54% sharpe=-0.269 sharpe_excess=-0.481 max_drawdown=-28.41% total_return=-14.58% turnover=100.826 n_trades=101
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1111_ forecasting_the_turkish_lira_exchange_ra", "data_range": "2016-01-04 to 2025-12-31", "is": {"cagr": 0.005566019771291009, "ann_vol": 0.06480846013958831, "sharpe": 0.11803029588925679, "sharpe_excess": -0.09556659713165551, "max_drawdown": -0.16498146902059874, "total_return": 0.045313237431831244, "turnover": 100.92741394742436, "n_trades": 101}, "oos": {"cagr": 0.03701765987525363, "ann_vol": 0.06153713372047449, "sharpe": 0.6214545814497333, "sharpe_excess": -0.12291597389067453, "max_drawdown": -0.09047044528010639, "total_return": 0.0750954345355972, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.011769178696942273, "ann_vol": 0.06416119182898562, "sharpe": 0.21443275019591448, "sharpe_excess": -0.10080977565319515, "max_drawdown": -0.16498146902059874, "total_return": 0.12381148922258767, "turnover": 100.92741394742436, "n_trades": 101}, "benchmark": {"name": "UUP buy and hold", "cagr": 0.02261143548536082, "ann_vol": 0.06758173485248437, "sharpe": 0.3646383979315926, "sharpe_excess": 0.06526652301426346, "max_drawdown": -0.1383365028148561, "total_return": 0.2498999304375018, "turnover": 0.9990007495003124, "n_trades": 1, "is": {"cagr": 0.01929453519118063, "ann_vol": 0.06936786832867493, "sharpe": 0.3101637508959801, "sharpe_excess": 0.11053525444219439, "max_drawdown": -0.1383365028148561, "total_return": 0.1648387919236347, "turnover": 0.9990007495003124, "n_trades": 1}, "oos": {"cagr": 0.03601414322548968, "ann_vol": 0.05994804261486871, "sharpe": 0.6201671209904619, "sharpe_excess": -0.14389667359254646, "max_drawdown": -0.08827423764384368, "total_return": 0.0730239575670415, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.02261143548536082, "ann_vol": 0.06758173485248437, "sharpe": 0.3646383979315926, "sharpe_excess": 0.06526652301426346, "max_drawdown": -0.1383365028148561, "total_return": 0.2498999304375018, "turnover": 0.9990007495003124, "n_trades": 1}}}
```
