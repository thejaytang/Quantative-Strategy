# backtest_results — 1043_beyond_trend_following_deep_learning_for

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C474；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1043_beyond_trend_following_deep_learning_for && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:42:50 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1043_beyond_trend_following_deep_learning_for/logs/run_20261129_104250.log
- 日志 sha256：9f92aadc9bd9734c6cb7e207405a24e61004902551b7ea7eb7377607ceb58025
- 全样本 n_trades：209
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:38:31+00:00
PRICE_ADJUSTMENT: Yahoo split-basis OHLC, causal ex-date cash reinvestment at the open
ROBUSTNESS (IS only)
  risk_threshold=0.25: {"cagr": 0.14485483047710423, "ann_vol": 0.14972244004736338, "sharpe": 0.9788593715831425, "sharpe_excess": 0.930489195394908, "max_drawdown": -0.2481620711281014, "total_return": 1.2492423506730352, "turnover": 18.51709646788671, "n_trades": 111}
  risk_threshold=0.35: {"cagr": 0.15296864042503588, "ann_vol": 0.1585426592343768, "sharpe": 0.9775236526756698, "sharpe_excess": 0.932098136373715, "max_drawdown": -0.2278828317324304, "total_return": 1.346466484967439, "turnover": 12.511551665867897, "n_trades": 75}
  commission_bps=5.0 slippage_bps=10.0: {"cagr": 0.1393934173775624, "ann_vol": 0.15367508099296792, "sharpe": 0.9264206857242387, "sharpe_excess": 0.8794066479777448, "max_drawdown": -0.2555275125477978, "total_return": 1.185709526397726, "turnover": 15.16400888149451, "n_trades": 91}
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.15858724521980205, "ann_vol": 0.15330144864015827, "sharpe": 1.0373311842921054, "sharpe_excess": 0.9902125204484253, "max_drawdown": -0.250597742144567, "total_return": 1.4158228655633884, "turnover": 15.18068268898737, "n_trades": 91}
OOS: {"cagr": 0.036166741021500526, "ann_vol": 0.23337002127047834, "sharpe": 0.2688284607174505, "sharpe_excess": 0.15674918830932522, "max_drawdown": -0.32973029136688925, "total_return": 0.23689539845614815, "turnover": 19.71094851207838, "n_trades": 118}
FULL: {"cagr": 0.09570909249950765, "ann_vol": 0.19740179528317797, "sharpe": 0.5618608625313753, "sharpe_excess": 0.477232643413218, "max_drawdown": -0.3297302913668886, "total_return": 1.9881201859004762, "turnover": 17.44431451841787, "n_trades": 209}
BENCHMARK (SPY buy and hold)
  IS: {"cagr": 0.12031363693143415, "ann_vol": 0.13074433449280837, "sharpe": 0.934612912035978, "sharpe_excess": 0.8790334833057195, "max_drawdown": -0.19351847234803532, "total_return": 0.9753595221030538, "turnover": 0.1668206839403464, "n_trades": 1}
  OOS: {"cagr": 0.15035271956882168, "ann_vol": 0.20744531436948355, "sharpe": 0.7793599405270989, "sharpe_excess": 0.6531625108342743, "max_drawdown": -0.33722737548691073, "total_return": 1.3121742991252625, "turnover": 0.0, "n_trades": 0}
  FULL: {"cagr": 0.1352238727265711, "ann_vol": 0.17334013932503162, "sharpe": 0.8187478954942111, "sharpe_excess": 0.7223266188291307, "max_drawdown": -0.3372273754869106, "total_return": 3.5673755185390226, "turnover": 0.08346561721336086, "n_trades": 1}
RESULTS_JSON: {"strategy": "1043_ beyond_trend_following_deep_learning_for", "data_range": ["2014-01-02", "2025-12-31"], "is": {"cagr": 0.15858724521980205, "ann_vol": 0.15330144864015827, "sharpe": 1.0373311842921054, "sharpe_excess": 0.9902125204484253, "max_drawdown": -0.250597742144567, "total_return": 1.4158228655633884, "turnover": 15.18068268898737, "n_trades": 91}, "oos": {"cagr": 0.036166741021500526, "ann_vol": 0.23337002127047834, "sharpe": 0.2688284607174505, "sharpe_excess": 0.15674918830932522, "max_drawdown": -0.32973029136688925, "total_return": 0.23689539845614815, "turnover": 19.71094851207838, "n_trades": 118}, "full": {"cagr": 0.09570909249950765, "ann_vol": 0.19740179528317797, "sharpe": 0.5618608625313753, "sharpe_excess": 0.477232643413218, "max_drawdown": -0.3297302913668886, "total_return": 1.9881201859004762, "turnover": 17.44431451841787, "n_trades": 209}, "benchmark": {"cagr": 0.1352238727265711, "ann_vol": 0.17334013932503162, "sharpe": 0.8187478954942111, "sharpe_excess": 0.7223266188291307, "max_drawdown": -0.3372273754869106, "total_return": 3.5673755185390226, "turnover": 0.08346561721336086, "n_trades": 1}}
```
