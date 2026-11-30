# backtest_results — 930_wasserstein_kelly_portfolios_a_robust_da

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C359；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/930_wasserstein_kelly_portfolios_a_robust_da && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:26:26 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/930_wasserstein_kelly_portfolios_a_robust_da/logs/run_20261128_062626.log
- 日志 sha256：0697d493e925b1f72819e3e032cbb3c88da328eb0b14c94614a8a0db5129826f
- 全样本 n_trades：271
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:18:08.328488+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date distributions
ROBUSTNESS (IS ONLY)
delta=0.1 cost_bps=1 slippage_bps=2 {"cagr": 0.07791579335900956, "ann_vol": 0.15229773052353404, "sharpe": 0.5690117028775985, "sharpe_excess": 0.5651775629516195, "max_drawdown": -0.32420510858149154, "total_return": 0.8209195827524662, "turnover": 53.05213738892653, "n_trades": 119}
delta=0.3 cost_bps=1 slippage_bps=2 {"cagr": 0.0756464026318604, "ann_vol": 0.1467805268887097, "sharpe": 0.5704168381504022, "sharpe_excess": 0.5664771180682535, "max_drawdown": -0.3179317960696938, "total_return": 0.7905201578942274, "turnover": 50.25704322626, "n_trades": 138}
delta=0.4 cost_bps=1 slippage_bps=2 {"cagr": 0.0726598678964907, "ann_vol": 0.14330234725765356, "sharpe": 0.5613383712757097, "sharpe_excess": 0.5573535080311006, "max_drawdown": -0.3165041438930144, "total_return": 0.7511914004856488, "turnover": 48.501797451803995, "n_trades": 151}
delta=0 cost_bps=1 slippage_bps=2 {"cagr": 0.08003807943917818, "ann_vol": 0.15383958821901153, "sharpe": 0.5776296154940703, "sharpe_excess": 0.5738194987810284, "max_drawdown": -0.32696435545339053, "total_return": 0.8497560609055357, "turnover": 52.997395343387666, "n_trades": 105}
delta=0.2 cost_bps=5 slippage_bps=10 {"cagr": 0.06870302653217286, "ann_vol": 0.14938433804726928, "sharpe": 0.5196927094174694, "sharpe_excess": 0.5158330072246864, "max_drawdown": -0.3377721730770923, "total_return": 0.7002499792497834, "turnover": 51.84024865170971, "n_trades": 133}
PARAM_COMBOS_TRIED: 6
已回测 | 审查状态：待审 | 官方配置 delta=0.2 cost_bps=1 slippage_bps=2
IS {"cagr": 0.07706294052878326, "ann_vol": 0.14935111597502967, "sharpe": 0.5719583410940793, "sharpe_excess": 0.568062913051408, "max_drawdown": -0.3222647611657562, "total_return": 0.8094427279807603, "turnover": 51.885024060448465, "n_trades": 133}
OOS {"cagr": 0.17483945019601088, "ann_vol": 0.18964183059012604, "sharpe": 0.9449065014386585, "sharpe_excess": 0.8170089452947942, "max_drawdown": -0.30650150822013167, "total_return": 2.6177596298261037, "turnover": 36.85498562224612, "n_trades": 138}
FULL {"cagr": 0.12486505207077703, "ann_vol": 0.17068385443582026, "sharpe": 0.7750288102004182, "sharpe_excess": 0.7023399327863266, "max_drawdown": -0.3222647611657562, "total_return": 5.546128853771142, "turnover": 88.74000968269459, "n_trades": 271}
BENCHMARK SPY IS {"cagr": 0.13716955719524448, "ann_vol": 0.14616944748289626, "sharpe": 0.9528389342724665, "sharpe_excess": 0.9482706718218511, "max_drawdown": -0.18591227050198256, "total_return": 1.79214014245151, "turnover": 1.156428032765165, "n_trades": 32}
BENCHMARK SPY OOS {"cagr": 0.14244647981751557, "ann_vol": 0.1944187267944837, "sharpe": 0.7826122923001659, "sharpe_excess": 0.6575818359689863, "max_drawdown": -0.3368918857462414, "total_return": 1.894272203246579, "turnover": 0.12641618851978398, "n_trades": 32}
BENCHMARK SPY FULL {"cagr": 0.1398036533475957, "ann_vol": 0.17196162624548073, "sharpe": 0.8473519107171474, "sharpe_excess": 0.7748570368343177, "max_drawdown": -0.33689188574624174, "total_return": 7.081213601866294, "turnover": 1.282844221284949, "n_trades": 64}
RESULTS_JSON: {"strategy": "930_wasserstein_kelly_portfolios_a_robust_da", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.07706294052878326, "ann_vol": 0.14935111597502967, "sharpe": 0.5719583410940793, "sharpe_excess": 0.568062913051408, "max_drawdown": -0.3222647611657562, "total_return": 0.8094427279807603, "turnover": 51.885024060448465, "n_trades": 133}, "oos": {"cagr": 0.17483945019601088, "ann_vol": 0.18964183059012604, "sharpe": 0.9449065014386585, "sharpe_excess": 0.8170089452947942, "max_drawdown": -0.30650150822013167, "total_return": 2.6177596298261037, "turnover": 36.85498562224612, "n_trades": 138}, "full": {"cagr": 0.12486505207077703, "ann_vol": 0.17068385443582026, "sharpe": 0.7750288102004182, "sharpe_excess": 0.7023399327863266, "max_drawdown": -0.3222647611657562, "total_return": 5.546128853771142, "turnover": 88.74000968269459, "n_trades": 271}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.13716955719524448, "ann_vol": 0.14616944748289626, "sharpe": 0.9528389342724665, "sharpe_excess": 0.9482706718218511, "max_drawdown": -0.18591227050198256, "total_return": 1.79214014245151, "turnover": 1.156428032765165, "n_trades": 32}, "oos": {"cagr": 0.14244647981751557, "ann_vol": 0.1944187267944837, "sharpe": 0.7826122923001659, "sharpe_excess": 0.6575818359689863, "max_drawdown": -0.3368918857462414, "total_return": 1.894272203246579, "turnover": 0.12641618851978398, "n_trades": 32}, "full": {"cagr": 0.1398036533475957, "ann_vol": 0.17196162624548073, "sharpe": 0.8473519107171474, "sharpe_excess": 0.7748570368343177, "max_drawdown": -0.33689188574624174, "total_return": 7.081213601866294, "turnover": 1.282844221284949, "n_trades": 64}}}
```
