# backtest_results — 782_the_mean_variance_portfolio_selection_ba

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C319；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/782_the_mean_variance_portfolio_selection_ba && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:49:48 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/782_the_mean_variance_portfolio_selection_ba/logs/run_20261127_194948.log
- 日志 sha256：ce8f243a51b20bd5ca530194313c6f709fe1d269266be297c4ac680dcba65537
- 全样本 n_trades：51
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:46:50.902569+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC; explicit ex-date distributions
ROBUSTNESS (IS ONLY)
lookback_sessions=210 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
lookback_sessions=294 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
regime_volatility=0.08 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
regime_volatility=0.12 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
A_without_N {"cagr": 0.11128799711251403, "ann_vol": 0.16533739982717235, "sharpe": 0.7213586883960744, "sharpe_excess": 0.6398750430050549, "max_drawdown": -0.33689188574624085, "total_return": 2.07673372360932, "turnover": 1.526041845558308, "n_trades": 295}
cost_multiplier=2 {"cagr": 0.12984487229780783, "ann_vol": 0.17206819577406057, "sharpe": 0.7960462278465492, "sharpe_excess": 0.7177829261858549, "max_drawdown": -0.33689188574624074, "total_return": 2.6702234032577157, "turnover": 0.11080757051101951, "n_trades": 43}
IS {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
OOS {"cagr": 0.15905089374276304, "ann_vol": 0.16212193193260496, "sharpe": 0.991037758949503, "sharpe_excess": 0.7431025241006243, "max_drawdown": -0.18722200424307456, "total_return": 0.37443953315544487, "turnover": 0.010364884901422863, "n_trades": 8}
FULL {"cagr": 0.13475958929195087, "ann_vol": 0.17041007286708532, "sharpe": 0.827457723080243, "sharpe_excess": 0.7220547919539204, "max_drawdown": -0.3368918857462413, "total_return": 4.047478152986098, "turnover": 0.09395236479639055, "n_trades": 51}
BENCHMARK {"name": "SPY buy and hold with reinvestment", "is": {"cagr": 0.12991729354841053, "ann_vol": 0.1720670681338691, "sharpe": 0.7964230003931547, "sharpe_excess": 0.7181590841235476, "max_drawdown": -0.33689188574624074, "total_return": 2.6727298357015816, "turnover": 0.11087157484561357, "n_trades": 43}, "oos": {"cagr": 0.15904474082187114, "ann_vol": 0.1621224535939356, "sharpe": 0.9910023276414555, "sharpe_excess": 0.7430679317617277, "max_drawdown": -0.18722200424307445, "total_return": 0.374423811349871, "turnover": 0.010359587331992697, "n_trades": 8}, "full": {"cagr": 0.13476677278002902, "ann_vol": 0.17041081705547526, "sharpe": 0.8274920126297386, "sharpe_excess": 0.7220895228781318, "max_drawdown": -0.33689188574624074, "total_return": 4.04788733884335, "turnover": 0.0939586497697238, "n_trades": 51}}
DEFENSIVE_ASSET_FILLS: 0
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "782_ the_mean_variance_portfolio_selection_ba", "data_range": {"start": "2014-01-02", "end": "2026-10-30", "is_end": "2024-08-30", "oos_start": "2024-09-03", "warmup_start": "2011-01-03"}, "is": {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}, "oos": {"cagr": 0.15905089374276304, "ann_vol": 0.16212193193260496, "sharpe": 0.991037758949503, "sharpe_excess": 0.7431025241006243, "max_drawdown": -0.18722200424307456, "total_return": 0.37443953315544487, "turnover": 0.010364884901422863, "n_trades": 8}, "full": {"cagr": 0.13475958929195087, "ann_vol": 0.17041007286708532, "sharpe": 0.827457723080243, "sharpe_excess": 0.7220547919539204, "max_drawdown": -0.3368918857462413, "total_return": 4.047478152986098, "turnover": 0.09395236479639055, "n_trades": 51}, "benchmark": {"name": "SPY buy and hold with reinvestment", "is": {"cagr": 0.12991729354841053, "ann_vol": 0.1720670681338691, "sharpe": 0.7964230003931547, "sharpe_excess": 0.7181590841235476, "max_drawdown": -0.33689188574624074, "total_return": 2.6727298357015816, "turnover": 0.11087157484561357, "n_trades": 43}, "oos": {"cagr": 0.15904474082187114, "ann_vol": 0.1621224535939356, "sharpe": 0.9910023276414555, "sharpe_excess": 0.7430679317617277, "max_drawdown": -0.18722200424307445, "total_return": 0.374423811349871, "turnover": 0.010359587331992697, "n_trades": 8}, "full": {"cagr": 0.13476677278002902, "ann_vol": 0.17041081705547526, "sharpe": 0.8274920126297386, "sharpe_excess": 0.7220895228781318, "max_drawdown": -0.33689188574624074, "total_return": 4.04788733884335, "turnover": 0.0939586497697238, "n_trades": 51}}}
```
