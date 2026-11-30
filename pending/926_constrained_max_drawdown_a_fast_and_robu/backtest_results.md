# backtest_results — 926_constrained_max_drawdown_a_fast_and_robu

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C355；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/926_constrained_max_drawdown_a_fast_and_robu && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:18:35 CET；耗时：11s；退出码：0
- 日志路径：/workspace/investment-system/strategies/926_constrained_max_drawdown_a_fast_and_robu/logs/run_20261128_061835.log
- 日志 sha256：fe0b209f43371fe2e1109301d49c256637a35ef79d6155222826a0b54b743b99
- 全样本 n_trades：876
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:15:31+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized open/close, ex-date open reinvestment
ROBUSTNESS IS_ONLY
LOOKBACK_210: {"cagr": 0.05512232984165388, "ann_vol": 0.06386922714385415, "sharpe": 0.8721227254912851, "sharpe_excess": 0.8329161731211929, "max_drawdown": -0.10632061657815228, "total_return": 0.7086702437649599, "turnover": 4.940801004376972, "n_trades": 548}
LOOKBACK_294: {"cagr": 0.048712123361946746, "ann_vol": 0.06419185562563459, "sharpe": 0.7731058369078543, "sharpe_excess": 0.7341578464130593, "max_drawdown": -0.10632061657815184, "total_return": 0.607811046676406, "turnover": 4.025198947412714, "n_trades": 527}
MIN_WEIGHT_0.04: {"cagr": 0.051890450150124945, "ann_vol": 0.06349237055829288, "sharpe": 0.8285885754905247, "sharpe_excess": 0.789186645951048, "max_drawdown": -0.09902675551095796, "total_return": 0.6571292552094885, "turnover": 4.530877274434417, "n_trades": 546}
MIN_WEIGHT_0.06: {"cagr": 0.05122886100299895, "ann_vol": 0.06377294997465786, "sharpe": 0.8153590022131003, "sharpe_excess": 0.7760341153978858, "max_drawdown": -0.10601053736069554, "total_return": 0.6467525936678213, "turnover": 4.590872590520351, "n_trades": 537}
HIGHER_COST: {"cagr": 0.04670258994873522, "ann_vol": 0.06384814568592041, "sharpe": 0.7468797307170754, "sharpe_excess": 0.7078285041630116, "max_drawdown": -0.10752190809472495, "total_return": 0.5773146327479199, "turnover": 4.571316550150074, "n_trades": 541}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: prior-close windows, lagged fills, ex-date actions, and IS-only sensitivity
IS: {"cagr": 0.05053969329412533, "ann_vol": 0.0637991429541477, "sharpe": 0.8047690579331964, "sharpe_excess": 0.7655283267924472, "max_drawdown": -0.1063206165781595, "total_return": 0.6360055878829032, "turnover": 4.57281407752956, "n_trades": 541}
BENCHMARK IS (SPY): {"cagr": 0.12990461432665157, "ann_vol": 0.16463001057455331, "sharpe": 0.8244404362748458, "sharpe_excess": 0.8089150344906578, "max_drawdown": -0.27131700309354934, "total_return": 2.385134189994052, "turnover": 0.10007891937642253, "n_trades": 1}
OOS: {"cagr": 0.05131225804846351, "ann_vol": 0.0822112460247711, "sharpe": 0.6498672069815693, "sharpe_excess": 0.3425603374482776, "max_drawdown": -0.24932909785891721, "total_return": 0.41832954406021483, "turnover": 3.8179938455804376, "n_trades": 335}
BENCHMARK OOS (SPY): {"cagr": 0.17223969091307634, "ann_vol": 0.19775918282342786, "sharpe": 0.9029575953567756, "sharpe_excess": 0.7749890788098692, "max_drawdown": -0.33722737548691084, "total_return": 2.0340271018741745, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.05085761188679849, "ann_vol": 0.07194122567732433, "sharpe": 0.7256043004607793, "sharpe_excess": 0.5609825534058136, "max_drawdown": -0.24932909785891733, "total_return": 1.3203950595419176, "turnover": 4.262130352499052, "n_trades": 876}
BENCHMARK FULL (SPY): {"cagr": 0.14714135881960644, "ann_vol": 0.17899255571597059, "sharpe": 0.8567997618019759, "sharpe_excess": 0.7902693156942798, "max_drawdown": -0.33722737548691073, "total_return": 9.270588875922774, "turnover": 0.05888647360876499, "n_trades": 1}
RESULTS_JSON: {"strategy": "926_ constrained_max_drawdown_a_fast_and_robu", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.05053969329412533, "ann_vol": 0.0637991429541477, "sharpe": 0.8047690579331964, "sharpe_excess": 0.7655283267924472, "max_drawdown": -0.1063206165781595, "total_return": 0.6360055878829032, "turnover": 4.57281407752956, "n_trades": 541}, "oos": {"cagr": 0.05131225804846351, "ann_vol": 0.0822112460247711, "sharpe": 0.6498672069815693, "sharpe_excess": 0.3425603374482776, "max_drawdown": -0.24932909785891721, "total_return": 0.41832954406021483, "turnover": 3.8179938455804376, "n_trades": 335}, "full": {"cagr": 0.05085761188679849, "ann_vol": 0.07194122567732433, "sharpe": 0.7256043004607793, "sharpe_excess": 0.5609825534058136, "max_drawdown": -0.24932909785891733, "total_return": 1.3203950595419176, "turnover": 4.262130352499052, "n_trades": 876}, "benchmark": {"cagr": 0.14714135881960644, "ann_vol": 0.17899255571597059, "sharpe": 0.8567997618019759, "sharpe_excess": 0.7902693156942798, "max_drawdown": -0.33722737548691073, "total_return": 9.270588875922774, "turnover": 0.05888647360876499, "n_trades": 1}}
```
