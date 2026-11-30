# backtest_results — 644_penalize_the_common_trade_a_collision_aw

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C225；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/644_penalize_the_common_trade_a_collision_aw && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:56:38 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/644_penalize_the_common_trade_a_collision_aw/logs/run_20261127_185638.log
- 日志 sha256：44e737d0159efeb265c2c147e31e2c63e12a37c7a8a7fda705f0e7b387a0d79e
- 全样本 n_trades：2487
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/644_penalize_the_common_trade_a_collision_aw/strategy.py:52: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  prices = pd.read_csv(StringIO(payload), header=[0, 1], index_col=0,
DATA_FETCHED_AT: 2026-11-27T17:55:00+00:00
DATA_SHA256: 34066e47383058a00be8fd8b3cce06fd37e71ad9276416293bfce7a5f14fab14
PRICE_ADJUSTMENT: yfinance split-normalized Open/Close, ex-date open distribution reinvestment
ROBUSTNESS (IS only)
  penalty_050: {"cagr": 0.05062558831739117, "ann_vol": 0.10746030695693974, "sharpe": 0.5134701812620103, "sharpe_excess": 0.48434301034752486, "max_drawdown": -0.16075483056432138, "total_return": 0.4115954921167857, "turnover": 10.303316043656272, "n_trades": 1198}
  penalty_100: {"cagr": 0.02458086762292755, "ann_vol": 0.08366960795727665, "sharpe": 0.33212580105773326, "sharpe_excess": 0.29471042107326334, "max_drawdown": -0.19585576628295764, "total_return": 0.18471651420833335, "turnover": 9.85240766324349, "n_trades": 1193}
  pc2_placebo: {"cagr": 0.07070869710225258, "ann_vol": 0.12198912098331667, "sharpe": 0.6212700063084016, "sharpe_excess": 0.5952422704274661, "max_drawdown": -0.20131907192280896, "total_return": 0.6110558477130872, "turnover": 8.299932973934496, "n_trades": 1177}
  double_friction: {"cagr": 0.030939537099902603, "ann_vol": 0.09403517609357581, "sharpe": 0.3711470363585352, "sharpe_excess": 0.3378480418609625, "max_drawdown": -0.157683714678712, "total_return": 0.23700029795427424, "turnover": 10.7899487228614, "n_trades": 1203}
LOOK_AHEAD_CHECK: completed-week close signal, lagged open sizing, session-timed prices and ex-date actions, split-normalized returns, exact IS prefix match
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.042133746577326825, "ann_vol": 0.09387310879499436, "sharpe": 0.4866860202652146, "sharpe_excess": 0.4532947474405986, "max_drawdown": -0.15254028297162403, "total_return": 0.3338549122786456, "turnover": 10.791561088965501, "n_trades": 1203}
IS BENCHMARK: {"cagr": 0.03439634844024608, "ann_vol": 0.11715940105633234, "sharpe": 0.3475283994200842, "sharpe_excess": 0.32073036403517, "max_drawdown": -0.26852384108345595, "total_return": 0.2662441238692945, "turnover": 12.128095414901823, "n_trades": 1217}
OOS: {"cagr": 0.0984620790900037, "ann_vol": 0.1266996115308772, "sharpe": 0.8048495274188676, "sharpe_excess": 0.5991790548960257, "max_drawdown": -0.1744467460120408, "total_return": 1.0308054359101417, "turnover": 9.28659584522116, "n_trades": 1284}
OOS BENCHMARK: {"cagr": 0.12893120489094878, "ann_vol": 0.1416299724746376, "sharpe": 0.9274950806432054, "sharpe_excess": 0.7434992869370719, "max_drawdown": -0.21463750736675524, "total_return": 1.4963476066951995, "turnover": 12.989621117983969, "n_trades": 1326}
FULL: {"cagr": 0.07102042814598675, "ann_vol": 0.11212812424485759, "sharpe": 0.6681850829525227, "sharpe_excess": 0.5340861624195289, "max_drawdown": -0.17444674601204058, "total_return": 1.7087998065709464, "turnover": 10.009883786135449, "n_trades": 2487}
FULL BENCHMARK: {"cagr": 0.0824653623841709, "ann_vol": 0.1304572465015471, "sharpe": 0.6729949846798922, "sharpe_excess": 0.5577113011342669, "max_drawdown": -0.26852384108345595, "total_return": 2.1609854881129915, "turnover": 12.575570923524547, "n_trades": 2543}
RESULTS_JSON: {"strategy": "644_penalize_the_common_trade_a_collision_aw", "data_range": {"warmup_start": "2009-01-02", "start": "2012-01-03", "is_end": "2018-12-28", "oos_start": "2018-12-31", "end": "2026-07-24"}, "is": {"cagr": 0.042133746577326825, "ann_vol": 0.09387310879499436, "sharpe": 0.4866860202652146, "sharpe_excess": 0.4532947474405986, "max_drawdown": -0.15254028297162403, "total_return": 0.3338549122786456, "turnover": 10.791561088965501, "n_trades": 1203}, "oos": {"cagr": 0.0984620790900037, "ann_vol": 0.1266996115308772, "sharpe": 0.8048495274188676, "sharpe_excess": 0.5991790548960257, "max_drawdown": -0.1744467460120408, "total_return": 1.0308054359101417, "turnover": 9.28659584522116, "n_trades": 1284}, "full": {"cagr": 0.07102042814598675, "ann_vol": 0.11212812424485759, "sharpe": 0.6681850829525227, "sharpe_excess": 0.5340861624195289, "max_drawdown": -0.17444674601204058, "total_return": 1.7087998065709464, "turnover": 10.009883786135449, "n_trades": 2487}, "benchmark": {"name": "Unpenalized top-three cross-asset momentum", "is": {"cagr": 0.03439634844024608, "ann_vol": 0.11715940105633234, "sharpe": 0.3475283994200842, "sharpe_excess": 0.32073036403517, "max_drawdown": -0.26852384108345595, "total_return": 0.2662441238692945, "turnover": 12.128095414901823, "n_trades": 1217}, "oos": {"cagr": 0.12893120489094878, "ann_vol": 0.1416299724746376, "sharpe": 0.9274950806432054, "sharpe_excess": 0.7434992869370719, "max_drawdown": -0.21463750736675524, "total_return": 1.4963476066951995, "turnover": 12.989621117983969, "n_trades": 1326}, "full": {"cagr": 0.0824653623841709, "ann_vol": 0.1304572465015471, "sharpe": 0.6729949846798922, "sharpe_excess": 0.5577113011342669, "max_drawdown": -0.26852384108345595, "total_return": 2.1609854881129915, "turnover": 12.575570923524547, "n_trades": 2543}}}
```
