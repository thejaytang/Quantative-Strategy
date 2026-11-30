# backtest_results — 571_robust_and_sparse_portfolio_selection_qu

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C177；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/571_robust_and_sparse_portfolio_selection_qu && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 11:58:49 CET；耗时：55s；退出码：0
- 日志路径：/workspace/investment-system/strategies/571_robust_and_sparse_portfolio_selection_qu/logs/run_20261127_115849.log
- 日志 sha256：4acd28980edd26b87503fe52bf5ef9bb5dbc35583a2382a70f4cb0ab31bdc5fc
- 全样本 n_trades：1150
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T10:55:12+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True adjusted close (total return)
RISK_FREE_PROXY: BIL adjusted close-to-close return
ROBUSTNESS (IS only)
ROBUSTNESS lower_uncertainty {"uncertainty_radius": 0.75} {"cagr": 0.23768624192955023, "ann_vol": 0.18522713711477587, "sharpe": 1.2454098157145637, "sharpe_excess": 1.2119413433502828, "max_drawdown": -0.21639506448773171, "total_return": 3.4473067545745764, "turnover": 7.505402626968208, "n_trades": 581, "mean_target_positions": 5.380952380952381}
ROBUSTNESS higher_uncertainty {"uncertainty_radius": 1.25} {"cagr": 0.2328190259903622, "ann_vol": 0.17922728159453796, "sharpe": 1.2589876108641191, "sharpe_excess": 1.2244052286928722, "max_drawdown": -0.19868059744788769, "total_return": 3.3263505679703735, "turnover": 7.751276794852884, "n_trades": 656, "mean_target_positions": 6.059523809523809}
ROBUSTNESS lower_position_penalty {"position_penalty_bps": 25.0} {"cagr": 0.2320359425921492, "ann_vol": 0.18242392886088826, "sharpe": 1.2366077343018609, "sharpe_excess": 1.20264470722891, "max_drawdown": -0.20847430941746148, "total_return": 3.30715580727764, "turnover": 7.6134201834372695, "n_trades": 626, "mean_target_positions": 5.761904761904762}
ROBUSTNESS higher_position_penalty {"position_penalty_bps": 75.0} {"cagr": 0.23203594259214944, "ann_vol": 0.18242392886088826, "sharpe": 1.236607734301862, "sharpe_excess": 1.2026447072289108, "max_drawdown": -0.20847430941746137, "total_return": 3.3071558072776464, "turnover": 7.613420183437273, "n_trades": 626, "mean_target_positions": 5.761904761904762}
ROBUSTNESS higher_execution_cost {"cost_bps": 10.0, "slippage_bps": 10.0} {"cagr": 0.22269380902571023, "ann_vol": 0.18243778580615494, "sharpe": 1.194738405197272, "sharpe_excess": 1.1608044738495646, "max_drawdown": -0.21001250144861805, "total_return": 3.0837320889662214, "turnover": 7.611516057881628, "n_trades": 626, "mean_target_positions": 5.761904761904762}
DEFAULT_IS_MEAN_TARGET_POSITIONS: 5.762
IS: {"cagr": 0.23203594259214944, "ann_vol": 0.18242392886088826, "sharpe": 1.2366077343018624, "sharpe_excess": 1.2026447072289113, "max_drawdown": -0.2084743094174617, "total_return": 3.3071558072776464, "turnover": 7.613420183437269, "n_trades": 626}
BENCHMARK SPY IS: {"cagr": 0.14162983293562736, "ann_vol": 0.12780281827845197, "sharpe": 1.1015901029192736, "sharpe_excess": 1.0539007841788701, "max_drawdown": -0.1934889264269566, "total_return": 1.5267792907093165, "turnover": 0.14287641983442212, "n_trades": 1}
OOS: {"cagr": 0.18527550811177385, "ann_vol": 0.2615844129248442, "sharpe": 0.7830311257761295, "sharpe_excess": 0.6829545745819009, "max_drawdown": -0.308099377799656, "total_return": 1.7734862234944435, "turnover": 7.413398884576525, "n_trades": 524}
BENCHMARK SPY OOS: {"cagr": 0.14987692461676105, "ann_vol": 0.20744359907414264, "sharpe": 0.7793238850719968, "sharpe_excess": 0.653093309304195, "max_drawdown": -0.3371726217076919, "total_return": 1.3120576250641713, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.210223206579911, "ann_vol": 0.22242263149086483, "sharpe": 0.9711871021839267, "sharpe_excess": 0.9019702329661328, "max_drawdown": -0.3080993777996558, "total_return": 10.945837293928655, "turnover": 7.521177945308217, "n_trades": 1150}
BENCHMARK SPY FULL: {"cagr": 0.1454298758238588, "ann_vol": 0.16922556370954378, "sharpe": 0.8888439703910276, "sharpe_excess": 0.7980634153102901, "max_drawdown": -0.3371726217076918, "total_return": 4.842059325938728, "turnover": 0.07698723295053571, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "571_robust_and_sparse_portfolio_selection_qu", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.23203594259214944, "ann_vol": 0.18242392886088826, "sharpe": 1.2366077343018624, "sharpe_excess": 1.2026447072289113, "max_drawdown": -0.2084743094174617, "total_return": 3.3071558072776464, "turnover": 7.613420183437269, "n_trades": 626}, "oos": {"cagr": 0.18527550811177385, "ann_vol": 0.2615844129248442, "sharpe": 0.7830311257761295, "sharpe_excess": 0.6829545745819009, "max_drawdown": -0.308099377799656, "total_return": 1.7734862234944435, "turnover": 7.413398884576525, "n_trades": 524}, "full": {"cagr": 0.210223206579911, "ann_vol": 0.22242263149086483, "sharpe": 0.9711871021839267, "sharpe_excess": 0.9019702329661328, "max_drawdown": -0.3080993777996558, "total_return": 10.945837293928655, "turnover": 7.521177945308217, "n_trades": 1150}, "benchmark": {"name": "SPY", "cagr": 0.1454298758238588, "ann_vol": 0.16922556370954378, "sharpe": 0.8888439703910276, "sharpe_excess": 0.7980634153102901, "max_drawdown": -0.3371726217076918, "total_return": 4.842059325938728, "turnover": 0.07698723295053571, "n_trades": 1, "is": {"cagr": 0.14162983293562736, "ann_vol": 0.12780281827845197, "sharpe": 1.1015901029192736, "sharpe_excess": 1.0539007841788701, "max_drawdown": -0.1934889264269566, "total_return": 1.5267792907093165, "turnover": 0.14287641983442212, "n_trades": 1}, "oos": {"cagr": 0.14987692461676105, "ann_vol": 0.20744359907414264, "sharpe": 0.7793238850719968, "sharpe_excess": 0.653093309304195, "max_drawdown": -0.3371726217076919, "total_return": 1.3120576250641713, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1454298758238588, "ann_vol": 0.16922556370954378, "sharpe": 0.8888439703910276, "sharpe_excess": 0.7980634153102901, "max_drawdown": -0.3371726217076918, "total_return": 4.842059325938728, "turnover": 0.07698723295053571, "n_trades": 1}}}
```
