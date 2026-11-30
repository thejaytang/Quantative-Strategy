# backtest_results — 838_neural_functionally_generated_portfolios

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C456；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/838_neural_functionally_generated_portfolios && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:11:35 CET；耗时：25s；退出码：0
- 日志路径：/workspace/investment-system/strategies/838_neural_functionally_generated_portfolios/logs/run_20261128_041135.log
- 日志 sha256：26d0ab679e8bd6dfa63e371fdf25a52781721eb3a627cffbd4d938a33fb4eb9e
- 全样本 n_trades：300
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:07:57+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close and ex-date cash dividends for valuation; rebased Adj Close total-return proxy for signals and BIL
ROBUSTNESS (IS only)
lookback=180 capped_fits=1 {"cagr": 0.09364737609614204, "ann_vol": 0.2891248325080626, "sharpe": 0.4541798786061977, "sharpe_excess": 0.43754036886252035, "max_drawdown": -0.35793476649893896, "total_return": 0.2700684153461814, "turnover": 3.0607963034903594, "n_trades": 160}
lookback=220 capped_fits=1 {"cagr": 0.10253741943477324, "ann_vol": 0.28911414455458906, "sharpe": 0.4821983884579106, "sharpe_excess": 0.46554628570321316, "max_drawdown": -0.3577065959584901, "total_return": 0.2978279684771823, "turnover": 2.68494715334504, "n_trades": 160}
friction_multiplier=2 {"cagr": 0.08904016781265911, "ann_vol": 0.28863763478974375, "sharpe": 0.4398562810439005, "sharpe_excess": 0.4231909341311267, "max_drawdown": -0.36806722753291043, "total_return": 0.2558296391817083, "turnover": 2.8797671057875154, "n_trades": 160}
OPTIMIZER_CAPPED_FITS: IS_SIGNALS=1 FROZEN_MODEL=0
PARAM_COMBOS_TRIED: 4
IS {"cagr": 0.09217893289602008, "ann_vol": 0.2886897011526515, "sharpe": 0.4498008229039479, "sharpe_excess": 0.4331338131062709, "max_drawdown": -0.36669275875285157, "total_return": 0.26551922349743595, "turnover": 2.8804553389011374, "n_trades": 160}
OOS {"cagr": 0.2720769957602034, "ann_vol": 0.21759248497786973, "sharpe": 1.214269075484728, "sharpe_excess": 0.9902769631467208, "max_drawdown": -0.2529222564437851, "total_return": 0.7250992659865618, "turnover": 0.1329176030031091, "n_trades": 140}
FULL {"cagr": 0.17135572957232847, "ann_vol": 0.2584303150833524, "sharpe": 0.7411123418338481, "sharpe_excess": 0.6444106672735211, "max_drawdown": -0.3805070297331822, "total_return": 1.1831462835473072, "turnover": 1.6193266835974607, "n_trades": 300}
BENCHMARK DWP p=0.5 {"cagr": 0.19835808203433625, "ann_vol": 0.2701166319775728, "sharpe": 0.8049794744818257, "sharpe_excess": 0.7125149853338906, "max_drawdown": -0.43497864965365074, "total_return": 1.443112243245226, "turnover": 0.45049363801174314, "n_trades": 300}
RESULTS_JSON: {"strategy": "838_neural_functionally_generated_portfolios", "data_range": ["2020-05-01", "2025-04-11"], "is": {"cagr": 0.09217893289602008, "ann_vol": 0.2886897011526515, "sharpe": 0.4498008229039479, "sharpe_excess": 0.4331338131062709, "max_drawdown": -0.36669275875285157, "total_return": 0.26551922349743595, "turnover": 2.8804553389011374, "n_trades": 160}, "oos": {"cagr": 0.2720769957602034, "ann_vol": 0.21759248497786973, "sharpe": 1.214269075484728, "sharpe_excess": 0.9902769631467208, "max_drawdown": -0.2529222564437851, "total_return": 0.7250992659865618, "turnover": 0.1329176030031091, "n_trades": 140}, "full": {"cagr": 0.17135572957232847, "ann_vol": 0.2584303150833524, "sharpe": 0.7411123418338481, "sharpe_excess": 0.6444106672735211, "max_drawdown": -0.3805070297331822, "total_return": 1.1831462835473072, "turnover": 1.6193266835974607, "n_trades": 300}, "benchmark": {"cagr": 0.19835808203433625, "ann_vol": 0.2701166319775728, "sharpe": 0.8049794744818257, "sharpe_excess": 0.7125149853338906, "max_drawdown": -0.43497864965365074, "total_return": 1.443112243245226, "turnover": 0.45049363801174314, "n_trades": 300}}
```
