# backtest_results — 775_semiparametric_dynamic_copula_models_for

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C315；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/775_semiparametric_dynamic_copula_models_for && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:49:03 CET；耗时：50s；退出码：0
- 日志路径：/workspace/investment-system/strategies/775_semiparametric_dynamic_copula_models_for/logs/run_20261127_194903.log
- 日志 sha256：6b7acd0b8235a7c531735d6ad88e94a42cf130adf3df2e7a6811292aa2626347
- 全样本 n_trades：266
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:43:31+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC; forward ex-date open reinvestment
ROBUSTNESS (IS only)
  lookback_225: {"cagr": 0.08032962917237385, "ann_vol": 0.18774577797284073, "sharpe": 0.5060910433322967, "sharpe_excess": 0.3798295865633232, "max_drawdown": -0.35650877187613894, "total_return": 0.5776429703604573, "turnover": 15.883529449451807, "n_trades": 209}
  lookback_275: {"cagr": 0.07992858281124415, "ann_vol": 0.18600772225526857, "sharpe": 0.5070636777073367, "sharpe_excess": 0.37962294731417073, "max_drawdown": -0.35695653662050886, "total_return": 0.5741902420799112, "turnover": 13.220113282087311, "n_trades": 209}
  sample_covariance: {"cagr": 0.06451336172405608, "ann_vol": 0.1875036294541246, "sharpe": 0.42786051828362204, "sharpe_excess": 0.30143079392060157, "max_drawdown": -0.35811530673155334, "total_return": 0.44614932471358015, "turnover": 13.529437404900658, "n_trades": 201}
  friction_2x: {"cagr": 0.07845249424441159, "ann_vol": 0.18771168469439703, "sharpe": 0.4968845976805382, "sharpe_excess": 0.3705906270658375, "max_drawdown": -0.35604535892344047, "total_return": 0.5615361615946981, "turnover": 13.679381767489868, "n_trades": 212}
IS strategy: {"cagr": 0.08095646316727456, "ann_vol": 0.18773192276699055, "sharpe": 0.5092071765534133, "sharpe_excess": 0.38292879907070787, "max_drawdown": -0.35592292816751436, "total_return": 0.5830521687119885, "turnover": 13.681395540702244, "n_trades": 212}
IS equal-weight benchmark: {"cagr": 0.07177684514586535, "ann_vol": 0.18604429437429687, "sharpe": 0.4662994578170696, "sharpe_excess": 0.338861861486984, "max_drawdown": -0.3489666268286016, "total_return": 0.5053575904352376, "turnover": 2.7525417267987295, "n_trades": 213}
OOS strategy: {"cagr": 0.1376125619607924, "ann_vol": 0.11679913958400331, "sharpe": 1.162310761016622, "sharpe_excess": 0.8355101121086344, "max_drawdown": -0.10611295427541623, "total_return": 0.21336529391902892, "turnover": 2.534606066521264, "n_trades": 54}
OOS equal-weight benchmark: {"cagr": 0.12987739290114164, "ann_vol": 0.11694466867943272, "sharpe": 1.1026468249584367, "sharpe_excess": 0.776421241975256, "max_drawdown": -0.09902827475707121, "total_return": 0.20101098244135018, "turnover": 0.3962442045500251, "n_trades": 54}
FULL strategy: {"cagr": 0.09220690597573578, "ann_vol": 0.17566013480605228, "sharpe": 0.5905415448491458, "sharpe_excess": 0.4390359250962669, "max_drawdown": -0.35592292816751436, "total_return": 0.9208205599783736, "turnover": 16.21600160722351, "n_trades": 266}
FULL equal-weight benchmark: {"cagr": 0.08330619415389884, "ann_vol": 0.17424291615800297, "sharpe": 0.5469648083782427, "sharpe_excess": 0.3942224274553825, "max_drawdown": -0.3489666268286016, "total_return": 0.8079509986141693, "turnover": 3.1487859313487547, "n_trades": 267}
FIRST_SIGNAL: 2019-05-31 close
FIRST_FILL: 2019-06-03 open
PARAM_COMBOS_TRIED: 5
状态: 已回测，待审查
RESULTS_JSON: {"strategy": "775_semiparametric_dynamic_copula_models_for", "data_range": {"start": "2019-06-03", "end": "2026-10-30"}, "is": {"cagr": 0.08095646316727456, "ann_vol": 0.18773192276699055, "sharpe": 0.5092071765534133, "sharpe_excess": 0.38292879907070787, "max_drawdown": -0.35592292816751436, "total_return": 0.5830521687119885, "turnover": 13.681395540702244, "n_trades": 212}, "oos": {"cagr": 0.1376125619607924, "ann_vol": 0.11679913958400331, "sharpe": 1.162310761016622, "sharpe_excess": 0.8355101121086344, "max_drawdown": -0.10611295427541623, "total_return": 0.21336529391902892, "turnover": 2.534606066521264, "n_trades": 54}, "full": {"cagr": 0.09220690597573578, "ann_vol": 0.17566013480605228, "sharpe": 0.5905415448491458, "sharpe_excess": 0.4390359250962669, "max_drawdown": -0.35592292816751436, "total_return": 0.9208205599783736, "turnover": 16.21600160722351, "n_trades": 266}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.08330619415389884, "ann_vol": 0.17424291615800297, "sharpe": 0.5469648083782427, "sharpe_excess": 0.3942224274553825, "max_drawdown": -0.3489666268286016, "total_return": 0.8079509986141693, "turnover": 3.1487859313487547, "n_trades": 267, "is": {"cagr": 0.07177684514586535, "ann_vol": 0.18604429437429687, "sharpe": 0.4662994578170696, "sharpe_excess": 0.338861861486984, "max_drawdown": -0.3489666268286016, "total_return": 0.5053575904352376, "turnover": 2.7525417267987295, "n_trades": 213}, "oos": {"cagr": 0.12987739290114164, "ann_vol": 0.11694466867943272, "sharpe": 1.1026468249584367, "sharpe_excess": 0.776421241975256, "max_drawdown": -0.09902827475707121, "total_return": 0.20101098244135018, "turnover": 0.3962442045500251, "n_trades": 54}, "full": {"cagr": 0.08330619415389884, "ann_vol": 0.17424291615800297, "sharpe": 0.5469648083782427, "sharpe_excess": 0.3942224274553825, "max_drawdown": -0.3489666268286016, "total_return": 0.8079509986141693, "turnover": 3.1487859313487547, "n_trades": 267}}}
```
