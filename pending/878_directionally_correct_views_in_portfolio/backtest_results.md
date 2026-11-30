# backtest_results — 878_directionally_correct_views_in_portfolio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C156；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/878_directionally_correct_views_in_portfolio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:11:02 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/878_directionally_correct_views_in_portfolio/logs/run_20261128_051102.log
- 日志 sha256：784615151cc54c1541894ce58e93700236e49ea958c8b5698bde1e59a530fdcf
- 全样本 n_trades：511
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:03:17+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; forward ex-date total-return ratios
ROBUSTNESS (IS ONLY)
  confidence_020: {"cagr": 0.07216158713816712, "ann_vol": 0.14031677710402482, "sharpe": 0.5669965059952939, "sharpe_excess": 0.5336687675942, "max_drawdown": -0.2078333980701046, "total_return": 0.8700872533379864, "turnover": 7.885830618665239, "n_trades": 326}
  confidence_030: {"cagr": 0.0722777395179095, "ann_vol": 0.1402530179829492, "sharpe": 0.5679639301547244, "sharpe_excess": 0.53462330308286, "max_drawdown": -0.2023275559657226, "total_return": 0.8719081841744618, "turnover": 8.004011865681065, "n_trades": 314}
  momentum_231_sessions: {"cagr": 0.07294426212876792, "ann_vol": 0.1408616661231106, "sharpe": 0.5705333305067984, "sharpe_excess": 0.5373443141984494, "max_drawdown": -0.205530835702473, "total_return": 0.8823878135248411, "turnover": 7.880234821175487, "n_trades": 306}
  momentum_273_sessions: {"cagr": 0.07023387268291459, "ann_vol": 0.14035191222859617, "sharpe": 0.5540621338001622, "sharpe_excess": 0.5207426208579347, "max_drawdown": -0.21135528498878053, "total_return": 0.8400952910462418, "turnover": 7.996639917494971, "n_trades": 315}
  historical_mean_only: {"cagr": 0.07430069858019928, "ann_vol": 0.13881816752134044, "sharpe": 0.5859618664720918, "sharpe_excess": 0.5522597788801209, "max_drawdown": -0.21137282829067072, "total_return": 0.9038760121005203, "turnover": 7.496755772817509, "n_trades": 360}
  doubled_friction: {"cagr": 0.051050935831072675, "ann_vol": 0.14083598604081618, "sharpe": 0.42419899616374457, "sharpe_excess": 0.39108053051269764, "max_drawdown": -0.20934177652430563, "total_return": 0.5641220366801858, "turnover": 7.943028412473334, "n_trades": 318}
IS {"cagr": 0.0721837894918087, "ann_vol": 0.14031373680667578, "sharpe": 0.5671539303410275, "sharpe_excess": 0.5338265912372127, "max_drawdown": -0.20514841421012642, "total_return": 0.8704351998013606, "turnover": 7.953377556910943, "n_trades": 318}
BENCHMARK_IS SPY {"cagr": 0.13154067758012022, "ann_vol": 0.14294912780800137, "sharpe": 0.9363490043008132, "sharpe_excess": 0.9034091342881637, "max_drawdown": -0.19348907078014976, "total_return": 2.0351463095743396, "turnover": 0.11102984587999966, "n_trades": 1}
OOS {"cagr": 0.15332964360745893, "ann_vol": 0.23272205666536963, "sharpe": 0.729808000220111, "sharpe_excess": 0.6173084178590511, "max_drawdown": -0.3301577108283379, "total_return": 1.3482121992098444, "turnover": 6.477173568638455, "n_trades": 193}
BENCHMARK_OOS SPY {"cagr": 0.15034301268027028, "ann_vol": 0.20744354589605318, "sharpe": 0.7793240044371201, "sharpe_excess": 0.6530930252303805, "max_drawdown": -0.3371726392350436, "total_return": 1.3120575479509533, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.10391644754823681, "ann_vol": 0.18293805126219473, "sharpe": 0.6322660338806954, "sharpe_excess": 0.5597504603153081, "max_drawdown": -0.3301577108283379, "total_return": 3.3921787540050845, "turnover": 7.363209048343892, "n_trades": 511}
BENCHMARK_FULL SPY {"cagr": 0.13902046752167374, "ann_vol": 0.1716412832491771, "sharpe": 0.8446135798236312, "sharpe_excess": 0.7672049007151358, "max_drawdown": -0.3371726392350438, "total_return": 6.017432934186791, "turnover": 0.06664145574557774, "n_trades": 1}
LOOK_AHEAD_CHECK: lagged close windows, open-only sizing, split-adjusted bars, ex-date distributions, fixed parameters and IS-only variants
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "878_directionally_correct_views_in_portfolio", "data_range": {"start": "2011-01-03", "end": "2025-12-31", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.0721837894918087, "ann_vol": 0.14031373680667578, "sharpe": 0.5671539303410275, "sharpe_excess": 0.5338265912372127, "max_drawdown": -0.20514841421012642, "total_return": 0.8704351998013606, "turnover": 7.953377556910943, "n_trades": 318}, "oos": {"cagr": 0.15332964360745893, "ann_vol": 0.23272205666536963, "sharpe": 0.729808000220111, "sharpe_excess": 0.6173084178590511, "max_drawdown": -0.3301577108283379, "total_return": 1.3482121992098444, "turnover": 6.477173568638455, "n_trades": 193}, "full": {"cagr": 0.10391644754823681, "ann_vol": 0.18293805126219473, "sharpe": 0.6322660338806954, "sharpe_excess": 0.5597504603153081, "max_drawdown": -0.3301577108283379, "total_return": 3.3921787540050845, "turnover": 7.363209048343892, "n_trades": 511}, "benchmark": {"ticker": "SPY", "cagr": 0.13902046752167374, "ann_vol": 0.1716412832491771, "sharpe": 0.8446135798236312, "sharpe_excess": 0.7672049007151358, "max_drawdown": -0.3371726392350438, "total_return": 6.017432934186791, "turnover": 0.06664145574557774, "n_trades": 1}}
```
