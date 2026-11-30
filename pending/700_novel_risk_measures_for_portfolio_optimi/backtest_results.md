# backtest_results — 700_novel_risk_measures_for_portfolio_optimi

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C266；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/700_novel_risk_measures_for_portfolio_optimi && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:14:48 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/700_novel_risk_measures_for_portfolio_optimi/logs/run_20261127_191448.log
- 日志 sha256：3e261c4660f37f8ea52d31be78a73a9ea107596b4cdb1d63ebf8172cb88fbbf8
- 全样本 n_trades：1667
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:12:44+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted open/close; explicit ex-date distributions and delayed cash availability
ROBUSTNESS | IS only through 2016-12-30 | excess Sharpe vs BIL
IS default | CAGR 5.06% | annual volatility 6.09% | Sharpe 0.842 | excess Sharpe 0.839 | max drawdown -12.39% | total return 48.38% | annual turnover 317.95% | fills 772
IS lookback_sessions=210 | CAGR 5.52% | annual volatility 6.13% | Sharpe 0.908 | excess Sharpe 0.905 | max drawdown -12.55% | total return 53.69% | annual turnover 392.89% | fills 802
IS lookback_sessions=294 | CAGR 5.91% | annual volatility 5.87% | Sharpe 1.008 | excess Sharpe 1.005 | max drawdown -8.47% | total return 58.22% | annual turnover 286.49% | fills 785
IS covariance_shrinkage=0.1 | CAGR 5.04% | annual volatility 6.04% | Sharpe 0.845 | excess Sharpe 0.843 | max drawdown -12.45% | total return 48.19% | annual turnover 334.31% | fills 744
IS covariance_shrinkage=0.3 | CAGR 5.19% | annual volatility 6.16% | Sharpe 0.852 | excess Sharpe 0.849 | max drawdown -12.35% | total return 49.83% | annual turnover 303.69% | fills 810
IS stress 10+15 bps per side | CAGR 4.39% | annual volatility 6.10% | Sharpe 0.735 | excess Sharpe 0.733 | max drawdown -12.81% | total return 41.03% | annual turnover 317.68% | fills 772
EXECUTION: first signal 2008-12-31 close | first fill 2009-01-02 open | lag 1 session(s) | cost 2 bps and slippage 3 bps per side
LOOKAHEAD_SELF_CHECK: exact prior-close lag; market prices and ex-date actions only; consistent split units; IS prefix equality; IS-only sensitivity and cost stress
IS | CAGR 5.06% | annual volatility 6.09% | Sharpe 0.842 | excess Sharpe 0.839 | max drawdown -12.39% | total return 48.38% | annual turnover 317.95% | fills 772
OOS | CAGR 5.25% | annual volatility 7.83% | Sharpe 0.694 | excess Sharpe 0.409 | max drawdown -19.59% | total return 58.43% | annual turnover 366.56% | fills 895
FULL | CAGR 5.16% | annual volatility 7.06% | Sharpe 0.749 | excess Sharpe 0.581 | max drawdown -19.59% | total return 135.09% | annual turnover 343.67% | fills 1667
BENCHMARK IS monthly equal weight | CAGR 11.56% | annual volatility 14.16% | Sharpe 0.844 | excess Sharpe 0.842 | max drawdown -23.70% | total return 139.75% | annual turnover 45.78% | fills 1440
BENCHMARK OOS monthly equal weight | CAGR 10.25% | annual volatility 13.55% | Sharpe 0.790 | excess Sharpe 0.625 | max drawdown -28.56% | total return 140.52% | annual turnover 32.82% | fills 1620
BENCHMARK FULL monthly equal weight | CAGR 10.86% | annual volatility 13.84% | Sharpe 0.816 | excess Sharpe 0.730 | max drawdown -28.56% | total return 476.65% | annual turnover 38.92% | fills 3060
PARAM_COMBOS_TRIED: 6
RUN_STATUS: 已回测 | 确有交易（模拟成交） | 待审
RESULTS_JSON: {"strategy": "700_novel_risk_measures_for_portfolio_optimi", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.050600876771106584, "ann_vol": 0.06086566159898919, "sharpe": 0.8417732699162862, "sharpe_excess": 0.8389215745774068, "max_drawdown": -0.12388712596992457, "total_return": 0.48384385918160233, "turnover": 3.1795152093401517, "n_trades": 772}, "oos": {"cagr": 0.05249592067481057, "ann_vol": 0.07829815372872681, "sharpe": 0.6940200623528756, "sharpe_excess": 0.40870212529039424, "max_drawdown": -0.19585255680411218, "total_return": 0.5843495815947308, "turnover": 3.6656095891143847, "n_trades": 895}, "full": {"cagr": 0.05157814019633644, "ann_vol": 0.0706175715789379, "sharpe": 0.7487915662894893, "sharpe_excess": 0.5808891940707527, "max_drawdown": -0.19585255680411173, "total_return": 1.3509273974463096, "turnover": 3.436658681521937, "n_trades": 1667}, "benchmark": {"cagr": 0.10858182468805366, "ann_vol": 0.13838281060824995, "sharpe": 0.8156569469999629, "sharpe_excess": 0.7295717867296794, "max_drawdown": -0.2856448438576471, "total_return": 4.766525720369624, "turnover": 0.38922834436972564, "n_trades": 3060}}
```
