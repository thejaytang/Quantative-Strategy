# backtest_results — 647_penalize_the_common_trade_a_collision_aw

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C225；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/647_penalize_the_common_trade_a_collision_aw && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:58:00 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/647_penalize_the_common_trade_a_collision_aw/logs/run_20261127_185800.log
- 日志 sha256：9df76639dd5f4c2bf2eb91bab7dd3f033038cccd71b678c202931957c9e69512
- 全样本 n_trades：2488
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:55:49+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted daily open and close
DATA_SHA256: aa5592383db96ced225dbca65a54e56694eaa45958e1c5d34edc8059cd1b2f20
ROBUSTNESS (IS ONLY)
  penalty=0.5: {"cagr": 0.06349302395865686, "ann_vol": 0.10493543121940893, "sharpe": 0.6392889335601736, "sharpe_excess": 0.5891130509745968, "max_drawdown": -0.160763503482641, "total_return": 0.6347554891521436, "turnover": 10.213908300096856, "n_trades": 1371}
  penalty=1: {"cagr": 0.04106181851717783, "ann_vol": 0.08394439441820349, "sharpe": 0.521430802648679, "sharpe_excess": 0.4586957786489877, "max_drawdown": -0.19588869597673209, "total_return": 0.37890626655274495, "turnover": 9.48743568429785, "n_trades": 1362}
  covariance_weeks=78: {"cagr": 0.05268540124625565, "ann_vol": 0.09632389133902665, "sharpe": 0.5813582200047586, "sharpe_excess": 0.5267351249649835, "max_drawdown": -0.1630931264934452, "total_return": 0.5067279863509855, "turnover": 10.312075040358199, "n_trades": 1372}
  covariance_weeks=130: {"cagr": 0.04485559187146171, "ann_vol": 0.09131786802808922, "sharpe": 0.5262627320861667, "sharpe_excess": 0.46858027079595743, "max_drawdown": -0.18237795209896823, "total_return": 0.41954018115378156, "turnover": 11.307834675317949, "n_trades": 1384}
  cost_bps=15: {"cagr": 0.04831543440964947, "ann_vol": 0.0929428126563026, "sharpe": 0.5542628434953036, "sharpe_excess": 0.4976123043629482, "max_drawdown": -0.157690113646612, "total_return": 0.45750673533999087, "turnover": 10.225370284867386, "n_trades": 1371}
  trailing_volatility_penalty: {"cagr": 0.04586235570592412, "ann_vol": 0.09134528594630599, "sharpe": 0.5367668057410605, "sharpe_excess": 0.47910410406822546, "max_drawdown": -0.20333880819888328, "total_return": 0.43049759601056414, "turnover": 10.539825788748875, "n_trades": 1375}
IS: {"cagr": 0.05909948342178173, "ann_vol": 0.092789960346745, "sharpe": 0.665341157860709, "sharpe_excess": 0.6085761583826217, "max_drawdown": -0.1525467197103627, "total_return": 0.5816057242956194, "turnover": 10.226988391636421, "n_trades": 1371}
BENCHMARK IS (unpenalized momentum): {"cagr": 0.049058676501521514, "ann_vol": 0.11405522046542596, "sharpe": 0.4772423292959427, "sharpe_excess": 0.43098439288218254, "max_drawdown": -0.2685190233330499, "total_return": 0.4657776159284983, "turnover": 12.729710332033369, "n_trades": 1401}
OOS: {"cagr": 0.0917026590295813, "ann_vol": 0.13184675367780652, "sharpe": 0.73165251368857, "sharpe_excess": 0.5270763203241077, "max_drawdown": -0.17444901180480643, "total_return": 0.7749677670516466, "turnover": 9.850308299638053, "n_trades": 1117}
BENCHMARK OOS (unpenalized momentum): {"cagr": 0.12471695439306796, "ann_vol": 0.14803939086367027, "sharpe": 0.8683547142001181, "sharpe_excess": 0.6861124649907347, "max_drawdown": -0.21464811345067303, "total_return": 1.1567837257318723, "turnover": 12.387387393533272, "n_trades": 1142}
FULL: {"cagr": 0.07365754220534426, "ann_vol": 0.11206249619689955, "sharpe": 0.6904587545288727, "sharpe_excess": 0.5562617846796062, "max_drawdown": -0.17444901180480588, "total_return": 1.8072991808090864, "turnover": 10.057379432179234, "n_trades": 2488}
BENCHMARK FULL (unpenalized momentum): {"cagr": 0.08247431734897881, "ann_vol": 0.1304596168848711, "sharpe": 0.6730485489271568, "sharpe_excess": 0.557742235686038, "max_drawdown": -0.2685190233330499, "total_return": 2.161365307576628, "turnover": 12.575571478850812, "n_trades": 2543}
PARAM_COMBOS_TRIED: 8
已回测 | pending review
RESULTS_JSON: {"strategy": "647_penalize_the_common_trade_a_collision_aw", "data_range": {"start": "2012-01-03", "is_end": "2019-12-31", "oos_start": "2020-01-02", "end": "2026-07-24"}, "is": {"cagr": 0.05909948342178173, "ann_vol": 0.092789960346745, "sharpe": 0.665341157860709, "sharpe_excess": 0.6085761583826217, "max_drawdown": -0.1525467197103627, "total_return": 0.5816057242956194, "turnover": 10.226988391636421, "n_trades": 1371}, "oos": {"cagr": 0.0917026590295813, "ann_vol": 0.13184675367780652, "sharpe": 0.73165251368857, "sharpe_excess": 0.5270763203241077, "max_drawdown": -0.17444901180480643, "total_return": 0.7749677670516466, "turnover": 9.850308299638053, "n_trades": 1117}, "full": {"cagr": 0.07365754220534426, "ann_vol": 0.11206249619689955, "sharpe": 0.6904587545288727, "sharpe_excess": 0.5562617846796062, "max_drawdown": -0.17444901180480588, "total_return": 1.8072991808090864, "turnover": 10.057379432179234, "n_trades": 2488}, "benchmark": {"name": "unpenalized_momentum", "cagr": 0.08247431734897881, "ann_vol": 0.1304596168848711, "sharpe": 0.6730485489271568, "sharpe_excess": 0.557742235686038, "max_drawdown": -0.2685190233330499, "total_return": 2.161365307576628, "turnover": 12.575571478850812, "n_trades": 2543, "is": {"cagr": 0.049058676501521514, "ann_vol": 0.11405522046542596, "sharpe": 0.4772423292959427, "sharpe_excess": 0.43098439288218254, "max_drawdown": -0.2685190233330499, "total_return": 0.4657776159284983, "turnover": 12.729710332033369, "n_trades": 1401}, "oos": {"cagr": 0.12471695439306796, "ann_vol": 0.14803939086367027, "sharpe": 0.8683547142001181, "sharpe_excess": 0.6861124649907347, "max_drawdown": -0.21464811345067303, "total_return": 1.1567837257318723, "turnover": 12.387387393533272, "n_trades": 1142}, "full": {"cagr": 0.08247431734897881, "ann_vol": 0.1304596168848711, "sharpe": 0.6730485489271568, "sharpe_excess": 0.557742235686038, "max_drawdown": -0.2685190233330499, "total_return": 2.161365307576628, "turnover": 12.575571478850812, "n_trades": 2543}}}
```
