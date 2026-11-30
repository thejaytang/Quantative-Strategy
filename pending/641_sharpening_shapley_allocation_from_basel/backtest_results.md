# backtest_results — 641_sharpening_shapley_allocation_from_basel

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C223；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/641_sharpening_shapley_allocation_from_basel && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:56:36 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/641_sharpening_shapley_allocation_from_basel/logs/run_20261127_185636.log
- 日志 sha256：33541d74228f46c08f259257826c1b24f9a722ea6669d840be63f9ad440b94d8
- 全样本 n_trades：1616
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:54:29.592979+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted Open/Close with explicit ex-date distributions and delayed cash release
ROBUSTNESS (IS only, one change per trial)
lookback_210: {"cagr": 0.044184096242234405, "ann_vol": 0.060085949143216924, "sharpe": 0.7496679788010807, "sharpe_excess": 0.7403456877993762, "max_drawdown": -0.09315338419552255, "total_return": 0.4125149646904753, "turnover": 0.9156159214689362, "n_trades": 768}
lookback_294: {"cagr": 0.049710729984841606, "ann_vol": 0.058644369995264414, "sharpe": 0.856666389107758, "sharpe_excess": 0.8467968825557767, "max_drawdown": -0.09403952120783698, "total_return": 0.47335113887596947, "turnover": 0.7274600161766336, "n_trades": 768}
es_confidence_0.97: {"cagr": 0.04741611344736696, "ann_vol": 0.05883432494282518, "sharpe": 0.8168890905204794, "sharpe_excess": 0.8071291376020872, "max_drawdown": -0.09287722160723788, "total_return": 0.44781973298703925, "turnover": 0.7886420998335254, "n_trades": 768}
es_confidence_0.98: {"cagr": 0.04642012690076114, "ann_vol": 0.060135443632007415, "sharpe": 0.7846787947734486, "sharpe_excess": 0.7752036560773251, "max_drawdown": -0.09748282403069564, "total_return": 0.436858753820788, "turnover": 0.8588999406920674, "n_trades": 768}
higher_slippage: {"cagr": 0.04596992775165365, "ann_vol": 0.059511898444448194, "sharpe": 0.7850418496626173, "sharpe_excess": 0.7754586507045849, "max_drawdown": -0.09546991512117264, "total_return": 0.431928115799185, "turnover": 0.8237387565639779, "n_trades": 768}
inverse_standalone_es: {"cagr": 0.052235733875331425, "ann_vol": 0.06440912515944287, "sharpe": 0.8228063411441849, "sharpe_excess": 0.8136311584840528, "max_drawdown": -0.11027687708132483, "total_return": 0.5019003555343569, "turnover": 0.6378418365340892, "n_trades": 768}
PARAM_COMBOS_TRIED: 7
BENCHMARK: Monthly equal-weight ETF portfolio with the same opening fills and costs
IS {"cagr": 0.04683108252118329, "ann_vol": 0.05951042655418132, "sharpe": 0.7988912718381292, "sharpe_excess": 0.7892663249672625, "max_drawdown": -0.09452573232234474, "total_return": 0.4413725521338603, "turnover": 0.8239138299844556, "n_trades": 768}
OOS {"cagr": 0.06134132473690945, "ann_vol": 0.0793751921894904, "sharpe": 0.7898185597324869, "sharpe_excess": 0.4700341526277299, "max_drawdown": -0.1978174438040884, "total_return": 0.6895493961638872, "turnover": 0.6341840133698892, "n_trades": 848}
FULL {"cagr": 0.05441607849796659, "ann_vol": 0.07062219369565473, "sharpe": 0.7856963544198802, "sharpe_excess": 0.5935478353034817, "max_drawdown": -0.19781744380408828, "total_return": 1.4352701251049282, "turnover": 0.7244098864729183, "n_trades": 1616}
BENCHMARK {"cagr": 0.06799823275436245, "ann_vol": 0.10505176024280453, "sharpe": 0.6789739396779505, "sharpe_excess": 0.5496495910252236, "max_drawdown": -0.22862189914681008, "total_return": 2.0193742505359387, "turnover": 0.35779762988226294, "n_trades": 1616}
RESULTS_JSON: {"strategy": "641_sharpening_shapley_allocation_from_basel", "data_range": ["2010-01-04", "2026-10-30"], "is": {"cagr": 0.04683108252118329, "ann_vol": 0.05951042655418132, "sharpe": 0.7988912718381292, "sharpe_excess": 0.7892663249672625, "max_drawdown": -0.09452573232234474, "total_return": 0.4413725521338603, "turnover": 0.8239138299844556, "n_trades": 768}, "oos": {"cagr": 0.06134132473690945, "ann_vol": 0.0793751921894904, "sharpe": 0.7898185597324869, "sharpe_excess": 0.4700341526277299, "max_drawdown": -0.1978174438040884, "total_return": 0.6895493961638872, "turnover": 0.6341840133698892, "n_trades": 848}, "full": {"cagr": 0.05441607849796659, "ann_vol": 0.07062219369565473, "sharpe": 0.7856963544198802, "sharpe_excess": 0.5935478353034817, "max_drawdown": -0.19781744380408828, "total_return": 1.4352701251049282, "turnover": 0.7244098864729183, "n_trades": 1616}, "benchmark": {"cagr": 0.06799823275436245, "ann_vol": 0.10505176024280453, "sharpe": 0.6789739396779505, "sharpe_excess": 0.5496495910252236, "max_drawdown": -0.22862189914681008, "total_return": 2.0193742505359387, "turnover": 0.35779762988226294, "n_trades": 1616}}
```
