# backtest_results — 917_portfolio_optimization_with_robust_covar

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C344；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/917_portfolio_optimization_with_robust_covar && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:09:16 CET；耗时：21s；退出码：0
- 日志路径：/workspace/investment-system/strategies/917_portfolio_optimization_with_robust_covar/logs/run_20261128_060916.log
- 日志 sha256：bab5140adfc5782686063fab2b7112f5a7e55cd5b14c53bb80cf37355edc2cd1
- 全样本 n_trades：4137
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:06:08+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; ex-date distributions reinvested at open
ROBUSTNESS (IS ONLY)
gerber_threshold=0.3 {"cagr": 0.09687610744371211, "ann_vol": 0.1520321096141135, "sharpe": 0.6846059763800948, "sharpe_excess": 0.5788450235181714, "max_drawdown": -0.32402586362312824, "total_return": 1.1896931941737003, "turnover": 1.220528948470626, "n_trades": 3615}
gerber_threshold=0.5 {"cagr": 0.09544947415398664, "ann_vol": 0.15261449843221891, "sharpe": 0.6740571237720527, "sharpe_excess": 0.568697897857077, "max_drawdown": -0.32669712270011175, "total_return": 1.1656701489726635, "turnover": 1.3105922906121386, "n_trades": 3621}
cvar_limit=0.045 {"cagr": 0.08531641543276391, "ann_vol": 0.14599934872849707, "sharpe": 0.6341982066472599, "sharpe_excess": 0.5240302180061858, "max_drawdown": -0.328111922194802, "total_return": 1.0016243691760605, "turnover": 1.1688199307046037, "n_trades": 2865}
cvar_limit=0.055 {"cagr": 0.10282245614539298, "ann_vol": 0.15396999205295236, "sharpe": 0.713055770486943, "sharpe_excess": 0.6086320439813419, "max_drawdown": -0.32851356303479484, "total_return": 1.2923745001071865, "turnover": 1.0871694843707764, "n_trades": 3987}
cost_and_slippage_multiplier=2 {"cagr": 0.08968947022774265, "ann_vol": 0.1528847154375096, "sharpe": 0.638653947563873, "sharpe_excess": 0.5334824895220064, "max_drawdown": -0.32944631590108886, "total_return": 1.0710245670324667, "turnover": 1.1015904617661445, "n_trades": 3606}
IS {"cagr": 0.09631218856325607, "ann_vol": 0.15287231949148902, "sharpe": 0.6783342385086134, "sharpe_excess": 0.5731477389081954, "max_drawdown": -0.32851356296935796, "total_return": 1.1801694322625802, "turnover": 1.1028804633038976, "n_trades": 3606}
OOS {"cagr": 0.061760705554323225, "ann_vol": 0.11679509096780243, "sharpe": 0.5715757661213432, "sharpe_excess": 0.1971443923808598, "max_drawdown": -0.10196402723266706, "total_return": 0.09405705975882439, "turnover": 0.9190475272191774, "n_trades": 531}
FULL {"cagr": 0.09104615867230925, "ann_vol": 0.14799262495416862, "sharpe": 0.6631689311087883, "sharpe_excess": 0.5264155505213762, "max_drawdown": -0.32851356296935796, "total_return": 1.3852297588372742, "turnover": 1.0752397115775556, "n_trades": 4137}
BENCHMARK SPY {"is": {"cagr": 0.1440071114651067, "ann_vol": 0.18035731979963773, "sharpe": 0.836717328239478, "sharpe_excess": 0.7476366450054287, "max_drawdown": -0.3372273754869103, "total_return": 2.1279009736836776, "turnover": 0.11733220098447303, "n_trades": 1}, "oos": {"cagr": 0.17638638875566115, "ann_vol": 0.17847739401830912, "sharpe": 0.998763710387987, "sharpe_excess": 0.7528258315464714, "max_drawdown": -0.18753270723339677, "total_return": 0.27592452829396463, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1488180580101781, "ann_vol": 0.1800416538314366, "sharpe": 0.8610239884274018, "sharpe_excess": 0.7485535927196683, "max_drawdown": -0.3372273754869103, "total_return": 2.9909655743975736, "turnover": 0.09969036646890787, "n_trades": 1}}
CVaR_TARGETS {"filled": 522, "near_cap": 185, "reduced_exposure": 84}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: prior-close signals; next-session-or-later open fills; no delayed-release inputs; ex-date distributions and split-adjusted price ratios; fixed defaults and IS-only robustness
RESULTS_JSON: {"strategy": "917_ portfolio_optimization_with_robust_covar", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.09631218856325607, "ann_vol": 0.15287231949148902, "sharpe": 0.6783342385086134, "sharpe_excess": 0.5731477389081954, "max_drawdown": -0.32851356296935796, "total_return": 1.1801694322625802, "turnover": 1.1028804633038976, "n_trades": 3606}, "oos": {"cagr": 0.061760705554323225, "ann_vol": 0.11679509096780243, "sharpe": 0.5715757661213432, "sharpe_excess": 0.1971443923808598, "max_drawdown": -0.10196402723266706, "total_return": 0.09405705975882439, "turnover": 0.9190475272191774, "n_trades": 531}, "full": {"cagr": 0.09104615867230925, "ann_vol": 0.14799262495416862, "sharpe": 0.6631689311087883, "sharpe_excess": 0.5264155505213762, "max_drawdown": -0.32851356296935796, "total_return": 1.3852297588372742, "turnover": 1.0752397115775556, "n_trades": 4137}, "benchmark": {"name": "SPY", "cagr": 0.1488180580101781, "ann_vol": 0.1800416538314366, "sharpe": 0.8610239884274018, "sharpe_excess": 0.7485535927196683, "max_drawdown": -0.3372273754869103, "total_return": 2.9909655743975736, "turnover": 0.09969036646890787, "n_trades": 1, "is": {"cagr": 0.1440071114651067, "ann_vol": 0.18035731979963773, "sharpe": 0.836717328239478, "sharpe_excess": 0.7476366450054287, "max_drawdown": -0.3372273754869103, "total_return": 2.1279009736836776, "turnover": 0.11733220098447303, "n_trades": 1}, "oos": {"cagr": 0.17638638875566115, "ann_vol": 0.17847739401830912, "sharpe": 0.998763710387987, "sharpe_excess": 0.7528258315464714, "max_drawdown": -0.18753270723339677, "total_return": 0.27592452829396463, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1488180580101781, "ann_vol": 0.1800416538314366, "sharpe": 0.8610239884274018, "sharpe_excess": 0.7485535927196683, "max_drawdown": -0.3372273754869103, "total_return": 2.9909655743975736, "turnover": 0.09969036646890787, "n_trades": 1}}}
```
