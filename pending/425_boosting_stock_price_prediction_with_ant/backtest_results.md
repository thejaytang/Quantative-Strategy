# backtest_results — 425_boosting_stock_price_prediction_with_ant

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=high, channel=codex-cli）；来源候选 C081；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/425_boosting_stock_price_prediction_with_ant && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 07:19:47 CET；耗时：49s；退出码：0
- 日志路径：/workspace/investment-system/strategies/425_boosting_stock_price_prediction_with_ant/logs/run_20261127_071947.log
- 日志 sha256：0159e9a679c776d6338eda335a69fdb05b7fd7bee85e8fa9a30c2fcaae6df888
- 全样本 n_trades：2659
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T06:16:10+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted close (total-return basis)
PARAM_COMBOS_TRIED: 3
SELECTED_TREE_DEPTH: 2
Strategy
         cagr  ann_vol   sharpe  sharpe_excess  max_drawdown  total_return   turnover  n_trades
is   0.107985 0.127343 0.869193       0.827319     -0.212929      1.266669  57.708558      1548
oos  0.080535 0.206128 0.479430       0.352446     -0.347282      0.589640  83.368879      1111
full 0.096138 0.165729 0.637200       0.551126     -0.347282      2.603188 141.077437      2659
Benchmark (SPY)
         cagr  ann_vol   sharpe  sharpe_excess  max_drawdown  total_return  turnover  n_trades
is   0.145382 0.127941 1.125280       1.083337     -0.193489      1.954152  0.999001         1
oos  0.150343 0.207443 0.779324       0.653094     -0.337173      1.312058  0.000000         0
full 0.147505 0.166693 0.909174       0.823514     -0.337173      5.830172  0.999001         1
RESULTS_JSON: {"strategy": "425_boosting_stock_price_prediction_with_ant", "data_range": {"start": "2012-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.10798523911524538, "ann_vol": 0.12734272582262957, "sharpe": 0.8691933852048546, "sharpe_excess": 0.8273191156146488, "max_drawdown": -0.2129286951139543, "total_return": 1.266669425151313, "turnover": 57.70855791508035, "n_trades": 1548}, "oos": {"cagr": 0.08053487188126573, "ann_vol": 0.20612843567345215, "sharpe": 0.479429941485404, "sharpe_excess": 0.3524464693090574, "max_drawdown": -0.3472815816201187, "total_return": 0.5896399732397859, "turnover": 83.36887876134759, "n_trades": 1111}, "full": {"cagr": 0.09613753858552077, "ann_vol": 0.1657290498328426, "sharpe": 0.6371998000953549, "sharpe_excess": 0.551126326891797, "max_drawdown": -0.3472815816201186, "total_return": 2.6031883243409766, "turnover": 141.0774366764279, "n_trades": 2659}, "benchmark": {"name": "SPY", "cagr": 0.1475052819783509, "ann_vol": 0.1666930207982683, "sharpe": 0.9091744364445304, "sharpe_excess": 0.82351412811706, "max_drawdown": -0.33717252250853635, "total_return": 5.830171516920917, "turnover": 0.999000999000999, "n_trades": 1, "is": {"cagr": 0.14538189579401983, "ann_vol": 0.12794128916309835, "sharpe": 1.1252797772999898, "sharpe_excess": 1.0833365710455005, "max_drawdown": -0.19348927005236582, "total_return": 1.9541521882495974, "turnover": 0.999000999000999, "n_trades": 1}, "oos": {"cagr": 0.1503430591830961, "ann_vol": 0.20744347365739646, "sharpe": 0.7793243967483465, "sharpe_excess": 0.6530937409926574, "max_drawdown": -0.337172522508536, "total_return": 1.3120581072595177, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1475052819783509, "ann_vol": 0.1666930207982683, "sharpe": 0.9091744364445304, "sharpe_excess": 0.82351412811706, "max_drawdown": -0.33717252250853635, "total_return": 5.830171516920917, "turnover": 0.999000999000999, "n_trades": 1}}}
```
