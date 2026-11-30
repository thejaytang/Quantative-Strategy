# backtest_results — 828_finding_near_optimal_portfolios_with_qua

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C419；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/828_finding_near_optimal_portfolios_with_qua && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 03:56:20 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/828_finding_near_optimal_portfolios_with_qua/logs/run_20261128_035620.log
- 日志 sha256：5e9cfb28a0745769870b42609a75580e4f0eccb747dcac8335027fe1f0dfc717
- 全样本 n_trades：1881
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T02:54:05.631018+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (auto_adjust=False), cash distributions modeled separately
ROBUSTNESS (IS only, fixed variants)
tighter_region: {"cagr": 0.05122833978131025, "ann_vol": 0.14266095819670907, "sharpe": 0.42170681137978777, "sharpe_excess": 0.40464461241114125, "max_drawdown": -0.2085720685061042, "total_return": 0.6467444416956585, "turnover": 72.40842504098195, "n_trades": 1094}
wider_region: {"cagr": 0.03649540165612142, "ann_vol": 0.13591465688420692, "sharpe": 0.3318647170027701, "sharpe_excess": 0.31403327591741287, "max_drawdown": -0.2071578340843211, "total_return": 0.4302985418420102, "turnover": 76.58348265707727, "n_trades": 1123}
shorter_window: {"cagr": 0.0147180576479633, "ann_vol": 0.14030031653007044, "sharpe": 0.17442090246040698, "sharpe_excess": 0.15728217980528617, "max_drawdown": -0.239175254141609, "total_return": 0.15705277922035998, "turnover": 90.15385314832409, "n_trades": 1112}
double_friction: {"cagr": 0.04443011225993021, "ann_vol": 0.1383452128931541, "sharpe": 0.38356969515665684, "sharpe_excess": 0.366018914967258, "max_drawdown": -0.20854450521355716, "total_return": 0.5434557151450898, "turnover": 74.33778415235531, "n_trades": 1085}
mean_variance_reference: {"cagr": 0.059547551770844365, "ann_vol": 0.15166823854356856, "sharpe": 0.4574172433831181, "sharpe_excess": 0.44132862111372184, "max_drawdown": -0.2299982868327335, "total_return": 0.7815818756870998, "turnover": 67.15812143630302, "n_trades": 288}
QD_DIAGNOSTICS: {"rebalance_count": 204, "niches": 64, "median_qualifying_niches": 1.0, "months_with_multiple_qualifying_niches": 78}
STRATEGY IS: {"cagr": 0.04833382867625424, "ann_vol": 0.1383514317658983, "sharpe": 0.41052711283802856, "sharpe_excess": 0.39295246832584557, "max_drawdown": -0.20680341225135268, "total_return": 0.602029880746934, "turnover": 74.37817269435618, "n_trades": 1085}
BENCHMARK IS: {"cagr": 0.07427397292653737, "ann_vol": 0.09953787454402196, "sharpe": 0.7696329042283891, "sharpe_excess": 0.7440044032716996, "max_drawdown": -0.17560572487271464, "total_return": 1.0448273709236724, "turnover": 4.194304975353881, "n_trades": 1200}
STRATEGY OOS: {"cagr": 0.16519073974685217, "ann_vol": 0.16420971025029316, "sharpe": 1.013705635120096, "sharpe_excess": 0.8598172139719781, "max_drawdown": -0.25691452376569646, "total_return": 1.9088762790661162, "turnover": 43.29154214519375, "n_trades": 796}
BENCHMARK OOS: {"cagr": 0.10225564330502013, "ann_vol": 0.11169781011748615, "sharpe": 0.9277828898171284, "sharpe_excess": 0.7012278888773968, "max_drawdown": -0.20309522724351137, "total_return": 0.9738091997905691, "turnover": 2.3910489138530817, "n_trades": 840}
STRATEGY FULL: {"cagr": 0.0949416168965107, "ann_vol": 0.1495572163576337, "sharpe": 0.681574499852472, "sharpe_excess": 0.6024399336458619, "max_drawdown": -0.2569145237656977, "total_return": 3.6601067184598453, "turnover": 117.66971483954991, "n_trades": 1881}
BENCHMARK FULL: {"cagr": 0.08570415780634044, "ann_vol": 0.10470462831353251, "sharpe": 0.8378862238412804, "sharpe_excess": 0.7241544079626756, "max_drawdown": -0.2030952272435118, "total_return": 3.0360990767126843, "turnover": 6.585353889206962, "n_trades": 2040}
PARAM_COMBOS_TRIED: 6
已回测（待审）
RESULTS_JSON: {"strategy": "828_ finding_near_optimal_portfolios_with_qua", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.04833382867625424, "ann_vol": 0.1383514317658983, "sharpe": 0.41052711283802856, "sharpe_excess": 0.39295246832584557, "max_drawdown": -0.20680341225135268, "total_return": 0.602029880746934, "turnover": 74.37817269435618, "n_trades": 1085}, "oos": {"cagr": 0.16519073974685217, "ann_vol": 0.16420971025029316, "sharpe": 1.013705635120096, "sharpe_excess": 0.8598172139719781, "max_drawdown": -0.25691452376569646, "total_return": 1.9088762790661162, "turnover": 43.29154214519375, "n_trades": 796}, "full": {"cagr": 0.0949416168965107, "ann_vol": 0.1495572163576337, "sharpe": 0.681574499852472, "sharpe_excess": 0.6024399336458619, "max_drawdown": -0.2569145237656977, "total_return": 3.6601067184598453, "turnover": 117.66971483954991, "n_trades": 1881}, "benchmark": {"name": "same_universe_equal_weight_monthly", "cagr": 0.08570415780634044, "ann_vol": 0.10470462831353251, "sharpe": 0.8378862238412804, "sharpe_excess": 0.7241544079626756, "max_drawdown": -0.2030952272435118, "total_return": 3.0360990767126843, "turnover": 6.585353889206962, "n_trades": 2040}}
```
