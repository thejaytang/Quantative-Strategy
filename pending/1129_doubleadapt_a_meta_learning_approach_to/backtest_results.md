# backtest_results — 1129_doubleadapt_a_meta_learning_approach_to

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C589；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1129_doubleadapt_a_meta_learning_approach_to && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:35:29 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1129_doubleadapt_a_meta_learning_approach_to/logs/run_20261129_153529.log
- 日志 sha256：f547e9ef6027adc3f931a11e5e9ee41afbd1da656d72dfc7604c25910c8286ff
- 全样本 n_trades：4588
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:29:28.040515+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus forward ex-date total-return factors
ROBUSTNESS: IS only, fixed default plus prespecified alternatives
  default: {"cagr": 0.1153349144835718, "ann_vol": 0.16219876942398817, "sharpe": 0.7544035286414179, "sharpe_excess": 0.6846318952705039, "max_drawdown": -0.2126236805449746, "total_return": 0.5461262648365788, "turnover": 59.311771567554985, "n_trades": 1913}
  support_sessions=15: {"cagr": 0.11099177318314069, "ann_vol": 0.15881394853261493, "sharpe": 0.7424722587123398, "sharpe_excess": 0.6713576244684436, "max_drawdown": -0.21867919406267833, "total_return": 0.5222310898175828, "turnover": 60.129681401512016, "n_trades": 1923}
  support_sessions=25: {"cagr": 0.11525445951946711, "ann_vol": 0.15852818302761398, "sharpe": 0.7677147987063113, "sharpe_excess": 0.6962417217527056, "max_drawdown": -0.21557183670245783, "total_return": 0.5456810772176588, "turnover": 56.33269762659809, "n_trades": 1877}
  commission_and_slippage_multiplier=2: {"cagr": 0.0510918212531295, "ann_vol": 0.1625112744564646, "sharpe": 0.3881121151410593, "sharpe_excess": 0.3183533837348539, "max_drawdown": -0.23223177937963047, "total_return": 0.2200872137722203, "turnover": 59.24950648553322, "n_trades": 1913}
LOOK_AHEAD_SELF_CHECK: signal at close, lagged open fills sized at that open; price and volume through signal close, labels mature through their exit session; Yahoo split units and forward ex-date adjustment; IS prefix equals full-run IS
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.1153349144835718, "ann_vol": 0.16219876942398817, "sharpe": 0.7544035286414179, "sharpe_excess": 0.6846318952705039, "max_drawdown": -0.2126236805449746, "total_return": 0.5461262648365788, "turnover": 59.311771567554985, "n_trades": 1913}
OOS: {"cagr": 0.06957682155032208, "ann_vol": 0.24835979080722523, "sharpe": 0.3950932312052387, "sharpe_excess": 0.2897277604410938, "max_drawdown": -0.304406631398482, "total_return": 0.4955750628786262, "turnover": 49.17482853468709, "n_trades": 2675}
FULL: {"cagr": 0.08765761169847197, "ann_vol": 0.2179719189101663, "sharpe": 0.49467082723235317, "sharpe_excess": 0.4018152872213871, "max_drawdown": -0.3044066313984817, "total_return": 1.3123478857512718, "turnover": 53.23121862659843, "n_trades": 4588}
BENCHMARK: {"symbol": "SPY", "is": {"cagr": 0.1478388426947721, "ann_vol": 0.12853523892641824, "sharpe": 1.137376135231473, "sharpe_excess": 1.0491539130000522, "max_drawdown": -0.1934890707801502, "total_return": 0.7339973247671694, "turnover": 0.25024670862234466, "n_trades": 1}, "oos": {"cagr": 0.15034301268026806, "ann_vol": 0.2074435458960532, "sharpe": 0.7793240044371105, "sharpe_excess": 0.6530930252303809, "max_drawdown": -0.33717263923504415, "total_return": 1.3120575479509258, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14934029124661063, "ann_vol": 0.18003730694622463, "sharpe": 0.8635662631151715, "sharpe_excess": 0.7510706823583341, "max_drawdown": -0.3371726392350439, "total_return": 3.009101602854682, "turnover": 0.10013849994991199, "n_trades": 1}}
RESULTS_JSON: {"strategy": "1129_ doubleadapt_a_meta_learning_approach_to", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.1153349144835718, "ann_vol": 0.16219876942398817, "sharpe": 0.7544035286414179, "sharpe_excess": 0.6846318952705039, "max_drawdown": -0.2126236805449746, "total_return": 0.5461262648365788, "turnover": 59.311771567554985, "n_trades": 1913}, "oos": {"cagr": 0.06957682155032208, "ann_vol": 0.24835979080722523, "sharpe": 0.3950932312052387, "sharpe_excess": 0.2897277604410938, "max_drawdown": -0.304406631398482, "total_return": 0.4955750628786262, "turnover": 49.17482853468709, "n_trades": 2675}, "full": {"cagr": 0.08765761169847197, "ann_vol": 0.2179719189101663, "sharpe": 0.49467082723235317, "sharpe_excess": 0.4018152872213871, "max_drawdown": -0.3044066313984817, "total_return": 1.3123478857512718, "turnover": 53.23121862659843, "n_trades": 4588}, "benchmark": {"symbol": "SPY", "is": {"cagr": 0.1478388426947721, "ann_vol": 0.12853523892641824, "sharpe": 1.137376135231473, "sharpe_excess": 1.0491539130000522, "max_drawdown": -0.1934890707801502, "total_return": 0.7339973247671694, "turnover": 0.25024670862234466, "n_trades": 1}, "oos": {"cagr": 0.15034301268026806, "ann_vol": 0.2074435458960532, "sharpe": 0.7793240044371105, "sharpe_excess": 0.6530930252303809, "max_drawdown": -0.33717263923504415, "total_return": 1.3120575479509258, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14934029124661063, "ann_vol": 0.18003730694622463, "sharpe": 0.8635662631151715, "sharpe_excess": 0.7510706823583341, "max_drawdown": -0.3371726392350439, "total_return": 3.009101602854682, "turnover": 0.10013849994991199, "n_trades": 1}}}
```
