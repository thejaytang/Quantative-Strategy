# backtest_results — 1122_correlation_structures_and_regime_shifts

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C582；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1122_correlation_structures_and_regime_shifts && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:30:50 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1122_correlation_structures_and_regime_shifts/logs/run_20261129_153050.log
- 日志 sha256：649c7332417dfc5b746ecf28681e2d9e956ed75bd6f7e6243547814d93f30b97
- 全样本 n_trades：2870
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:29:40+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close
BENCHMARK: same-universe clean minimum variance without regime constraints
ROBUSTNESS (IS only)
tighter: {"cagr": 0.1317826103130888, "ann_vol": 0.11650794522223938, "sharpe": 1.1211330234512016, "sharpe_excess": 1.1157711885509751, "max_drawdown": -0.11375307477592367, "total_return": 1.6882156078041772, "turnover": 4.292309108912331, "n_trades": 1202}
looser: {"cagr": 0.12962117900079528, "ann_vol": 0.11233739550419691, "sharpe": 1.1414527494649434, "sharpe_excess": 1.1358562242336578, "max_drawdown": -0.11375307477592522, "total_return": 1.6474785947310995, "turnover": 3.84836018009976, "n_trades": 1362}
higher_cost: {"cagr": 0.12810982798852888, "ann_vol": 0.11612775381274279, "sharpe": 1.0964215536013033, "sharpe_excess": 1.0910810897090253, "max_drawdown": -0.11398503442735897, "total_return": 1.6193156117631418, "turnover": 4.304363452865168, "n_trades": 1234}
PARAM_COMBOS_TRIED: 5
REBALANCES: 805 | CRISIS: 373 | RELAXED: 234 | ALTERED: 303
IS_RANGE: 2010-01-04 to 2017-12-29
OOS_RANGE: 2018-01-02 to 2025-12-31
IS: {"cagr": 0.1305416212441124, "ann_vol": 0.11605032574446639, "sharpe": 1.115637803048584, "sharpe_excess": 1.1102698797787385, "max_drawdown": -0.11375307477592511, "total_return": 1.664759882767144, "turnover": 4.3054544875939715, "n_trades": 1234}
OOS: {"cagr": 0.0791841726338105, "ann_vol": 0.23240867840791343, "sharpe": 0.44299411244106773, "sharpe_excess": 0.3385335767767018, "max_drawdown": -0.3912279000773603, "total_return": 0.8369946036903548, "turnover": 3.5356480091805995, "n_trades": 1636}
FULL: {"cagr": 0.10457721168564094, "ann_vol": 0.18363814425727348, "sharpe": 0.6328722874264986, "sharpe_excess": 0.5653827059542427, "max_drawdown": -0.39122790007735986, "total_return": 3.8951495247737604, "turnover": 3.9207425521841075, "n_trades": 2870}
BENCHMARK IS: {"cagr": 0.128431050153323, "ann_vol": 0.11152638126488065, "sharpe": 1.1394793239775205, "sharpe_excess": 1.133776744828731, "max_drawdown": -0.11375307477592489, "total_return": 1.625279332534519, "turnover": 2.223354572985323, "n_trades": 1715}
BENCHMARK OOS: {"cagr": 0.07798249525782852, "ann_vol": 0.15151098175577996, "sharpe": 0.5716161451850817, "sharpe_excess": 0.41127546746431226, "max_drawdown": -0.28308264734668065, "total_return": 0.820734458073912, "turnover": 2.366597161462203, "n_trades": 1888}
BENCHMARK FULL: {"cagr": 0.10293090058589649, "ann_vol": 0.13300927826620873, "sharpe": 0.8033584156578762, "sharpe_excess": 0.7098966087135645, "max_drawdown": -0.28308264734668087, "total_return": 3.779936542814794, "turnover": 2.294940270159032, "n_trades": 3603}
RESULTS_JSON: {"strategy": "1122_correlation_structures_and_regime_shifts", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.1305416212441124, "ann_vol": 0.11605032574446639, "sharpe": 1.115637803048584, "sharpe_excess": 1.1102698797787385, "max_drawdown": -0.11375307477592511, "total_return": 1.664759882767144, "turnover": 4.3054544875939715, "n_trades": 1234}, "oos": {"cagr": 0.0791841726338105, "ann_vol": 0.23240867840791343, "sharpe": 0.44299411244106773, "sharpe_excess": 0.3385335767767018, "max_drawdown": -0.3912279000773603, "total_return": 0.8369946036903548, "turnover": 3.5356480091805995, "n_trades": 1636}, "full": {"cagr": 0.10457721168564094, "ann_vol": 0.18363814425727348, "sharpe": 0.6328722874264986, "sharpe_excess": 0.5653827059542427, "max_drawdown": -0.39122790007735986, "total_return": 3.8951495247737604, "turnover": 3.9207425521841075, "n_trades": 2870}, "benchmark": {"cagr": 0.10293090058589649, "ann_vol": 0.13300927826620873, "sharpe": 0.8033584156578762, "sharpe_excess": 0.7098966087135645, "max_drawdown": -0.28308264734668087, "total_return": 3.779936542814794, "turnover": 2.294940270159032, "n_trades": 3603}}
```
