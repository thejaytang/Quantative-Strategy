# backtest_results — 688_f_betas_and_portfolio_optimization_with

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C259；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/688_f_betas_and_portfolio_optimization_with && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:14:37 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/688_f_betas_and_portfolio_optimization_with/logs/run_20261127_191437.log
- 日志 sha256：48f110d6ee75b323d5ed82135bd8d316843d4dcc8af2c21577a8278e20c3cba7
- 全样本 n_trades：978
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:11:29+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close; explicit ex-date distributions
ROBUSTNESS (IS only, fixed official parameters)
radius_0.15 {"cagr": 0.09484846188668516, "ann_vol": 0.16412106072520488, "sharpe": 0.6343767977971438, "sharpe_excess": 0.5919223079416802, "max_drawdown": -0.3828369783833432, "total_return": 3.095714689684293, "turnover": 1.8154608104162555, "n_trades": 846}
radius_0.25 {"cagr": 0.09811096719157053, "ann_vol": 0.16393231512252898, "sharpe": 0.65309949516358, "sharpe_excess": 0.6105205447204414, "max_drawdown": -0.3830003691906896, "total_return": 3.289789362896988, "turnover": 2.019337358970431, "n_trades": 852}
lookback_210 {"cagr": 0.09189563825800984, "ann_vol": 0.1657237452066686, "sharpe": 0.6135656784664176, "sharpe_excess": 0.5714468540525046, "max_drawdown": -0.41433808629433677, "total_return": 2.9271746799793776, "turnover": 2.091295660491143, "n_trades": 854}
lookback_294 {"cagr": 0.09947471563199128, "ann_vol": 0.16463888978147376, "sharpe": 0.6585206846759535, "sharpe_excess": 0.6160787402078346, "max_drawdown": -0.38993286886805056, "total_return": 3.3734364740219425, "turnover": 1.8121272521570377, "n_trades": 840}
double_friction {"cagr": 0.09425578147388936, "ann_vol": 0.16434798097587425, "sharpe": 0.6304296294974033, "sharpe_excess": 0.588054295941161, "max_drawdown": -0.3832446297028451, "total_return": 3.0613524146111377, "turnover": 1.918224886742892, "n_trades": 846}
STRATEGY IS: {"cagr": 0.09530613602258642, "ann_vol": 0.16435729982067704, "sharpe": 0.6362423711244889, "sharpe_excess": 0.5938475330696311, "max_drawdown": -0.38282567497628295, "total_return": 3.122435550967336, "turnover": 1.9184934500570612, "n_trades": 846}
BENCHMARK IS: {"cagr": 0.08516900610559852, "ann_vol": 0.18980626727910327, "sharpe": 0.5256604531387666, "sharpe_excess": 0.48896372621329715, "max_drawdown": -0.5168524979563152, "total_return": 2.5671580201517767, "turnover": 0.06423720038679973, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.10099802997774465, "ann_vol": 0.11843916418491014, "sharpe": 0.8718426295485362, "sharpe_excess": 0.4747430168870498, "max_drawdown": -0.11640922990334113, "total_return": 0.26129978958950195, "turnover": 1.8638801078088472, "n_trades": 132}
BENCHMARK OOS: {"cagr": 0.1707146223312055, "ann_vol": 0.13780947326917203, "sharpe": 1.2124921924153846, "sharpe_excess": 0.8702475866337652, "max_drawdown": -0.16663566341998515, "total_return": 0.46268808017441465, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.09606853651137137, "ann_vol": 0.15895468084196804, "sharpe": 0.6567602323446883, "sharpe_excess": 0.5790642157799001, "max_drawdown": -0.38282567497628295, "total_return": 4.199627093031396, "turnover": 1.9111618289294579, "n_trades": 978}
BENCHMARK FULL: {"cagr": 0.0962794607572881, "ann_vol": 0.18367616770354334, "sharpe": 0.5924066767614427, "sharpe_excess": 0.5249955236616386, "max_drawdown": -0.5168524979563152, "total_return": 4.217639516174571, "turnover": 0.055613615084266224, "n_trades": 1}
EXECUTION_CHECK: 216 scheduled rebalances; minimum cash 0.0000658156
LOOK_AHEAD_CHECK: trailing closes; lagged open sizing; ex-date actions; IS-only sensitivity
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "688_ f_betas_and_portfolio_optimization_with", "data_range": {"warmup_start": "2006-07-03", "start": "2008-01-02", "is_end": "2023-07-31", "oos_start": "2023-08-01", "end": "2025-12-31"}, "is": {"cagr": 0.09530613602258642, "ann_vol": 0.16435729982067704, "sharpe": 0.6362423711244889, "sharpe_excess": 0.5938475330696311, "max_drawdown": -0.38282567497628295, "total_return": 3.122435550967336, "turnover": 1.9184934500570612, "n_trades": 846}, "oos": {"cagr": 0.10099802997774465, "ann_vol": 0.11843916418491014, "sharpe": 0.8718426295485362, "sharpe_excess": 0.4747430168870498, "max_drawdown": -0.11640922990334113, "total_return": 0.26129978958950195, "turnover": 1.8638801078088472, "n_trades": 132}, "full": {"cagr": 0.09606853651137137, "ann_vol": 0.15895468084196804, "sharpe": 0.6567602323446883, "sharpe_excess": 0.5790642157799001, "max_drawdown": -0.38282567497628295, "total_return": 4.199627093031396, "turnover": 1.9111618289294579, "n_trades": 978}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.08516900610559852, "ann_vol": 0.18980626727910327, "sharpe": 0.5256604531387666, "sharpe_excess": 0.48896372621329715, "max_drawdown": -0.5168524979563152, "total_return": 2.5671580201517767, "turnover": 0.06423720038679973, "n_trades": 1}, "oos": {"cagr": 0.1707146223312055, "ann_vol": 0.13780947326917203, "sharpe": 1.2124921924153846, "sharpe_excess": 0.8702475866337652, "max_drawdown": -0.16663566341998515, "total_return": 0.46268808017441465, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.0962794607572881, "ann_vol": 0.18367616770354334, "sharpe": 0.5924066767614427, "sharpe_excess": 0.5249955236616386, "max_drawdown": -0.5168524979563152, "total_return": 4.217639516174571, "turnover": 0.055613615084266224, "n_trades": 1}}}
```
