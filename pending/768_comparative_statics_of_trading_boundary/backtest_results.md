# backtest_results — 768_comparative_statics_of_trading_boundary

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C310；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/768_comparative_statics_of_trading_boundary && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:46:34 CET；耗时：124s；退出码：0
- 日志路径：/workspace/investment-system/strategies/768_comparative_statics_of_trading_boundary/logs/run_20261127_194634.log
- 日志 sha256：3191e64c40daf11709903aaea85c9188140d4c5de92fa7b7e66ae667ef539cfc
- 全样本 n_trades：255
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:41:00.734421+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted Open/Close, distributions separately credited at the ex-date close; ^IRX close is an unadjusted yield quote
ROBUSTNESS (IS only):
  default: {"cagr": 0.06496118795454464, "ann_vol": 0.12317258458173869, "sharpe": 0.572780722444565, "sharpe_excess": 0.46729010475577265, "max_drawdown": -0.21358150943981813, "total_return": 0.9968534002510174, "turnover": 0.9416872440892964, "n_trades": 102}
  lookback_210: {"cagr": 0.05526015046657906, "ann_vol": 0.12095602879722613, "sharpe": 0.5053607996448602, "sharpe_excess": 0.3979322485976763, "max_drawdown": -0.2037793795708156, "total_return": 0.805829866313633, "turnover": 1.3502893727652217, "n_trades": 142}
  lookback_294: {"cagr": 0.060449507177037454, "ann_vol": 0.12606691373820264, "sharpe": 0.5288008056502849, "sharpe_excess": 0.4257300824775002, "max_drawdown": -0.22996818740988845, "total_return": 0.9058402223083797, "turnover": 1.1090702181769119, "n_trades": 130}
  horizon_378: {"cagr": 0.06490921532408578, "ann_vol": 0.12316780448768329, "sharpe": 0.5724018341809183, "sharpe_excess": 0.4669072181332719, "max_drawdown": -0.21385108209410741, "total_return": 0.9957828583493542, "turnover": 0.9423398061551499, "n_trades": 102}
  horizon_630: {"cagr": 0.06496782547990776, "ann_vol": 0.12317264840535247, "sharpe": 0.57283110427956, "sharpe_excess": 0.4673405675683572, "max_drawdown": -0.21358150943981824, "total_return": 0.9969901588138603, "turnover": 0.9412359249019235, "n_trades": 102}
  double_friction: {"cagr": 0.06389363767821665, "ann_vol": 0.12315432453413218, "sharpe": 0.5647019576598655, "sharpe_excess": 0.4591962062505822, "max_drawdown": -0.21405489444970593, "total_return": 0.9749682222729097, "turnover": 0.9366872884124829, "n_trades": 101}
  finer_weight_grid: {"cagr": 0.06489484477798979, "ann_vol": 0.12317094968757185, "sharpe": 0.5722807726865501, "sharpe_excess": 0.4667888373560106, "max_drawdown": -0.21404787892818622, "total_return": 0.9954869432528366, "turnover": 0.9437782535414042, "n_trades": 104}
PARAM_COMBOS_TRIED: 7
LOOKAHEAD_CHECK: lagged close signals, prior-date cash quotes, split-adjusted open and explicit ex-date cash, and exact IS prefix agreement
IS: {"cagr": 0.06496118795454464, "ann_vol": 0.12317258458173869, "sharpe": 0.572780722444565, "sharpe_excess": 0.46729010475577265, "max_drawdown": -0.21358150943981813, "total_return": 0.9968534002510174, "turnover": 0.9416872440892964, "n_trades": 102}
BENCHMARK IS: {"cagr": 0.06218455458673722, "ann_vol": 0.18027231885582615, "sharpe": 0.42474323358675586, "sharpe_excess": 0.35265250722514874, "max_drawdown": -0.5184006347827552, "total_return": 0.9403849486420084, "turnover": 0.09093483609645328, "n_trades": 1}
OOS: {"cagr": 0.06885322875975941, "ann_vol": 0.14534286527475623, "sharpe": 0.5312371462905632, "sharpe_excess": 0.38029294420049525, "max_drawdown": -0.35983377650595794, "total_return": 0.9430868347915031, "turnover": 1.439615763728138, "n_trades": 153}
BENCHMARK OOS: {"cagr": 0.1286614938572599, "ann_vol": 0.15246340076109535, "sharpe": 0.8704412135832117, "sharpe_excess": 0.7265236939172475, "max_drawdown": -0.28988464022157256, "total_return": 2.3449187224962866, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.06681150721833418, "ann_vol": 0.13416753193814213, "sharpe": 0.5494657035438406, "sharpe_excess": 0.4208994943710264, "max_drawdown": -0.35983377650595527, "total_return": 2.880059553036445, "turnover": 1.1786344896641683, "n_trades": 255}
BENCHMARK FULL: {"cagr": 0.09331569526835137, "ann_vol": 0.16760905988313166, "sharpe": 0.6162258200380965, "sharpe_excess": 0.5132865180730952, "max_drawdown": -0.5184006347827552, "total_return": 5.490429943562579, "turnover": 0.04766204072517115, "n_trades": 1}
RESULTS_JSON: {"strategy": "768_comparative_statics_of_trading_boundary", "data_range": {"start": "2005-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.06496118795454464, "ann_vol": 0.12317258458173869, "sharpe": 0.572780722444565, "sharpe_excess": 0.46729010475577265, "max_drawdown": -0.21358150943981813, "total_return": 0.9968534002510174, "turnover": 0.9416872440892964, "n_trades": 102}, "oos": {"cagr": 0.06885322875975941, "ann_vol": 0.14534286527475623, "sharpe": 0.5312371462905632, "sharpe_excess": 0.38029294420049525, "max_drawdown": -0.35983377650595794, "total_return": 0.9430868347915031, "turnover": 1.439615763728138, "n_trades": 153}, "full": {"cagr": 0.06681150721833418, "ann_vol": 0.13416753193814213, "sharpe": 0.5494657035438406, "sharpe_excess": 0.4208994943710264, "max_drawdown": -0.35983377650595527, "total_return": 2.880059553036445, "turnover": 1.1786344896641683, "n_trades": 255}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.06218455458673722, "ann_vol": 0.18027231885582615, "sharpe": 0.42474323358675586, "sharpe_excess": 0.35265250722514874, "max_drawdown": -0.5184006347827552, "total_return": 0.9403849486420084, "turnover": 0.09093483609645328, "n_trades": 1}, "oos": {"cagr": 0.1286614938572599, "ann_vol": 0.15246340076109535, "sharpe": 0.8704412135832117, "sharpe_excess": 0.7265236939172475, "max_drawdown": -0.28988464022157256, "total_return": 2.3449187224962866, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.09331569526835137, "ann_vol": 0.16760905988313166, "sharpe": 0.6162258200380965, "sharpe_excess": 0.5132865180730952, "max_drawdown": -0.5184006347827552, "total_return": 5.490429943562579, "turnover": 0.04766204072517115, "n_trades": 1}}}
```
