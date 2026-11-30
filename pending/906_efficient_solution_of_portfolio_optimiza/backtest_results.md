# backtest_results — 906_efficient_solution_of_portfolio_optimiza

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C324；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/906_efficient_solution_of_portfolio_optimiza && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:45:22 CET；耗时：29s；退出码：0
- 日志路径：/workspace/investment-system/strategies/906_efficient_solution_of_portfolio_optimiza/logs/run_20261128_054522.log
- 日志 sha256：831acd5f8f9b4cda307f33edd27e5b697e38acee3de231dbb63bc1ea21e912fa
- 全样本 n_trades：808
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:42:28+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, explicit ex-date cash distributions
ROBUSTNESS (IS only):
risk_aversion=8.0 {"cagr": 0.10545532886073183, "ann_vol": 0.15974181552208785, "sharpe": 0.7078261998037991, "sharpe_excess": 0.663318789211155, "max_drawdown": -0.3087298842755237, "total_return": 2.159999956647748, "turnover": 5.3500367570323295, "n_trades": 603}
risk_aversion=12.0 {"cagr": 0.1053711070566472, "ann_vol": 0.15442006534068145, "sharpe": 0.7262908052215317, "sharpe_excess": 0.6802382896655264, "max_drawdown": -0.30903278376506216, "total_return": 2.1572381399107434, "turnover": 4.622377605863813, "n_trades": 687}
correlation_threshold=0.82 {"cagr": 0.10357930455990982, "ann_vol": 0.156015433255697, "sharpe": 0.710060243698885, "sharpe_excess": 0.6644996379360302, "max_drawdown": -0.30790778150830944, "total_return": 2.0990006317031855, "turnover": 4.794568336974049, "n_trades": 640}
correlation_threshold=0.88 {"cagr": 0.10308094272860391, "ann_vol": 0.1577453144585313, "sharpe": 0.7011304222779922, "sharpe_excess": 0.656063877261447, "max_drawdown": -0.30834872003267044, "total_return": 2.082978009790034, "turnover": 4.759101836084286, "n_trades": 666}
dense_full_universe {"cagr": 0.10752741618775996, "ann_vol": 0.15975983260042212, "sharpe": 0.7195405905001729, "sharpe_excess": 0.6750148620318803, "max_drawdown": -0.33663382003254005, "total_return": 2.228646718632188, "turnover": 5.973389562053028, "n_trades": 509}
PARAM_COMBOS_TRIED: 6
MODEL: median selected assets=6, median off-diagonal zero fraction=1.000
IS {"cagr": 0.10554020697015676, "ann_vol": 0.1565372107619541, "sharpe": 0.7195552440954105, "sharpe_excess": 0.674129478619541, "max_drawdown": -0.30827736940186135, "total_return": 2.162785526152029, "turnover": 4.91878635996581, "n_trades": 649}
OOS {"cagr": 0.13303788207125655, "ann_vol": 0.12867398509162084, "sharpe": 1.0352351106847726, "sharpe_excess": 0.6692002181978579, "max_drawdown": -0.13671431550830548, "total_return": 0.3651506006168519, "turnover": 5.217981415386672, "n_trades": 159}
FULL {"cagr": 0.11039666052861641, "ann_vol": 0.15192510235525775, "sharpe": 0.7655559297733754, "sharpe_excess": 0.6717944981851979, "max_drawdown": -0.30827736940186135, "total_return": 3.3176785606487345, "turnover": 4.97216547780794, "n_trades": 808}
BENCHMARK SPY {"is": {"cagr": 0.1349130845859361, "ann_vol": 0.16854482934095388, "sharpe": 0.8356665955531771, "sharpe_excess": 0.7935105900102551, "max_drawdown": -0.33648146118787936, "total_return": 3.273279526657217, "turnover": 0.10492722819655775, "n_trades": 46}, "oos": {"cagr": 0.2033959457269121, "ann_vol": 0.15470335459461748, "sharpe": 1.2739657205774573, "sharpe_excess": 0.9685866014671424, "max_drawdown": -0.18715032793572473, "total_return": 0.5862922300121698, "turnover": 0.012603445906780003, "n_trades": 10}, "full": {"cagr": 0.14683883339097492, "ann_vol": 0.16614429936372732, "sharpe": 0.9081317868770764, "sharpe_excess": 0.8223252829227881, "max_drawdown": -0.33648146118787936, "total_return": 5.778670109806427, "turnover": 0.08845582612894969, "n_trades": 56}}
RESULTS_JSON: {"strategy": "906_efficient_solution_of_portfolio_optimiza", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.10554020697015676, "ann_vol": 0.1565372107619541, "sharpe": 0.7195552440954105, "sharpe_excess": 0.674129478619541, "max_drawdown": -0.30827736940186135, "total_return": 2.162785526152029, "turnover": 4.91878635996581, "n_trades": 649}, "oos": {"cagr": 0.13303788207125655, "ann_vol": 0.12867398509162084, "sharpe": 1.0352351106847726, "sharpe_excess": 0.6692002181978579, "max_drawdown": -0.13671431550830548, "total_return": 0.3651506006168519, "turnover": 5.217981415386672, "n_trades": 159}, "full": {"cagr": 0.11039666052861641, "ann_vol": 0.15192510235525775, "sharpe": 0.7655559297733754, "sharpe_excess": 0.6717944981851979, "max_drawdown": -0.30827736940186135, "total_return": 3.3176785606487345, "turnover": 4.97216547780794, "n_trades": 808}, "benchmark": {"name": "SPY", "cagr": 0.14683883339097492, "ann_vol": 0.16614429936372732, "sharpe": 0.9081317868770764, "sharpe_excess": 0.8223252829227881, "max_drawdown": -0.33648146118787936, "total_return": 5.778670109806427, "turnover": 0.08845582612894969, "n_trades": 56, "is": {"cagr": 0.1349130845859361, "ann_vol": 0.16854482934095388, "sharpe": 0.8356665955531771, "sharpe_excess": 0.7935105900102551, "max_drawdown": -0.33648146118787936, "total_return": 3.273279526657217, "turnover": 0.10492722819655775, "n_trades": 46}, "oos": {"cagr": 0.2033959457269121, "ann_vol": 0.15470335459461748, "sharpe": 1.2739657205774573, "sharpe_excess": 0.9685866014671424, "max_drawdown": -0.18715032793572473, "total_return": 0.5862922300121698, "turnover": 0.012603445906780003, "n_trades": 10}, "full": {"cagr": 0.14683883339097492, "ann_vol": 0.16614429936372732, "sharpe": 0.9081317868770764, "sharpe_excess": 0.8223252829227881, "max_drawdown": -0.33648146118787936, "total_return": 5.778670109806427, "turnover": 0.08845582612894969, "n_trades": 56}}}
```
