# backtest_results — 569_portfolio_optimization_of_indonesian_ban

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C176；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/569_portfolio_optimization_of_indonesian_ban && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 11:17:19 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/569_portfolio_optimization_of_indonesian_ban/logs/run_20261127_111719.log
- 日志 sha256：f313386b385cdef6f96439bc3424dfa90cfb8a27a910ff97bd77244b72ad3083
- 全样本 n_trades：157
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T10:14:18+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return closes
SHARPE_EXCESS_PROXY: BIL realized daily total return
OFFICIAL_PARAMETERS: {"lookback_sessions": 252, "subwindow_sessions": 90, "risk_aversion": 5.0, "execution_lag_sessions": 1, "cost_bps": 5.0, "slippage_bps": 5.0}
ROBUSTNESS (IS only)
{"parameters": {"lookback_sessions": 252, "subwindow_sessions": 90, "risk_aversion": 3.0, "execution_lag_sessions": 1, "cost_bps": 5.0, "slippage_bps": 5.0}, "covariance_bounds_loaded": 2, "is": {"cagr": 0.10066012878331487, "ann_vol": 0.34563059993519657, "sharpe": 0.44751179601455393, "sharpe_excess": 0.43599172088274735, "max_drawdown": -0.6253806580006049, "total_return": 1.8665473945988542, "turnover": 2.0707253799379535, "n_trades": 102}}
{"parameters": {"lookback_sessions": 252, "subwindow_sessions": 90, "risk_aversion": 8.0, "execution_lag_sessions": 1, "cost_bps": 5.0, "slippage_bps": 5.0}, "covariance_bounds_loaded": 2, "is": {"cagr": 0.09869336210404223, "ann_vol": 0.34585609391943845, "sharpe": 0.44249014529722536, "sharpe_excess": 0.43097824378671706, "max_drawdown": -0.6280323984278849, "total_return": 1.8108033714225704, "turnover": 1.7350557073877086, "n_trades": 108}}
{"parameters": {"lookback_sessions": 252, "subwindow_sessions": 75, "risk_aversion": 5.0, "execution_lag_sessions": 1, "cost_bps": 5.0, "slippage_bps": 5.0}, "covariance_bounds_loaded": 1, "is": {"cagr": 0.08765280128643371, "ann_vol": 0.34351116635300594, "sharpe": 0.4137628916314482, "sharpe_excess": 0.40216789943156495, "max_drawdown": -0.6308367641059238, "total_return": 1.5157593556304372, "turnover": 2.754811023821792, "n_trades": 91}}
{"parameters": {"lookback_sessions": 252, "subwindow_sessions": 105, "risk_aversion": 5.0, "execution_lag_sessions": 1, "cost_bps": 5.0, "slippage_bps": 5.0}, "covariance_bounds_loaded": 0, "is": {"cagr": 0.08599019857458101, "ann_vol": 0.3370209637499061, "sharpe": 0.4110451440527632, "sharpe_excess": 0.3992724800472292, "max_drawdown": -0.5829589156267279, "total_return": 1.47385437102999, "turnover": 2.508452666627313, "n_trades": 86}}
{"parameters": {"lookback_sessions": 252, "subwindow_sessions": 90, "risk_aversion": 5.0, "execution_lag_sessions": 1, "cost_bps": 10.0, "slippage_bps": 10.0}, "covariance_bounds_loaded": 2, "is": {"cagr": 0.09719365320141637, "ann_vol": 0.34626074639670784, "sharpe": 0.43826151038810934, "sharpe_excess": 0.42676045693688885, "max_drawdown": -0.6303226872900847, "total_return": 1.7689612779776898, "turnover": 1.798765530523387, "n_trades": 95}}
DATA_RANGE: 2009-01-05 to 2025-12-31
IS_END: 2019-12-31
OOS_START: 2020-01-02
COVARIANCE_BOUNDS_LOADED: 2
IS: {"cagr": 0.09917139264006525, "ann_vol": 0.3462854820975241, "sharpe": 0.44345585051579584, "sharpe_excess": 0.43195534819639775, "max_drawdown": -0.6294938642770515, "total_return": 1.8242607769264803, "turnover": 1.7999320953583637, "n_trades": 95}
BENCHMARK IS (monthly equal weight): {"cagr": 0.11623985294882355, "ann_vol": 0.3865518799755936, "sharpe": 0.4754090304553351, "sharpe_excess": 0.4650495232966142, "max_drawdown": -0.7064330403356581, "total_return": 2.344915832656545, "turnover": 0.47901426038074, "n_trades": 528}
OOS: {"cagr": 0.1400984338895881, "ann_vol": 0.32016738411917967, "sharpe": 0.569251603183845, "sharpe_excess": 0.4876307681425337, "max_drawdown": -0.43671133852610156, "total_return": 1.1915442689790825, "turnover": 2.9200262075864365, "n_trades": 62}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.1362577732218344, "ann_vol": 0.332410279058505, "sharpe": 0.550544051080625, "sharpe_excess": 0.47183858574487614, "max_drawdown": -0.5031779719755343, "total_return": 1.1477346237842108, "turnover": 0.31691107195507034, "n_trades": 288}
FULL: {"cagr": 0.11343785230613679, "ann_vol": 0.3372667340539483, "sharpe": 0.4853247811303558, "sharpe_excess": 0.45034909170356474, "max_drawdown": -0.6294938642770515, "total_return": 5.189492519775645, "turnover": 2.195043655882325, "n_trades": 157}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.12326056229773119, "ann_vol": 0.36832361425283994, "sharpe": 0.4982054766140592, "sharpe_excess": 0.46611060075759453, "max_drawdown": -0.7064330403356581, "total_return": 6.183991547440424, "turnover": 0.42183259765655046, "n_trades": 816}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "569_ portfolio_optimization_of_indonesian_ban", "data_range": {"start": "2009-01-05", "end": "2025-12-31"}, "is": {"cagr": 0.09917139264006525, "ann_vol": 0.3462854820975241, "sharpe": 0.44345585051579584, "sharpe_excess": 0.43195534819639775, "max_drawdown": -0.6294938642770515, "total_return": 1.8242607769264803, "turnover": 1.7999320953583637, "n_trades": 95}, "oos": {"cagr": 0.1400984338895881, "ann_vol": 0.32016738411917967, "sharpe": 0.569251603183845, "sharpe_excess": 0.4876307681425337, "max_drawdown": -0.43671133852610156, "total_return": 1.1915442689790825, "turnover": 2.9200262075864365, "n_trades": 62}, "full": {"cagr": 0.11343785230613679, "ann_vol": 0.3372667340539483, "sharpe": 0.4853247811303558, "sharpe_excess": 0.45034909170356474, "max_drawdown": -0.6294938642770515, "total_return": 5.189492519775645, "turnover": 2.195043655882325, "n_trades": 157}, "benchmark": {"cagr": 0.12326056229773119, "ann_vol": 0.36832361425283994, "sharpe": 0.4982054766140592, "sharpe_excess": 0.46611060075759453, "max_drawdown": -0.7064330403356581, "total_return": 6.183991547440424, "turnover": 0.42183259765655046, "n_trades": 816}}
```
