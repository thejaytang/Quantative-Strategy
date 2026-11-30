# backtest_results — 1101_a_global_optimal_theory_of_portfolio_bey

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C561；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1101_a_global_optimal_theory_of_portfolio_bey && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:56:10 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1101_a_global_optimal_theory_of_portfolio_bey/logs/run_20261129_145610.log
- 日志 sha256：e8f8f9c4d498f5b1183b20b7a20db75cf6d0a52f6ce3d28b394e05c5fe0ec38a
- 全样本 n_trades：1250
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:50:42+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted quotes with causal ex-date total-return factors
ROBUSTNESS (IS only)
189 sessions / centroid IS metrics {"cagr": 0.039442002183835756, "ann_vol": 0.09551654894444067, "sharpe": 0.4528111884918927, "sharpe_excess": 0.4106551711975635, "max_drawdown": -0.19274786917929887, "total_return": 0.529218499877069, "turnover": 8.506713677244697, "n_trades": 786}
315 sessions / centroid IS metrics {"cagr": 0.04248391009366159, "ann_vol": 0.1001290169219676, "sharpe": 0.46562738918716146, "sharpe_excess": 0.4251183944563149, "max_drawdown": -0.17910903755571694, "total_return": 0.5790811481208864, "turnover": 7.619322452356169, "n_trades": 801}
252 sessions / incenter IS metrics {"cagr": 0.03430009481136209, "ann_vol": 0.10484110423491627, "sharpe": 0.3741321944767768, "sharpe_excess": 0.33574526249293263, "max_drawdown": -0.15653472549315417, "total_return": 0.44817685755964254, "turnover": 9.09427169251091, "n_trades": 774}
252 sessions / without_hurst IS metrics {"cagr": 0.05059383703205533, "ann_vol": 0.10381081387322955, "sharpe": 0.5274041359605073, "sharpe_excess": 0.48859411901994493, "max_drawdown": -0.1647791065901496, "total_return": 0.7193252547728441, "turnover": 4.760793527819191, "n_trades": 708}
IS metrics {"cagr": 0.04354470592054205, "ann_vol": 0.10154035766535052, "sharpe": 0.4705722016428022, "sharpe_excess": 0.43081417263194144, "max_drawdown": -0.15177768810576897, "total_return": 0.59681413355378, "turnover": 7.931938103597256, "n_trades": 785}
OOS metrics {"cagr": 0.14791320538268615, "ann_vol": 0.13032977591046693, "sharpe": 1.1239393801509852, "sharpe_excess": 0.9138030041397348, "max_drawdown": -0.13397181492272958, "total_return": 1.5597046066743725, "turnover": 7.575523388712878, "n_trades": 465}
FULL metrics {"cagr": 0.08233837263956212, "ann_vol": 0.11345699128280175, "sharpe": 0.7542615718478067, "sharpe_excess": 0.6399044090612687, "max_drawdown": -0.15177768810576897, "total_return": 3.087372493660326, "turnover": 7.795460836546301, "n_trades": 1250}
SPY IS benchmark {"cagr": 0.14297951476191417, "ann_vol": 0.16126783283121984, "sharpe": 0.9096183517452725, "sharpe_excess": 0.8839384678499072, "max_drawdown": -0.2713170030935489, "total_return": 3.3378183118928737, "turnover": 0.09098238227258829, "n_trades": 1}
SPY OOS benchmark {"cagr": 0.14939420771719547, "ann_vol": 0.1995830832042906, "sharpe": 0.797836746386975, "sharpe_excess": 0.6606629086361028, "max_drawdown": -0.3371726392350438, "total_return": 1.5822903974639408, "turnover": 0.0, "n_trades": 0}
SPY FULL benchmark {"cagr": 0.145431569456151, "ann_vol": 0.17690111257874405, "sharpe": 0.8563820169031985, "sharpe_excess": 0.7827524321723688, "max_drawdown": -0.3371726392350435, "total_return": 10.201506572744263, "turnover": 0.05614367790995802, "n_trades": 1}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1101_ a_global_optimal_theory_of_portfolio_bey", "data_range": {"start": "2009-01-05", "end": "2026-10-30"}, "is": {"cagr": 0.04354470592054205, "ann_vol": 0.10154035766535052, "sharpe": 0.4705722016428022, "sharpe_excess": 0.43081417263194144, "max_drawdown": -0.15177768810576897, "total_return": 0.59681413355378, "turnover": 7.931938103597256, "n_trades": 785}, "oos": {"cagr": 0.14791320538268615, "ann_vol": 0.13032977591046693, "sharpe": 1.1239393801509852, "sharpe_excess": 0.9138030041397348, "max_drawdown": -0.13397181492272958, "total_return": 1.5597046066743725, "turnover": 7.575523388712878, "n_trades": 465}, "full": {"cagr": 0.08233837263956212, "ann_vol": 0.11345699128280175, "sharpe": 0.7542615718478067, "sharpe_excess": 0.6399044090612687, "max_drawdown": -0.15177768810576897, "total_return": 3.087372493660326, "turnover": 7.795460836546301, "n_trades": 1250}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.14297951476191417, "ann_vol": 0.16126783283121984, "sharpe": 0.9096183517452725, "sharpe_excess": 0.8839384678499072, "max_drawdown": -0.2713170030935489, "total_return": 3.3378183118928737, "turnover": 0.09098238227258829, "n_trades": 1}, "oos": {"cagr": 0.14939420771719547, "ann_vol": 0.1995830832042906, "sharpe": 0.797836746386975, "sharpe_excess": 0.6606629086361028, "max_drawdown": -0.3371726392350438, "total_return": 1.5822903974639408, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.145431569456151, "ann_vol": 0.17690111257874405, "sharpe": 0.8563820169031985, "sharpe_excess": 0.7827524321723688, "max_drawdown": -0.3371726392350435, "total_return": 10.201506572744263, "turnover": 0.05614367790995802, "n_trades": 1}}}
```
