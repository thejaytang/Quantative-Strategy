# backtest_results — 830_random_matrix_theory_and_nested_clustere

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C422；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/830_random_matrix_theory_and_nested_clustere && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 03:57:52 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/830_random_matrix_theory_and_nested_clustere/logs/run_20261128_035752.log
- 日志 sha256：55a4a094b4fec0d2e6bb7a282be4593f8bde3cd4efdd08e28194fbb89114d8dd
- 全样本 n_trades：1364
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T02:56:06+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized OHLC, ex-date cash distributions reinvested at the open
ROBUSTNESS (IS ONLY)
IS default: {"cagr": 0.03642509571354724, "ann_vol": 0.04157974579211033, "sharpe": 0.8813009391161728, "sharpe_excess": 0.867293412698016, "max_drawdown": -0.08031246076873888, "total_return": 0.33081714534555107, "turnover": 2.944719276725206, "n_trades": 676}
IS lookback_sessions=210: {"cagr": 0.03948630145217913, "ann_vol": 0.04116051285304849, "sharpe": 0.9615179812678291, "sharpe_excess": 0.9474387280611457, "max_drawdown": -0.07649260636668698, "total_return": 0.3625421326910996, "turnover": 3.6807978277391236, "n_trades": 697}
IS lookback_sessions=294: {"cagr": 0.03896315241747672, "ann_vol": 0.041619725629646734, "sharpe": 0.939268552795999, "sharpe_excess": 0.9251188953493349, "max_drawdown": -0.08061463788413037, "total_return": 0.35707403539613036, "turnover": 2.8154005131677127, "n_trades": 679}
IS sample_covariance: {"cagr": 0.04022890604372731, "ann_vol": 0.042204772816760924, "sharpe": 0.9556830071205759, "sharpe_excess": 0.9416094870837621, "max_drawdown": -0.08750111515752179, "total_return": 0.3703371356347558, "turnover": 2.5932394358479263, "n_trades": 769}
IS friction_multiplier=2: {"cagr": 0.03337691050556324, "ann_vol": 0.04163155616820072, "sharpe": 0.8094974740942352, "sharpe_excess": 0.7957501462842582, "max_drawdown": -0.08037039945518332, "total_return": 0.29987107966602333, "turnover": 2.9439497532241883, "n_trades": 676}
STRATEGY_IS: {"cagr": 0.03642509571354724, "ann_vol": 0.04157974579211033, "sharpe": 0.8813009391161728, "sharpe_excess": 0.867293412698016, "max_drawdown": -0.08031246076873888, "total_return": 0.33081714534555107, "turnover": 2.944719276725206, "n_trades": 676}
BENCHMARK_IS (monthly equal weight): {"cagr": 0.0928608476637498, "ann_vol": 0.10198045937820896, "sharpe": 0.921915701839126, "sharpe_excess": 0.9157051068469075, "max_drawdown": -0.12698163837688914, "total_return": 1.032637032321384, "turnover": 0.40602318520798286, "n_trades": 1920}
STRATEGY_OOS: {"cagr": 0.012110622443484376, "ann_vol": 0.055743502887539736, "sharpe": 0.2438452063251336, "sharpe_excess": -0.19179198873021688, "max_drawdown": -0.18023093205673657, "total_return": 0.10082968888215338, "turnover": 2.5924292631093344, "n_trades": 688}
BENCHMARK_OOS (monthly equal weight): {"cagr": 0.08358324648727922, "ann_vol": 0.1276160174569468, "sharpe": 0.6932094117521828, "sharpe_excess": 0.5027895964959548, "max_drawdown": -0.2688443489268011, "total_return": 0.8976081704257157, "turnover": 0.31884627306125535, "n_trades": 1920}
STRATEGY_FULL: {"cagr": 0.024201750461254168, "ann_vol": 0.0491700137856713, "sharpe": 0.5109670316166165, "sharpe_excess": 0.2588397944295667, "max_drawdown": -0.18023093205673213, "total_return": 0.4650030240698011, "turnover": 2.768661817137354, "n_trades": 1364}
BENCHMARK_FULL (monthly equal weight): {"cagr": 0.08821446560759183, "ann_vol": 0.11549104680214312, "sharpe": 0.790038604931493, "sharpe_excess": 0.6823053680098927, "max_drawdown": -0.2688443489268013, "total_return": 2.8571486400429147, "turnover": 0.3624563933772003, "n_trades": 3840}
LOOK_AHEAD_CHECK: historical close windows, lagged open fills, effective-date distributions, split-normalized ratios, exact IS prefix, IS-only variants
PARAM_COMBOS_TRIED: 5
已回测
RESULTS_JSON: {"strategy": "830_ random_matrix_theory_and_nested_clustere", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.03642509571354724, "ann_vol": 0.04157974579211033, "sharpe": 0.8813009391161728, "sharpe_excess": 0.867293412698016, "max_drawdown": -0.08031246076873888, "total_return": 0.33081714534555107, "turnover": 2.944719276725206, "n_trades": 676}, "oos": {"cagr": 0.012110622443484376, "ann_vol": 0.055743502887539736, "sharpe": 0.2438452063251336, "sharpe_excess": -0.19179198873021688, "max_drawdown": -0.18023093205673657, "total_return": 0.10082968888215338, "turnover": 2.5924292631093344, "n_trades": 688}, "full": {"cagr": 0.024201750461254168, "ann_vol": 0.0491700137856713, "sharpe": 0.5109670316166165, "sharpe_excess": 0.2588397944295667, "max_drawdown": -0.18023093205673213, "total_return": 0.4650030240698011, "turnover": 2.768661817137354, "n_trades": 1364}, "benchmark": {"cagr": 0.08821446560759183, "ann_vol": 0.11549104680214312, "sharpe": 0.790038604931493, "sharpe_excess": 0.6823053680098927, "max_drawdown": -0.2688443489268013, "total_return": 2.8571486400429147, "turnover": 0.3624563933772003, "n_trades": 3840}}
```
