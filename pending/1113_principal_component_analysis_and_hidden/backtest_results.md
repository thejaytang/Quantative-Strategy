# backtest_results — 1113_principal_component_analysis_and_hidden

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C573；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1113_principal_component_analysis_and_hidden && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:19:02 CET；耗时：18s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1113_principal_component_analysis_and_hidden/logs/run_20261129_151902.log
- 日志 sha256：53a43f7f52018dc4c644732ac8a77aa7323b98053a98017ff67ff206368098a8
- 全样本 n_trades：2310
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:15:16+00:00
PRICE_ADJUSTMENT: Yahoo Finance via yfinance auto_adjust=True, split/dividend-adjusted OHLC
ROBUSTNESS_IS: [{"retained_variance": 0.75, "hmm_fits_without_convergence": 0, "cagr": 0.07370252699259683, "ann_vol": 0.13179963510412798, "sharpe": 0.6057142638768842, "sharpe_excess": 0.577070371795096, "max_drawdown": -0.20369512391614775, "total_return": 0.5312945629385, "turnover": 10.940167407760711, "n_trades": 1033}, {"retained_variance": 0.9, "hmm_fits_without_convergence": 0, "cagr": 0.043609628241619625, "ann_vol": 0.13538140861630207, "sharpe": 0.3831821799433454, "sharpe_excess": 0.3554640894806939, "max_drawdown": -0.2804431904853313, "total_return": 0.29146111867763724, "turnover": 11.94572781262606, "n_trades": 1042}, {"retained_variance": 0.85, "slippage_bps": 15, "hmm_fits_without_convergence": 2, "cagr": 0.04641389075850655, "ann_vol": 0.1330209718783561, "sharpe": 0.40780488963076517, "sharpe_excess": 0.379691638353382, "max_drawdown": -0.2567078690049406, "total_return": 0.3123950985814914, "turnover": 9.308772378817457, "n_trades": 1018}]
HMM_FIT_DIAGNOSTICS: {"windows": 678, "without_convergence": 2}
LOOKAHEAD_CHECK: Friday decision uses completed exchange closes; later session open sizes fills. BIL is used only in metrics. Price ratios remove constant split/dividend back-adjustment scale. Appending OOS data preserved IS targets; variants used IS dates only.
IS: {"cagr": 0.05620785657321248, "ann_vol": 0.13286199460362363, "sharpe": 0.4782585023746049, "sharpe_excess": 0.45008888560373306, "max_drawdown": -0.24368136773903504, "total_return": 0.38773925916582663, "turnover": 9.318083329431289, "n_trades": 1018}
BENCHMARK_SPY_IS: {"cagr": 0.11682019139848054, "ann_vol": 0.128246811931506, "sharpe": 0.925919706054294, "sharpe_excess": 0.896387403489873, "max_drawdown": -0.1934892700523655, "total_return": 0.9387362165142514, "turnover": 0.16677067774412216, "n_trades": 1}
OOS: {"cagr": 0.10969950226843062, "ann_vol": 0.19670695066612637, "sharpe": 0.6278784265910259, "sharpe_excess": 0.49932682048533655, "max_drawdown": -0.3059807537955782, "total_return": 1.068808027915515, "turnover": 19.26223588057314, "n_trades": 1292}
BENCHMARK_SPY_OOS: {"cagr": 0.17223660731578572, "ann_vol": 0.19775770280580643, "sharpe": 0.9029494656860184, "sharpe_excess": 0.7749491758420846, "max_drawdown": -0.33717252250853647, "total_return": 2.033971361561825, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.08466986841393487, "ann_vol": 0.17021302545678285, "sharpe": 0.5629268389975902, "sharpe_excess": 0.47283629356151446, "max_drawdown": -0.3059807537955783, "total_return": 1.8709661200157575, "turnover": 14.670287760626907, "n_trades": 2310}
BENCHMARK_SPY_FULL: {"cagr": 0.14631307165697627, "ann_vol": 0.16923124950118731, "sharpe": 0.8919297662004192, "sharpe_excess": 0.8011501725592417, "max_drawdown": -0.33717252250853647, "total_return": 4.882070158526979, "turnover": 0.07701031296441116, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "1113_principal_component_analysis_and_hidden", "data_range": ["2013-01-02", "2025-12-31"], "is": {"cagr": 0.05620785657321248, "ann_vol": 0.13286199460362363, "sharpe": 0.4782585023746049, "sharpe_excess": 0.45008888560373306, "max_drawdown": -0.24368136773903504, "total_return": 0.38773925916582663, "turnover": 9.318083329431289, "n_trades": 1018}, "oos": {"cagr": 0.10969950226843062, "ann_vol": 0.19670695066612637, "sharpe": 0.6278784265910259, "sharpe_excess": 0.49932682048533655, "max_drawdown": -0.3059807537955782, "total_return": 1.068808027915515, "turnover": 19.26223588057314, "n_trades": 1292}, "full": {"cagr": 0.08466986841393487, "ann_vol": 0.17021302545678285, "sharpe": 0.5629268389975902, "sharpe_excess": 0.47283629356151446, "max_drawdown": -0.3059807537955783, "total_return": 1.8709661200157575, "turnover": 14.670287760626907, "n_trades": 2310}, "benchmark": {"cagr": 0.14631307165697627, "ann_vol": 0.16923124950118731, "sharpe": 0.8919297662004192, "sharpe_excess": 0.8011501725592417, "max_drawdown": -0.33717252250853647, "total_return": 4.882070158526979, "turnover": 0.07701031296441116, "n_trades": 1}}
```
