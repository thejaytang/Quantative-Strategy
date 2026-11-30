# backtest_results — 1131_lsr_igru_stock_trend_prediction_based_on

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C591；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1131_lsr_igru_stock_trend_prediction_based_on && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:37:41 CET；耗时：7s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1131_lsr_igru_stock_trend_prediction_based_on/logs/run_20261129_153741.log
- 日志 sha256：334df130e04870437fce189e9f30b1859b92ca09872be0c805ffd5481a758696
- 全样本 n_trades：12145
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:35:20+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with explicit cash distributions
ROBUSTNESS (IS only, prespecified):
IS default: {"cagr": 0.08598368038610249, "ann_vol": 0.21577761819059385, "sharpe": 0.490357682406889, "sharpe_excess": 0.44012016077055127, "max_drawdown": -0.30068083290674863, "total_return": 0.5099909304481587, "turnover": 49.69648697044042, "n_trades": 7665}
IS logistic C=0.5: {"cagr": 0.08440443738609305, "ann_vol": 0.21639673018525116, "sharpe": 0.482864998554569, "sharpe_excess": 0.43276746452556414, "max_drawdown": -0.3097878044165956, "total_return": 0.49905229028258535, "turnover": 49.69651862302704, "n_trades": 7665}
IS logistic C=2: {"cagr": 0.0857538683609882, "ann_vol": 0.21596423018555164, "sharpe": 0.48910941537649333, "sharpe_excess": 0.43891644262678814, "max_drawdown": -0.2995092683264099, "total_return": 0.5083951786093337, "turnover": 49.63798690342308, "n_trades": 7662}
IS without overnight peer graph: {"cagr": 0.07223657167385134, "ann_vol": 0.2202264978283515, "sharpe": 0.42718056214196826, "sharpe_excess": 0.3779325092567261, "max_drawdown": -0.3438956560083035, "total_return": 0.4168793769965, "turnover": 50.24316076742785, "n_trades": 7693}
IS costs and slippage x2: {"cagr": 0.03330755388293416, "ann_vol": 0.21598137102328377, "sharpe": 0.25986841200317307, "sharpe_excess": 0.2096731634283393, "max_drawdown": -0.35977116520009544, "total_return": 0.17785425355672668, "turnover": 49.64527695127971, "n_trades": 7665}
IS: {"cagr": 0.08598368038610249, "ann_vol": 0.21577761819059385, "sharpe": 0.490357682406889, "sharpe_excess": 0.44012016077055127, "max_drawdown": -0.30068083290674863, "total_return": 0.5099909304481587, "turnover": 49.69648697044042, "n_trades": 7665}
OOS: {"cagr": 0.1562447452046336, "ann_vol": 0.14060392784247527, "sharpe": 1.1030468440237913, "sharpe_excess": 0.7701187126535004, "max_drawdown": -0.09512324427122942, "total_return": 0.5422277950333967, "turnover": 45.54933805413822, "n_trades": 4480}
FULL: {"cagr": 0.11174313521532775, "ann_vol": 0.1911263565909744, "sharpe": 0.6500297835171186, "sharpe_excess": 0.5230122564501876, "max_drawdown": -0.30068083290674863, "total_return": 1.3287499831854919, "turnover": 48.145688370212056, "n_trades": 12145}
BENCHMARK SPY IS: {"cagr": 0.08920514002296476, "ann_vol": 0.2068479704015307, "sharpe": 0.5170790182878274, "sharpe_excess": 0.46460218939811304, "max_drawdown": -0.3265455812338687, "total_return": 0.5325023530726569, "turnover": 0.1999588473979974, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.21315054526519783, "ann_vol": 0.1425933643992272, "sharpe": 1.4264104706577556, "sharpe_excess": 1.097636451750554, "max_drawdown": -0.17517686214935213, "total_return": 0.7799676689488559, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.13399751975447782, "ann_vol": 0.18542978391981918, "sharpe": 0.7712882282197929, "sharpe_excess": 0.640271913585361, "max_drawdown": -0.3265455812338687, "total_return": 1.72780464105738, "turnover": 0.12518557378124254, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1131_lsr_igru_stock_trend_prediction_based_on", "data_range": {"start": "2018-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08598368038610249, "ann_vol": 0.21577761819059385, "sharpe": 0.490357682406889, "sharpe_excess": 0.44012016077055127, "max_drawdown": -0.30068083290674863, "total_return": 0.5099909304481587, "turnover": 49.69648697044042, "n_trades": 7665}, "oos": {"cagr": 0.1562447452046336, "ann_vol": 0.14060392784247527, "sharpe": 1.1030468440237913, "sharpe_excess": 0.7701187126535004, "max_drawdown": -0.09512324427122942, "total_return": 0.5422277950333967, "turnover": 45.54933805413822, "n_trades": 4480}, "full": {"cagr": 0.11174313521532775, "ann_vol": 0.1911263565909744, "sharpe": 0.6500297835171186, "sharpe_excess": 0.5230122564501876, "max_drawdown": -0.30068083290674863, "total_return": 1.3287499831854919, "turnover": 48.145688370212056, "n_trades": 12145}, "benchmark": {"cagr": 0.13399751975447782, "ann_vol": 0.18542978391981918, "sharpe": 0.7712882282197929, "sharpe_excess": 0.640271913585361, "max_drawdown": -0.3265455812338687, "total_return": 1.72780464105738, "turnover": 0.12518557378124254, "n_trades": 1}}
```
