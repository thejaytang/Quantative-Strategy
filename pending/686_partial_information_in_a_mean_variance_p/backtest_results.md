# backtest_results — 686_partial_information_in_a_mean_variance_p

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C258；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/686_partial_information_in_a_mean_variance_p && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:10:47 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/686_partial_information_in_a_mean_variance_p/logs/run_20261127_191047.log
- 日志 sha256：5cf1f7d56fc7ae137a38482c9c510734d77006556bec7e13cc2d56302551cb38
- 全样本 n_trades：820
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:08:35.759568+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted open and close; ex-date distributions credited separately
ROBUSTNESS (IS ONLY):
  default: {"cagr": 0.09701992492700184, "ann_vol": 0.07760666931060033, "sharpe": 1.2322118082281195, "sharpe_excess": 1.1783649380792673, "max_drawdown": -0.09331865469813572, "total_return": 1.5206168245641587, "turnover": 3.9404613163943507, "n_trades": 485}
  drift_half_life_sessions=42: {"cagr": 0.0965212472989665, "ann_vol": 0.07643411796208664, "sharpe": 1.2439766996350934, "sharpe_excess": 1.1893432146017753, "max_drawdown": -0.09314146278146196, "total_return": 1.509200254572141, "turnover": 4.1259379364271265, "n_trades": 487}
  drift_half_life_sessions=84: {"cagr": 0.09808462615618052, "ann_vol": 0.07847141900024625, "sharpe": 1.2318629163902295, "sharpe_excess": 1.1785907458990577, "max_drawdown": -0.09371245072681123, "total_return": 1.5451483375034267, "turnover": 3.7739165316594963, "n_trades": 483}
  hedge_horizon_sessions=42: {"cagr": 0.09689815775125021, "ann_vol": 0.07784980414248349, "sharpe": 1.227181044984487, "sharpe_excess": 1.1735144435423486, "max_drawdown": -0.09652662110466603, "total_return": 1.5178248200867794, "turnover": 3.949269058262142, "n_trades": 478}
  hedge_horizon_sessions=84: {"cagr": 0.0968702629826308, "ann_vol": 0.07737368422771271, "sharpe": 1.2339242182677033, "sharpe_excess": 1.1799114321811042, "max_drawdown": -0.09215095732234557, "total_return": 1.517185611719582, "turnover": 3.953163401434388, "n_trades": 488}
  hedge_horizon_sessions=0: {"cagr": 0.09565805594526777, "ann_vol": 0.07807135892509212, "sharpe": 1.2094228415476032, "sharpe_excess": 1.1559079738857114, "max_drawdown": -0.10024754736983088, "total_return": 1.4895485510830557, "turnover": 3.9963588682807822, "n_trades": 454}
  signal_lag_sessions=2: {"cagr": 0.09600472680515004, "ann_vol": 0.0778870902219002, "sharpe": 1.2161640622417267, "sharpe_excess": 1.1625085745697619, "max_drawdown": -0.09887994804202127, "total_return": 1.4974242724868794, "turnover": 3.9154640099749596, "n_trades": 485}
  commission_and_slippage_x2: {"cagr": 0.09486192229155987, "ann_vol": 0.07762757029360066, "sharpe": 1.2065261073005327, "sharpe_excess": 1.1526918405904913, "max_drawdown": -0.09586574076658605, "total_return": 1.4715463954562145, "turnover": 3.938431339263097, "n_trades": 485}
PARAM_COMBOS_TRIED: 8
LOOK_AHEAD_CHECK: monthly close signal and delayed opening fills; ETF and BIL closes available by signal; no macro releases; split-adjusted quotes and ex-date cash; exact default IS prefix and IS-only robustness
BENCHMARK_RULE: monthly equal weights in SPY, QQQ, TLT, GLD
IS: {"cagr": 0.09701992492700184, "ann_vol": 0.07760666931060033, "sharpe": 1.2322118082281195, "sharpe_excess": 1.1783649380792673, "max_drawdown": -0.09331865469813572, "total_return": 1.5206168245641587, "turnover": 3.9404613163943507, "n_trades": 485}
OOS: {"cagr": 0.0845857596303552, "ann_vol": 0.08653438459921217, "sharpe": 0.9818041682797666, "sharpe_excess": 0.6801790924450072, "max_drawdown": -0.16140680887753112, "total_return": 0.6256372540757549, "turnover": 3.425077361787092, "n_trades": 335}
FULL: {"cagr": 0.09234358935975084, "ann_vol": 0.08105762569328255, "sharpe": 1.1304302535589033, "sharpe_excess": 0.9775792158662485, "max_drawdown": -0.16140680887753456, "total_return": 3.0976086132615785, "turnover": 3.747320410940139, "n_trades": 820}
BENCHMARK: {"cagr": 0.11545924177257749, "ann_vol": 0.1027706203464027, "sharpe": 1.1148213116411883, "sharpe_excess": 0.9936387289037996, "max_drawdown": -0.25565312013122554, "total_return": 4.724701281453141, "turnover": 0.3869698533653117, "n_trades": 768}
RESULTS_JSON: {"strategy": "686_ partial_information_in_a_mean_variance_p", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.09701992492700184, "ann_vol": 0.07760666931060033, "sharpe": 1.2322118082281195, "sharpe_excess": 1.1783649380792673, "max_drawdown": -0.09331865469813572, "total_return": 1.5206168245641587, "turnover": 3.9404613163943507, "n_trades": 485}, "oos": {"cagr": 0.0845857596303552, "ann_vol": 0.08653438459921217, "sharpe": 0.9818041682797666, "sharpe_excess": 0.6801790924450072, "max_drawdown": -0.16140680887753112, "total_return": 0.6256372540757549, "turnover": 3.425077361787092, "n_trades": 335}, "full": {"cagr": 0.09234358935975084, "ann_vol": 0.08105762569328255, "sharpe": 1.1304302535589033, "sharpe_excess": 0.9775792158662485, "max_drawdown": -0.16140680887753456, "total_return": 3.0976086132615785, "turnover": 3.747320410940139, "n_trades": 820}, "benchmark": {"cagr": 0.11545924177257749, "ann_vol": 0.1027706203464027, "sharpe": 1.1148213116411883, "sharpe_excess": 0.9936387289037996, "max_drawdown": -0.25565312013122554, "total_return": 4.724701281453141, "turnover": 0.3869698533653117, "n_trades": 768}}
```
