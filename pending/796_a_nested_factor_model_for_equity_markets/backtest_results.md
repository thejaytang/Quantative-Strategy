# backtest_results — 796_a_nested_factor_model_for_equity_markets

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C327；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/796_a_nested_factor_model_for_equity_markets && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 20:00:39 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/796_a_nested_factor_model_for_equity_markets/logs/run_20261127_200039.log
- 日志 sha256：f78ba998f9b07f65271f6592d3c41f03f7c5268ce4e3fffd78e5e09d29c78464
- 全样本 n_trades：451
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:58:40+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return OHLC; price ratios and fractional exposure
ROBUSTNESS: in-sample only
ROBUSTNESS lookback_441: {"cagr": 0.10298500005634414, "ann_vol": 0.12189244250322193, "sharpe": 0.8654152296951287, "sharpe_excess": 0.8309349491983945, "max_drawdown": -0.1748072996405713, "total_return": 1.6608497703115668, "turnover": 3.3643015496543884, "n_trades": 229}
ROBUSTNESS lookback_567: {"cagr": 0.10249939102043104, "ann_vol": 0.12237068595395194, "sharpe": 0.8589137393545236, "sharpe_excess": 0.8245779974394256, "max_drawdown": -0.17534178935596312, "total_return": 1.6491765991932552, "turnover": 3.358288970682566, "n_trades": 225}
ROBUSTNESS market_only: {"cagr": 0.10187761154193686, "ann_vol": 0.12229067893866279, "sharpe": 0.8547799844508863, "sharpe_excess": 0.8204212920228248, "max_drawdown": -0.1751510421637702, "total_return": 1.6342974174648526, "turnover": 3.4767409879231996, "n_trades": 212}
ROBUSTNESS double_friction: {"cagr": 0.09894258094474351, "ann_vol": 0.12213554072155, "sharpe": 0.833865284779121, "sharpe_excess": 0.7994847897999781, "max_drawdown": -0.1791240307061429, "total_return": 1.5650723378064955, "turnover": 3.3664205236190075, "n_trades": 226}
PARAM_COMBOS_TRIED: 5
LOOKAHEAD_CHECK: configured session lag and opening-only fill; OHLC after its close; BIL used for reporting only; adjusted-price scale and IS prefix checks passed.
已回测 | 待审查
IS: {"cagr": 0.10264924976863199, "ann_vol": 0.12211509822008615, "sharpe": 0.8615671385316953, "sharpe_excess": 0.8271554332588438, "max_drawdown": -0.17497076830559077, "total_return": 1.6527740092070937, "turnover": 3.366894353018732, "n_trades": 226}
OOS: {"cagr": 0.09261966843456548, "ann_vol": 0.13378893861547975, "sharpe": 0.7293031401287063, "sharpe_excess": 0.5337574154127932, "max_drawdown": -0.21691992494469314, "total_return": 0.6990394586471314, "turnover": 4.339291004631498, "n_trades": 225}
FULL: {"cagr": 0.09887990827933724, "ann_vol": 0.12659978929985793, "sharpe": 0.808438393355057, "sharpe_excess": 0.7102750750679148, "max_drawdown": -0.21691992494469337, "total_return": 3.5071677165164203, "turnover": 3.731301448106219, "n_trades": 451}
BENCHMARK SPY: {"cagr": 0.13979635963810932, "ann_vol": 0.17208486261994524, "sharpe": 0.8468295632945003, "sharpe_excess": 0.774526180694645, "max_drawdown": -0.3371726217076918, "total_return": 7.080387884088955, "turnover": 0.06256169278038065, "n_trades": 1}
RESULTS_JSON: {"strategy": "796_ a_nested_factor_model_for_equity_markets", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "warmup_start": "2007-06-01", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.10264924976863199, "ann_vol": 0.12211509822008615, "sharpe": 0.8615671385316953, "sharpe_excess": 0.8271554332588438, "max_drawdown": -0.17497076830559077, "total_return": 1.6527740092070937, "turnover": 3.366894353018732, "n_trades": 226}, "oos": {"cagr": 0.09261966843456548, "ann_vol": 0.13378893861547975, "sharpe": 0.7293031401287063, "sharpe_excess": 0.5337574154127932, "max_drawdown": -0.21691992494469314, "total_return": 0.6990394586471314, "turnover": 4.339291004631498, "n_trades": 225}, "full": {"cagr": 0.09887990827933724, "ann_vol": 0.12659978929985793, "sharpe": 0.808438393355057, "sharpe_excess": 0.7102750750679148, "max_drawdown": -0.21691992494469337, "total_return": 3.5071677165164203, "turnover": 3.731301448106219, "n_trades": 451}, "benchmark": {"cagr": 0.13979635963810932, "ann_vol": 0.17208486261994524, "sharpe": 0.8468295632945003, "sharpe_excess": 0.774526180694645, "max_drawdown": -0.3371726217076918, "total_return": 7.080387884088955, "turnover": 0.06256169278038065, "n_trades": 1}}
```
