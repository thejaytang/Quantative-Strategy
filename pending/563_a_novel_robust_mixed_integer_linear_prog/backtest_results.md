# backtest_results — 563_a_novel_robust_mixed_integer_linear_prog

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C169；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/563_a_novel_robust_mixed_integer_linear_prog && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:23:59 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/563_a_novel_robust_mixed_integer_linear_prog/logs/run_20261127_102359.log
- 日志 sha256：8c312132a639d533e251007a28bf46e137dc58fcc7b2adad82498b6ba99bd264
- 全样本 n_trades：132
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:20:58+00:00
PRICE_ADJUSTMENT: yfinance Adj Close total-return proxy (auto_adjust=False)
ROBUSTNESS (IS ONLY)
  default {"cagr": 0.1508255252036943, "ann_vol": 0.21832582738678355, "sharpe": 0.7531360372882092, "sharpe_excess": 0.7070199193682749, "max_drawdown": -0.3071820615916765, "total_return": 0.7540337428029713, "turnover": 1.423988640060059, "n_trades": 62, "ann_tracking_error": 0.06043926447929274, "daily_mad_bps": 27.161801920559913}
  cardinality=8 {"cagr": 0.155493588024453, "ann_vol": 0.2200645204270895, "sharpe": 0.7673304413607144, "sharpe_excess": 0.7215562607930456, "max_drawdown": -0.3026365615786405, "total_return": 0.7826667307159516, "turnover": 1.4699412429161816, "n_trades": 51, "ann_tracking_error": 0.06358152321308758, "daily_mad_bps": 28.5252929855397}
  cardinality=12 {"cagr": 0.1514321074332723, "ann_vol": 0.21737537556267675, "sharpe": 0.7579656844452834, "sharpe_excess": 0.711677936512165, "max_drawdown": -0.3166637327868699, "total_return": 0.7577347632284723, "turnover": 1.4527400232064882, "n_trades": 76, "ann_tracking_error": 0.056356326359589926, "daily_mad_bps": 25.23763729614848}
  uncertainty_fraction=0.5 {"cagr": 0.16956853731885424, "ann_vol": 0.219893974633652, "sharpe": 0.8228580469297934, "sharpe_excess": 0.7770566752512267, "max_drawdown": -0.3071820615916764, "total_return": 0.8711245936744951, "turnover": 1.4754558915544769, "n_trades": 63, "ann_tracking_error": 0.06067146696536754, "daily_mad_bps": 27.051804765786855}
  uncertainty_fraction=0.9 {"cagr": 0.18177606282408076, "ann_vol": 0.2189547560901063, "sharpe": 0.8728759779092492, "sharpe_excess": 0.8269050295026988, "max_drawdown": -0.3071820615916765, "total_return": 0.9504766517815313, "turnover": 1.2697798786937047, "n_trades": 61, "ann_tracking_error": 0.06160052798989092, "daily_mad_bps": 27.70345262289359}
  cost_bps=20 {"cagr": 0.14836861313159222, "ann_vol": 0.21834273531958873, "sharpe": 0.7433005976387614, "sharpe_excess": 0.697188379522305, "max_drawdown": -0.3071820615916767, "total_return": 0.7391028064132084, "turnover": 1.4222533731781477, "n_trades": 62, "ann_tracking_error": 0.06045648068459229, "daily_mad_bps": 27.173230309724133}
IS {"cagr": 0.1508255252036943, "ann_vol": 0.21832582738678355, "sharpe": 0.7531360372882092, "sharpe_excess": 0.7070199193682749, "max_drawdown": -0.3071820615916765, "total_return": 0.7540337428029713, "turnover": 1.423988640060059, "n_trades": 62}
SPY IS {"cagr": 0.17312789242811877, "ann_vol": 0.20803452772537112, "sharpe": 0.8724320510659336, "sharpe_excess": 0.8240476343595211, "max_drawdown": -0.3371725882604555, "total_return": 0.89400640354911, "turnover": 0.25, "n_trades": 1}
TRACKING IS {"ann_tracking_error": 0.06043926447929274, "daily_mad_bps": 27.161801920559913}
OOS {"cagr": 0.12463522900754564, "ann_vol": 0.1776876568067478, "sharpe": 0.7497544234785808, "sharpe_excess": 0.5327313206415069, "max_drawdown": -0.25651386374426866, "total_return": 0.5960062869122, "turnover": 1.5253801907538875, "n_trades": 70}
SPY OOS {"cagr": 0.11053286520514072, "ann_vol": 0.18006114213164984, "sharpe": 0.672083657732855, "sharpe_excess": 0.45779671715452525, "max_drawdown": -0.24496397327386876, "total_return": 0.5178269557651385, "turnover": 0.0, "n_trades": 0}
TRACKING OOS {"ann_tracking_error": 0.06821875472811315, "daily_mad_bps": 32.08739204792248}
FULL {"cagr": 0.13768757131578058, "ann_vol": 0.19904976022833937, "sharpe": 0.7478751680704131, "sharpe_excess": 0.6258769735022801, "max_drawdown": -0.3071820615916765, "total_return": 1.7994488809696794, "turnover": 1.47455836922262, "n_trades": 132}
SPY FULL {"cagr": 0.14147917528099363, "ann_vol": 0.1945468898796759, "sharpe": 0.7778652063528074, "sharpe_excess": 0.6529636034032318, "max_drawdown": -0.3371725882604555, "total_return": 1.8747739736986313, "turnover": 0.1253107906514172, "n_trades": 1}
TRACKING FULL {"ann_tracking_error": 0.06442740780300521, "daily_mad_bps": 29.618473674784003}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "563_ a_novel_robust_mixed_integer_linear_prog", "data_range": {"start": "2018-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.1508255252036943, "ann_vol": 0.21832582738678355, "sharpe": 0.7531360372882092, "sharpe_excess": 0.7070199193682749, "max_drawdown": -0.3071820615916765, "total_return": 0.7540337428029713, "turnover": 1.423988640060059, "n_trades": 62}, "oos": {"cagr": 0.12463522900754564, "ann_vol": 0.1776876568067478, "sharpe": 0.7497544234785808, "sharpe_excess": 0.5327313206415069, "max_drawdown": -0.25651386374426866, "total_return": 0.5960062869122, "turnover": 1.5253801907538875, "n_trades": 70}, "full": {"cagr": 0.13768757131578058, "ann_vol": 0.19904976022833937, "sharpe": 0.7478751680704131, "sharpe_excess": 0.6258769735022801, "max_drawdown": -0.3071820615916765, "total_return": 1.7994488809696794, "turnover": 1.47455836922262, "n_trades": 132}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.17312789242811877, "ann_vol": 0.20803452772537112, "sharpe": 0.8724320510659336, "sharpe_excess": 0.8240476343595211, "max_drawdown": -0.3371725882604555, "total_return": 0.89400640354911, "turnover": 0.25, "n_trades": 1}, "oos": {"cagr": 0.11053286520514072, "ann_vol": 0.18006114213164984, "sharpe": 0.672083657732855, "sharpe_excess": 0.45779671715452525, "max_drawdown": -0.24496397327386876, "total_return": 0.5178269557651385, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14147917528099363, "ann_vol": 0.1945468898796759, "sharpe": 0.7778652063528074, "sharpe_excess": 0.6529636034032318, "max_drawdown": -0.3371725882604555, "total_return": 1.8747739736986313, "turnover": 0.1253107906514172, "n_trades": 1}}}
```
