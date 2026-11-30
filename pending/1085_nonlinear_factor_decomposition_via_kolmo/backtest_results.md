# backtest_results — 1085_nonlinear_factor_decomposition_via_kolmo

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C545；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1085_nonlinear_factor_decomposition_via_kolmo && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:29:16 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1085_nonlinear_factor_decomposition_via_kolmo/logs/run_20261129_142916.log
- 日志 sha256：bc11796e6b493cc4958df7ba0457287733440ed030965405433ce20fe4ab1bb3
- 全样本 n_trades：1344
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:26:20+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-adjusted OHLC and ex-date distributions reinvested at the open
BENCHMARK: SPY buy and hold; excess-return proxy BIL
ROBUSTNESS: in-sample only; default parameters fixed
IS fit_sessions=189: {"cagr": 0.1146120306878664, "ann_vol": 0.15640835506088058, "sharpe": 0.7723876999563802, "sharpe_excess": 0.7293826880590265, "max_drawdown": -0.33070432125149385, "total_return": 1.1363828626312795, "turnover": 3.3515791229369833, "n_trades": 1052}
IS fit_sessions=315: {"cagr": 0.1266588746456936, "ann_vol": 0.15567133403305858, "sharpe": 0.8442112695924924, "sharpe_excess": 0.800976823983997, "max_drawdown": -0.29828966821245195, "total_return": 1.3032525901220269, "turnover": 2.9485681374056756, "n_trades": 1072}
IS linear PCA: {"cagr": 0.11517578047587418, "ann_vol": 0.15698104555824158, "sharpe": 0.7733602072109963, "sharpe_excess": 0.7304723979854286, "max_drawdown": -0.3282291330896966, "total_return": 1.1439538429241805, "turnover": 3.083418650035236, "n_trades": 1052}
IS friction_multiple=2: {"cagr": 0.11225078837715885, "ann_vol": 0.15679081382286977, "sharpe": 0.7573415993922138, "sharpe_excess": 0.7144075537964435, "max_drawdown": -0.32668039841816654, "total_return": 1.10492056723578, "turnover": 3.046706087459596, "n_trades": 1050}
PARAM_COMBOS_TRIED: 5
ELAPSED_SECONDS: 1.26
STATUS: 已回测 / pending review
IS: {"cagr": 0.11563599134574964, "ann_vol": 0.15677532516852108, "sharpe": 0.776792668999463, "sharpe_excess": 0.7338506557665726, "max_drawdown": -0.3265918961187695, "total_return": 1.1501513652720354, "turnover": 3.0500808948613245, "n_trades": 1050}
OOS: {"cagr": 0.032836354921964794, "ann_vol": 0.13373635274084086, "sharpe": 0.3083802839551022, "sharpe_excess": 0.06841764470806204, "max_drawdown": -0.15065948513535155, "total_return": 0.06921559318898951, "turnover": 2.4647632261810144, "n_trades": 294}
FULL: {"cagr": 0.0961541147168663, "ann_vol": 0.1518075396352841, "sharpe": 0.6810122204355027, "sharpe_excess": 0.5984371831141625, "max_drawdown": -0.3265918961187695, "total_return": 1.2989753674654465, "turnover": 2.9163671867426713, "n_trades": 1344}
BENCHMARK_IS: {"cagr": 0.14751709580570127, "ann_vol": 0.1767108319798439, "sharpe": 0.8677199229487115, "sharpe_excess": 0.8296109137616532, "max_drawdown": -0.3372273754869102, "total_return": 1.6186473191740332, "turnover": 0.14279534252642015, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.023351416681833825, "ann_vol": 0.19240338712493588, "sharpe": 0.2160647055683506, "sharpe_excess": 0.0492896791195786, "max_drawdown": -0.2449234010504311, "total_return": 0.04897622980838845, "turnover": 0.0, "n_trades": 0}
BENCHMARK_FULL: {"cagr": 0.11788602593065267, "ann_vol": 0.18039698027517156, "sharpe": 0.7084566682550596, "sharpe_excess": 0.6389972921887461, "max_drawdown": -0.3372273754869102, "total_return": 1.7468987920650156, "turnover": 0.11017426208931234, "n_trades": 1}
RESULTS_JSON: {"strategy": "1085_nonlinear_factor_decomposition_via_kolmo", "data_range": {"start": "2015-01-02", "end": "2024-01-31"}, "is": {"cagr": 0.11563599134574964, "ann_vol": 0.15677532516852108, "sharpe": 0.776792668999463, "sharpe_excess": 0.7338506557665726, "max_drawdown": -0.3265918961187695, "total_return": 1.1501513652720354, "turnover": 3.0500808948613245, "n_trades": 1050}, "oos": {"cagr": 0.032836354921964794, "ann_vol": 0.13373635274084086, "sharpe": 0.3083802839551022, "sharpe_excess": 0.06841764470806204, "max_drawdown": -0.15065948513535155, "total_return": 0.06921559318898951, "turnover": 2.4647632261810144, "n_trades": 294}, "full": {"cagr": 0.0961541147168663, "ann_vol": 0.1518075396352841, "sharpe": 0.6810122204355027, "sharpe_excess": 0.5984371831141625, "max_drawdown": -0.3265918961187695, "total_return": 1.2989753674654465, "turnover": 2.9163671867426713, "n_trades": 1344}, "benchmark": {"cagr": 0.11788602593065267, "ann_vol": 0.18039698027517156, "sharpe": 0.7084566682550596, "sharpe_excess": 0.6389972921887461, "max_drawdown": -0.3372273754869102, "total_return": 1.7468987920650156, "turnover": 0.11017426208931234, "n_trades": 1}}
```
