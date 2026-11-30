# backtest_results — 748_performance_evaluation_of_equal_weight_p

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C297；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/748_performance_evaluation_of_equal_weight_p && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:39:41 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/748_performance_evaluation_of_equal_weight_p/logs/run_20261127_193941.log
- 日志 sha256：98fe96d3ab48c38872c0fb0d282eff7a87684be6443a19c79359a6cb9c3e4815
- 全样本 n_trades：67
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:37:13+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; total return with ex-date open reinvestment
ROBUSTNESS (IS ONLY)
IS default: {"cagr": 0.1135614332447139, "ann_vol": 0.2114532969307062, "sharpe": 0.6144072254905542, "sharpe_excess": 0.5629396403007769, "max_drawdown": -0.4904137820924195, "total_return": 1.9280985653291487, "turnover": 0.6958433445912655, "n_trades": 27}
IS lookback_sessions=1134: {"cagr": 0.10623401141568456, "ann_vol": 0.2021531854690935, "sharpe": 0.6005582919979401, "sharpe_excess": 0.5467223416285174, "max_drawdown": -0.4888874468399581, "total_return": 1.7412464359280087, "turnover": 0.6515611880875865, "n_trades": 32}
IS lookback_sessions=1386: {"cagr": 0.09843608886720512, "ann_vol": 0.22722431008811828, "sharpe": 0.5269820905185391, "sharpe_excess": 0.4790848339368533, "max_drawdown": -0.5268805472278709, "total_return": 1.5542447940207014, "turnover": 0.573743034533546, "n_trades": 26}
IS extra_cost_bps=10: {"cagr": 0.11278660010707497, "ann_vol": 0.21142123073828917, "sharpe": 0.6111758090194014, "sharpe_excess": 0.5597002785570283, "max_drawdown": -0.4907130710711004, "total_return": 1.9078121779713215, "turnover": 0.6955274003476206, "n_trades": 27}
MAX_SHARPE IS: {"cagr": 0.1135614332447139, "ann_vol": 0.2114532969307062, "sharpe": 0.6144072254905542, "sharpe_excess": 0.5629396403007769, "max_drawdown": -0.4904137820924195, "total_return": 1.9280985653291487, "turnover": 0.6958433445912655, "n_trades": 27}
MAX_SHARPE OOS: {"cagr": 0.14958309298674188, "ann_vol": 0.2152872019104743, "sharpe": 0.7553714624498865, "sharpe_excess": 0.6552865819303182, "max_drawdown": -0.32546294640116147, "total_return": 3.0175588059453773, "turnover": 0.6041701887795303, "n_trades": 40}
MAX_SHARPE FULL: {"cagr": 0.13141817867072625, "ann_vol": 0.2133589922725881, "sharpe": 0.6855130355838291, "sharpe_excess": 0.6095325763747372, "max_drawdown": -0.4904137820924195, "total_return": 10.763808175814113, "turnover": 0.6500340991707323, "n_trades": 67}
MIN_CASH MAX_SHARPE: 0
MINIMUM_VARIANCE IS: {"cagr": 0.105394573631171, "ann_vol": 0.14056104485954063, "sharpe": 0.7833375755267905, "sharpe_excess": 0.705846213299224, "max_drawdown": -0.35292029136688463, "total_return": 1.7205406509111358, "turnover": 0.24569197514367927, "n_trades": 30}
MINIMUM_VARIANCE OOS: {"cagr": 0.08073134722136377, "ann_vol": 0.1490124041365334, "sharpe": 0.5958090422497655, "sharpe_excess": 0.45113393063513657, "max_drawdown": -0.31824509980587223, "total_return": 1.169575073358252, "turnover": 0.24917120311799779, "n_trades": 52}
MINIMUM_VARIANCE FULL: {"cagr": 0.09300075065103308, "ann_vol": 0.14483301472279841, "sharpe": 0.6866611239046008, "sharpe_excess": 0.5746464272668673, "max_drawdown": -0.35292029136688463, "total_return": 4.9024171822746325, "turnover": 0.24743055179393503, "n_trades": 82}
MIN_CASH MINIMUM_VARIANCE: 0
EQUAL_WEIGHT IS: {"cagr": 0.07742453089271928, "ann_vol": 0.19687635255831798, "sharpe": 0.4774164541694213, "sharpe_excess": 0.4221092521321396, "max_drawdown": -0.5292616785912017, "total_return": 1.106119629695355, "turnover": 0.17158417061226036, "n_trades": 90}
EQUAL_WEIGHT OOS: {"cagr": 0.12841908323938567, "ann_vol": 0.16966063355170277, "sharpe": 0.7974650337527184, "sharpe_excess": 0.6703962590356856, "max_drawdown": -0.3621112115438042, "total_return": 2.337758613469505, "turnover": 0.092453199405391, "n_trades": 90}
EQUAL_WEIGHT FULL: {"cagr": 0.10261184283268432, "ann_vol": 0.18376742911876764, "sharpe": 0.6237933538463191, "sharpe_excess": 0.5355329210865564, "max_drawdown": -0.5292616785912017, "total_return": 6.029718935012916, "turnover": 0.13204227802349677, "n_trades": 180}
MIN_CASH EQUAL_WEIGHT: 0
LOOK_AHEAD_CHECK: year-end close window, lagged open fills, lagged ^IRX, split-adjusted prices and ex-date actions, exact truncated-IS match
PARAM_COMBOS_TRIED: 6
确有交易，已回测，待审阅
RESULTS_JSON: {"strategy": "748_ performance_evaluation_of_equal_weight_p", "data_range": {"start": "2006-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.1135614332447139, "ann_vol": 0.2114532969307062, "sharpe": 0.6144072254905542, "sharpe_excess": 0.5629396403007769, "max_drawdown": -0.4904137820924195, "total_return": 1.9280985653291487, "turnover": 0.6958433445912655, "n_trades": 27}, "oos": {"cagr": 0.14958309298674188, "ann_vol": 0.2152872019104743, "sharpe": 0.7553714624498865, "sharpe_excess": 0.6552865819303182, "max_drawdown": -0.32546294640116147, "total_return": 3.0175588059453773, "turnover": 0.6041701887795303, "n_trades": 40}, "full": {"cagr": 0.13141817867072625, "ann_vol": 0.2133589922725881, "sharpe": 0.6855130355838291, "sharpe_excess": 0.6095325763747372, "max_drawdown": -0.4904137820924195, "total_return": 10.763808175814113, "turnover": 0.6500340991707323, "n_trades": 67}, "benchmark": {"cagr": 0.10261184283268432, "ann_vol": 0.18376742911876764, "sharpe": 0.6237933538463191, "sharpe_excess": 0.5355329210865564, "max_drawdown": -0.5292616785912017, "total_return": 6.029718935012916, "turnover": 0.13204227802349677, "n_trades": 180}}
```
