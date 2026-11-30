# backtest_results — 557_entropy_guided_multiplicative_updates_kl

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C174；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/557_entropy_guided_multiplicative_updates_kl && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:15:50 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/557_entropy_guided_multiplicative_updates_kl/logs/run_20261127_101550.log
- 日志 sha256：070e235eae8ffb63d7eeef3a03035a2932139c4e50248297672559401ef3bade
- 全样本 n_trades：1452
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:12:27.598743+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True split- and distribution-adjusted closes (total-return basis)
Execution at close after 1 session(s) | cost 3 bps plus slippage 5 bps per side | excess Sharpe reference BIL
ROBUSTNESS (IS only)
  lookback_sessions=210 | {"cagr": 0.10022860660122368, "ann_vol": 0.13113288579795013, "sharpe": 0.7942109593404938, "sharpe_excess": 0.7268329075644456, "max_drawdown": -0.20848150217251216, "total_return": 0.6109625101364189, "turnover": 3.033527746713017, "n_trades": 660}
  lookback_sessions=294 | {"cagr": 0.10081950575360166, "ann_vol": 0.13115527625609916, "sharpe": 0.7981905832588043, "sharpe_excess": 0.7308069748922709, "max_drawdown": -0.20835704380970843, "total_return": 0.6152862696960075, "turnover": 2.710162012292878, "n_trades": 660}
  tilt_fraction=0.3 | {"cagr": 0.10073885004163241, "ann_vol": 0.1304749145484936, "sharpe": 0.8011086277177447, "sharpe_excess": 0.7333959679137351, "max_drawdown": -0.20543780624349173, "total_return": 0.6146955450367675, "turnover": 2.680255672435456, "n_trades": 660}
  tilt_fraction=0.5 | {"cagr": 0.1017297134431614, "ann_vol": 0.13192414566872465, "sharpe": 0.8005755521543781, "sharpe_excess": 0.7335773443905257, "max_drawdown": -0.21126835380790288, "total_return": 0.6219646438877164, "turnover": 3.195663353047842, "n_trades": 660}
  cost_bps=6, slippage_bps=10 | {"cagr": 0.10072811546934535, "ann_vol": 0.1311894804734787, "sharpe": 0.797385007803566, "sharpe_excess": 0.7300286653412321, "max_drawdown": -0.20847577419010588, "total_return": 0.6146169377613626, "turnover": 2.9320211824457227, "n_trades": 660}
OFFICIAL 557_entropy_guided_multiplicative_updates_kl | 2015-01-02 to 2025-12-31 | IS cutoff 2019-12-31 | lookback_sessions=252, tilt_fraction=0.4
  IS strategy | {"cagr": 0.10124552255595276, "ann_vol": 0.13119018253388623, "sharpe": 0.8009649299273169, "sharpe_excess": 0.7336063067248887, "max_drawdown": -0.2084087067073639, "total_return": 0.6184092963466312, "turnover": 2.9328159684792228, "n_trades": 660}
  IS SPY buy and hold | {"cagr": 0.11573860369176892, "ann_vol": 0.13422261403455202, "sharpe": 0.8833290951149998, "sharpe_excess": 0.8175431456383346, "max_drawdown": -0.19348934220420755, "total_return": 0.7275666760471697, "turnover": 0.9992006394884093, "n_trades": 1}
  OOS strategy | {"cagr": 0.11791988768941253, "ann_vol": 0.20969018869894285, "sharpe": 0.6369925115564978, "sharpe_excess": 0.5121176472723846, "max_drawdown": -0.3706208390273411, "total_return": 0.9484787337794403, "turnover": 3.059095694762441, "n_trades": 792}
  OOS SPY buy and hold | {"cagr": 0.15034299904604786, "ann_vol": 0.20744344538604956, "sharpe": 0.7793242237354663, "sharpe_excess": 0.6530928329365586, "max_drawdown": -0.3371727532114974, "total_return": 1.312057383966588, "turnover": 0.0, "n_trades": 0}
  FULL strategy | {"cagr": 0.11030517300873877, "ann_vol": 0.1782971676506446, "sharpe": 0.676469089428272, "sharpe_excess": 0.5738572241579801, "max_drawdown": -0.3706208390273409, "total_return": 2.1534360964823525, "turnover": 5.991911663241664, "n_trades": 1452}
  FULL SPY buy and hold | {"cagr": 0.1344735336902041, "ann_vol": 0.17789324477584348, "sharpe": 0.79858070860083, "sharpe_excess": 0.6957546758367708, "max_drawdown": -0.3371727532114972, "total_return": 2.994233289649487, "turnover": 0.9992006394884093, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "557_entropy_guided_multiplicative_updates_kl", "data_range": "2015-01-02 to 2025-12-31", "is": {"cagr": 0.10124552255595276, "ann_vol": 0.13119018253388623, "sharpe": 0.8009649299273169, "sharpe_excess": 0.7336063067248887, "max_drawdown": -0.2084087067073639, "total_return": 0.6184092963466312, "turnover": 2.9328159684792228, "n_trades": 660}, "oos": {"cagr": 0.11791988768941253, "ann_vol": 0.20969018869894285, "sharpe": 0.6369925115564978, "sharpe_excess": 0.5121176472723846, "max_drawdown": -0.3706208390273411, "total_return": 0.9484787337794403, "turnover": 3.059095694762441, "n_trades": 792}, "full": {"cagr": 0.11030517300873877, "ann_vol": 0.1782971676506446, "sharpe": 0.676469089428272, "sharpe_excess": 0.5738572241579801, "max_drawdown": -0.3706208390273409, "total_return": 2.1534360964823525, "turnover": 5.991911663241664, "n_trades": 1452}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.11573860369176892, "ann_vol": 0.13422261403455202, "sharpe": 0.8833290951149998, "sharpe_excess": 0.8175431456383346, "max_drawdown": -0.19348934220420755, "total_return": 0.7275666760471697, "turnover": 0.9992006394884093, "n_trades": 1}, "oos": {"cagr": 0.15034299904604786, "ann_vol": 0.20744344538604956, "sharpe": 0.7793242237354663, "sharpe_excess": 0.6530928329365586, "max_drawdown": -0.3371727532114974, "total_return": 1.312057383966588, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1344735336902041, "ann_vol": 0.17789324477584348, "sharpe": 0.79858070860083, "sharpe_excess": 0.6957546758367708, "max_drawdown": -0.3371727532114972, "total_return": 2.994233289649487, "turnover": 0.9992006394884093, "n_trades": 1}}}
```
