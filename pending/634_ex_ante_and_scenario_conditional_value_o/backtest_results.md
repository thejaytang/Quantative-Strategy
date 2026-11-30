# backtest_results — 634_ex_ante_and_scenario_conditional_value_o

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C220；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/634_ex_ante_and_scenario_conditional_value_o && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:57:51 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/634_ex_ante_and_scenario_conditional_value_o/logs/run_20261127_185751.log
- 日志 sha256：e538a715cd49657a50a8d5591341766d11dbc0ca0f4d16b4196676c4d6f6e552
- 全样本 n_trades：615
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:55:17.071625+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close
FRED_VINTAGE_DIFFERENCES: 440
MACRO_CALIBRATION: 65 intervals ending 2012-12-04
ROBUSTNESS (IS only)
  lookback_45: {"cagr": 0.022370534049294344, "ann_vol": 0.08357790725641065, "sharpe": 0.30658118846706595, "sharpe_excess": 0.23408959968802281, "max_drawdown": -0.1492982774992463, "total_return": 0.16729872777276955, "turnover": 67.93403705389989, "n_trades": 328}
  lookback_75: {"cagr": 0.009356969181995467, "ann_vol": 0.08198079122333604, "sharpe": 0.15467808334908373, "sharpe_excess": 0.0806324239682141, "max_drawdown": -0.20904543661778308, "total_return": 0.0672874444884426, "turnover": 57.43565825335452, "n_trades": 316}
  price_only: {"cagr": 0.009725648654131946, "ann_vol": 0.08323627365053493, "sharpe": 0.15797638706438089, "sharpe_excess": 0.08508200104813275, "max_drawdown": -0.2319749125583569, "total_return": 0.07001621006327419, "turnover": 62.662834366129125, "n_trades": 328}
  fixed_belief: {"cagr": 0.031249784026783578, "ann_vol": 0.05312110627275382, "sharpe": 0.6058673599414811, "sharpe_excess": 0.4919016533251094, "max_drawdown": -0.1267436242994281, "total_return": 0.24005523975722043, "turnover": 10.354554881042496, "n_trades": 422}
  higher_friction: {"cagr": 0.004198365509909596, "ann_vol": 0.08262563541451794, "sharpe": 0.09209070512547579, "sharpe_excess": 0.018577924024045903, "max_drawdown": -0.24089334103835258, "total_return": 0.02972707163326671, "turnover": 61.89232710438336, "n_trades": 327}
LOOK_AHEAD_CHECK: lagged open sizing; archived FRED cutoffs; adjusted price ratios; frozen presample fit and IS-only variants
IS: {"cagr": 0.013137888245505769, "ann_vol": 0.08245371843936727, "sharpe": 0.19960042922108942, "sharpe_excess": 0.12606631988378827, "max_drawdown": -0.22525676845142328, "total_return": 0.09555682826644096, "turnover": 61.91631555946615, "n_trades": 327}
OOS: {"cagr": 0.11898480112028698, "ann_vol": 0.10982745500773637, "sharpe": 1.0788656223276296, "sharpe_excess": 0.8413625466691717, "max_drawdown": -0.13645943418952855, "total_return": 0.959612219226865, "turnover": 51.68680741052832, "n_trades": 288}
FULL: {"cagr": 0.060645606534140306, "ann_vol": 0.09608976239000364, "sharpe": 0.6609522985553189, "sharpe_excess": 0.5019347309229507, "max_drawdown": -0.22525676845142328, "total_return": 1.146866547528362, "turnover": 113.60312296999447, "n_trades": 615}
BENCHMARK: {"name": "SPY buy and hold", "is": {"cagr": 0.14282631786004196, "ann_vol": 0.1278154889074357, "sharpe": 1.1087997652693813, "sharpe_excess": 1.0611142954188235, "max_drawdown": -0.19348896250293635, "total_return": 1.5433227205289444, "turnover": 0.999000999000998, "n_trades": 1}, "oos": {"cagr": 0.1503429990460472, "ann_vol": 0.20744340545455695, "sharpe": 0.779324332633295, "sharpe_excess": 0.653093502546865, "max_drawdown": -0.33717263786002827, "total_return": 1.3120573839665806, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14628660420283834, "ann_vol": 0.16923049803529358, "sharpe": 0.8917964586209354, "sharpe_excess": 0.8010173963957591, "max_drawdown": -0.33717263786002827, "total_return": 4.880308075808947, "turnover": 0.999000999000998, "n_trades": 1}}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "634_ex_ante_and_scenario_conditional_value_o", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.013137888245505769, "ann_vol": 0.08245371843936727, "sharpe": 0.19960042922108942, "sharpe_excess": 0.12606631988378827, "max_drawdown": -0.22525676845142328, "total_return": 0.09555682826644096, "turnover": 61.91631555946615, "n_trades": 327}, "oos": {"cagr": 0.11898480112028698, "ann_vol": 0.10982745500773637, "sharpe": 1.0788656223276296, "sharpe_excess": 0.8413625466691717, "max_drawdown": -0.13645943418952855, "total_return": 0.959612219226865, "turnover": 51.68680741052832, "n_trades": 288}, "full": {"cagr": 0.060645606534140306, "ann_vol": 0.09608976239000364, "sharpe": 0.6609522985553189, "sharpe_excess": 0.5019347309229507, "max_drawdown": -0.22525676845142328, "total_return": 1.146866547528362, "turnover": 113.60312296999447, "n_trades": 615}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.14282631786004196, "ann_vol": 0.1278154889074357, "sharpe": 1.1087997652693813, "sharpe_excess": 1.0611142954188235, "max_drawdown": -0.19348896250293635, "total_return": 1.5433227205289444, "turnover": 0.999000999000998, "n_trades": 1}, "oos": {"cagr": 0.1503429990460472, "ann_vol": 0.20744340545455695, "sharpe": 0.779324332633295, "sharpe_excess": 0.653093502546865, "max_drawdown": -0.33717263786002827, "total_return": 1.3120573839665806, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14628660420283834, "ann_vol": 0.16923049803529358, "sharpe": 0.8917964586209354, "sharpe_excess": 0.8010173963957591, "max_drawdown": -0.33717263786002827, "total_return": 4.880308075808947, "turnover": 0.999000999000998, "n_trades": 1}}}
```
