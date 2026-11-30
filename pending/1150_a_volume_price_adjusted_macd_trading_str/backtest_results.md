# backtest_results — 1150_a_volume_price_adjusted_macd_trading_str

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C612；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1150_a_volume_price_adjusted_macd_trading_str && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:52:49 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1150_a_volume_price_adjusted_macd_trading_str/logs/run_20261129_155249.log
- 日志 sha256：6181bae5430c71c490eea7afee9f662c7534192d85254ebb3eaa5cd941a42d5a
- 全样本 n_trades：271
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:49:42+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; equity ETF split-adjusted OHLC with explicit ex-date cash distributions; BIL split/dividend-adjusted close
SESSIONS: IS 1259; OOS 791
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.10201543541606006, "ann_vol": 0.13103178605053473, "sharpe": 0.8071657939567239, "sharpe_excess": 0.7240324478899997, "max_drawdown": -0.1614150105391141, "total_return": 0.6246917537270966, "turnover": 11.256445265391093, "n_trades": 167}
lambda_shift_-0.02: {"cagr": 0.09480445049668607, "ann_vol": 0.12471914675006862, "sharpe": 0.7888782610466422, "sharpe_excess": 0.7015461846807998, "max_drawdown": -0.17390806351454224, "total_return": 0.5722683552173269, "turnover": 10.335379461653124, "n_trades": 155}
lambda_shift_+0.02: {"cagr": 0.08275806889670512, "ann_vol": 0.1440803414313878, "sharpe": 0.6243417590247295, "sharpe_excess": 0.5487231854734098, "max_drawdown": -0.20354518373187358, "total_return": 0.48771627750799595, "turnover": 11.635473479726782, "n_trades": 173}
both_windows_15: {"cagr": 0.023845138959291745, "ann_vol": 0.17028495808448543, "sharpe": 0.22462861010459825, "sharpe_excess": 0.16077578844178203, "max_drawdown": -0.2755745084444309, "total_return": 0.12494360492860945, "turnover": 13.11953343080181, "n_trades": 194}
both_windows_25: {"cagr": 0.022171898180969096, "ann_vol": 0.16741196580632106, "sharpe": 0.21566227939546512, "sharpe_excess": 0.15069176297724066, "max_drawdown": -0.2783612140632803, "total_return": 0.11578852782952276, "turnover": 10.623037782322717, "n_trades": 158}
friction_x3: {"cagr": 0.09220171357903029, "ann_vol": 0.13098369567706866, "sharpe": 0.739098386833776, "sharpe_excess": 0.6559552358414956, "max_drawdown": -0.16847888588786364, "total_return": 0.55368249412527, "turnover": 11.253778346073988, "n_trades": 167}
plain_close_macd: {"cagr": 0.052786716110776455, "ann_vol": 0.1224797592299582, "sharpe": 0.481258744616463, "sharpe_excess": 0.39261798103112383, "max_drawdown": -0.18419886157831944, "total_return": 0.2930440788094206, "turnover": 20.51859148595674, "n_trades": 308}
IS: {"cagr": 0.10201543541606006, "ann_vol": 0.13103178605053473, "sharpe": 0.8071657939567239, "sharpe_excess": 0.7240324478899997, "max_drawdown": -0.1614150105391141, "total_return": 0.6246917537270966, "turnover": 11.256445265391093, "n_trades": 167}
BENCHMARK EQUAL-WEIGHT BUY AND HOLD IS: {"cagr": 0.09569438159988719, "ann_vol": 0.21965649477681157, "sharpe": 0.5264838869178411, "sharpe_excess": 0.4769573497185403, "max_drawdown": -0.314141143245238, "total_return": 0.5786638925957706, "turnover": 0.20007881870526056, "n_trades": 3}
OOS: {"cagr": 0.08833213239069693, "ann_vol": 0.10009100774143992, "sharpe": 0.895894242894573, "sharpe_excess": 0.43361856069746696, "max_drawdown": -0.12873424642465114, "total_return": 0.3043378953385998, "turnover": 11.05085378662646, "n_trades": 104}
BENCHMARK EQUAL-WEIGHT BUY AND HOLD OOS: {"cagr": 0.2225917579112895, "ann_vol": 0.15157053009947374, "sharpe": 1.4018159185565797, "sharpe_excess": 1.0961613808737842, "max_drawdown": -0.1873385489950924, "total_return": 0.879173227880071, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.09671541660143745, "ann_vol": 0.1200168787394329, "sharpe": 0.829505586591893, "sharpe_excess": 0.6249518108580341, "max_drawdown": -0.1614150105391141, "total_return": 1.1191470226303832, "turnover": 11.177117041145811, "n_trades": 271}
BENCHMARK EQUAL-WEIGHT BUY AND HOLD FULL: {"cagr": 0.14301779888004362, "ann_vol": 0.19618674383676762, "sharpe": 0.7799058467068215, "sharpe_excess": 0.6548442549565248, "max_drawdown": -0.314141143245238, "total_return": 1.9665829227869116, "turnover": 0.12287767451215759, "n_trades": 3}
LOOK_AHEAD_CHECK: Prior-session feature window, lagged open fills and open-only sizing; market bars known by the execution day; split events checked and dividends credited ex-date; fixed parameters, IS-only variants and identical IS prefix with or without OOS input.
PARAM_COMBOS_TRIED: 7
已回测
RESULTS_JSON: {"strategy": "1150_ a_volume_price_adjusted_macd_trading_str", "data_range": ["2018-01-02", "2026-02-27"], "is": {"cagr": 0.10201543541606006, "ann_vol": 0.13103178605053473, "sharpe": 0.8071657939567239, "sharpe_excess": 0.7240324478899997, "max_drawdown": -0.1614150105391141, "total_return": 0.6246917537270966, "turnover": 11.256445265391093, "n_trades": 167}, "oos": {"cagr": 0.08833213239069693, "ann_vol": 0.10009100774143992, "sharpe": 0.895894242894573, "sharpe_excess": 0.43361856069746696, "max_drawdown": -0.12873424642465114, "total_return": 0.3043378953385998, "turnover": 11.05085378662646, "n_trades": 104}, "full": {"cagr": 0.09671541660143745, "ann_vol": 0.1200168787394329, "sharpe": 0.829505586591893, "sharpe_excess": 0.6249518108580341, "max_drawdown": -0.1614150105391141, "total_return": 1.1191470226303832, "turnover": 11.177117041145811, "n_trades": 271}, "benchmark": {"cagr": 0.14301779888004362, "ann_vol": 0.19618674383676762, "sharpe": 0.7799058467068215, "sharpe_excess": 0.6548442549565248, "max_drawdown": -0.314141143245238, "total_return": 1.9665829227869116, "turnover": 0.12287767451215759, "n_trades": 3}}
```
