# backtest_results — 849_designing_time_series_models_with_hypern

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C490；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/849_designing_time_series_models_with_hypern && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:22:46 CET；耗时：34s；退出码：0
- 日志路径：/workspace/investment-system/strategies/849_designing_time_series_models_with_hypern/logs/run_20261128_042246.log
- 日志 sha256：47b114699bcca46e0726cda9531e9c9e4cead1bbf89c485cfd88dc65e87dfb19
- 全样本 n_trades：868
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:18:48+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (auto_adjust=False); forward total-return Open/Close from prior close and ex-date cash distributions
ROBUSTNESS (IS ONLY)
training_years_5: {"cagr": 0.07347033011084037, "ann_vol": 0.05869717544791224, "sharpe": 1.2374228372034244, "sharpe_excess": 1.0684673819367339, "max_drawdown": -0.14673180577872302, "total_return": 0.42504324603335997, "turnover": 2.10112632624881, "n_trades": 449}
training_years_7: {"cagr": 0.07340988610304922, "ann_vol": 0.05853804812189621, "sharpe": 1.2396658400974683, "sharpe_excess": 1.0701334094578996, "max_drawdown": -0.1458336684448741, "total_return": 0.42464240923759733, "turnover": 2.0361580795820706, "n_trades": 448}
default: {"cagr": 0.07367388054625246, "ann_vol": 0.058662343577512883, "sharpe": 1.2413562727780216, "sharpe_excess": 1.0722263783903543, "max_drawdown": -0.14590731762528764, "total_return": 0.42639376211935054, "turnover": 2.085657853484364, "n_trades": 451}
higher_cost_and_slippage: {"cagr": 0.06920503545228418, "ann_vol": 0.05875305949378961, "sharpe": 1.168521105196958, "sharpe_excess": 0.999700195293047, "max_drawdown": -0.14608025416774384, "total_return": 0.3969782858700772, "turnover": 2.0846049404384153, "n_trades": 451}
covariance_without_rank_risk: {"cagr": 0.07230577986541276, "ann_vol": 0.05917846346776201, "sharpe": 1.2094972695106838, "sharpe_excess": 1.0418688140391568, "max_drawdown": -0.15089095682376885, "total_return": 0.4173363399171417, "turnover": 2.2248579309921643, "n_trades": 461}
IS: {"cagr": 0.07367388054625246, "ann_vol": 0.058662343577512883, "sharpe": 1.2413562727780216, "sharpe_excess": 1.0722263783903543, "max_drawdown": -0.14590731762528764, "total_return": 0.42639376211935054, "turnover": 2.085657853484364, "n_trades": 451}
BENCHMARK_IS: {"cagr": 0.11767658788772573, "ann_vol": 0.11201642913953376, "sharpe": 1.0497897452184364, "sharpe_excess": 0.9614722121233298, "max_drawdown": -0.22077590429079552, "total_return": 0.743367872063424, "turnover": 0.5053131937035968, "n_trades": 600}
OOS: {"cagr": 0.025344550104539065, "ann_vol": 0.07632428162979081, "sharpe": 0.3660586238618126, "sharpe_excess": -0.03522997152366815, "max_drawdown": -0.22451327042665714, "total_return": 0.1327484220125692, "turnover": 1.8818885098286373, "n_trades": 417}
BENCHMARK_OOS: {"cagr": 0.061163011901517184, "ann_vol": 0.11670510044834363, "sharpe": 0.5669789221273169, "sharpe_excess": 0.3046036872503944, "max_drawdown": -0.2588332593464059, "total_return": 0.34399907228815785, "turnover": 0.272563696630153, "n_trades": 600}
FULL: {"cagr": 0.04926943147287988, "ann_vol": 0.06805579513428757, "sharpe": 0.7407998121799872, "sharpe_excess": 0.4436309667057205, "max_drawdown": -0.22451327042665792, "total_return": 0.6157452832092574, "turnover": 1.9839352893284625, "n_trades": 868}
BENCHMARK_FULL: {"cagr": 0.08909823848976361, "ann_vol": 0.11436977305411127, "sharpe": 0.8037300702201389, "sharpe_excess": 0.6267590986659662, "max_drawdown": -0.2588332593464052, "total_return": 1.3430848027102376, "turnover": 0.3891236078534886, "n_trades": 1200}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "849_designing_time_series_models_with_hypern", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.07367388054625246, "ann_vol": 0.058662343577512883, "sharpe": 1.2413562727780216, "sharpe_excess": 1.0722263783903543, "max_drawdown": -0.14590731762528764, "total_return": 0.42639376211935054, "turnover": 2.085657853484364, "n_trades": 451}, "oos": {"cagr": 0.025344550104539065, "ann_vol": 0.07632428162979081, "sharpe": 0.3660586238618126, "sharpe_excess": -0.03522997152366815, "max_drawdown": -0.22451327042665714, "total_return": 0.1327484220125692, "turnover": 1.8818885098286373, "n_trades": 417}, "full": {"cagr": 0.04926943147287988, "ann_vol": 0.06805579513428757, "sharpe": 0.7407998121799872, "sharpe_excess": 0.4436309667057205, "max_drawdown": -0.22451327042665792, "total_return": 0.6157452832092574, "turnover": 1.9839352893284625, "n_trades": 868}, "benchmark": {"name": "Monthly equal-weight, same ETFs", "cagr": 0.08909823848976361, "ann_vol": 0.11436977305411127, "sharpe": 0.8037300702201389, "sharpe_excess": 0.6267590986659662, "max_drawdown": -0.2588332593464052, "total_return": 1.3430848027102376, "turnover": 0.3891236078534886, "n_trades": 1200, "is": {"cagr": 0.11767658788772573, "ann_vol": 0.11201642913953376, "sharpe": 1.0497897452184364, "sharpe_excess": 0.9614722121233298, "max_drawdown": -0.22077590429079552, "total_return": 0.743367872063424, "turnover": 0.5053131937035968, "n_trades": 600}, "oos": {"cagr": 0.061163011901517184, "ann_vol": 0.11670510044834363, "sharpe": 0.5669789221273169, "sharpe_excess": 0.3046036872503944, "max_drawdown": -0.2588332593464059, "total_return": 0.34399907228815785, "turnover": 0.272563696630153, "n_trades": 600}, "full": {"cagr": 0.08909823848976361, "ann_vol": 0.11436977305411127, "sharpe": 0.8037300702201389, "sharpe_excess": 0.6267590986659662, "max_drawdown": -0.2588332593464052, "total_return": 1.3430848027102376, "turnover": 0.3891236078534886, "n_trades": 1200}}}
```
