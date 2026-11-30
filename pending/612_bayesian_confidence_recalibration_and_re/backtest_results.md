# backtest_results — 612_bayesian_confidence_recalibration_and_re

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C206；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/612_bayesian_confidence_recalibration_and_re && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:28:44 CET；耗时：23s；退出码：0
- 日志路径：/workspace/investment-system/strategies/612_bayesian_confidence_recalibration_and_re/logs/run_20261127_182844.log
- 日志 sha256：d59ac98f0d1430de7cda90ab2ce42fb2cae574e412b8e39cdc9c20e73625e6bd
- 全样本 n_trades：529
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:20:35+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split/dividend-adjusted total-return open and close
ROBUSTNESS (IS only; default parameters fixed before performance runs)
  confidence_z=0.5 {"cagr": 0.060639344860357935, "ann_vol": 0.08621568077717023, "sharpe": 0.7261213136361498, "sharpe_excess": 0.6726512370977005, "max_drawdown": -0.1326834157982697, "total_return": 0.6970856597302943, "turnover": 3.2845376621251603, "n_trades": 403}
  confidence_z=0.85 {"cagr": 0.030878794389045394, "ann_vol": 0.057360976057370186, "sharpe": 0.5589889336426996, "sharpe_excess": 0.47901046152885357, "max_drawdown": -0.09867288464398383, "total_return": 0.3141919733095515, "turnover": 2.5943589601015766, "n_trades": 219}
  protocol=inherited {"cagr": 0.044559283030822794, "ann_vol": 0.07570549359963293, "sharpe": 0.6138424831379434, "sharpe_excess": 0.553108733555858, "max_drawdown": -0.10496968727699496, "total_return": 0.4794398472679944, "turnover": 3.4081706898078394, "n_trades": 355}
  frictions=2x {"cagr": 0.03774511869068342, "ann_vol": 0.07132717470069866, "sharpe": 0.5552349998577469, "sharpe_excess": 0.49080664175807825, "max_drawdown": -0.09890776423525582, "total_return": 0.394957207663877, "turnover": 3.1443082440769987, "n_trades": 326}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.03937864242786615, "ann_vol": 0.07132541123708812, "sharpe": 0.5773019691189246, "sharpe_excess": 0.5128996035643786, "max_drawdown": -0.09890328240576396, "total_return": 0.4148091050551279, "turnover": 3.1447504659990733, "n_trades": 326}
OOS: {"cagr": 0.0641956646533195, "ann_vol": 0.08150004766212539, "sharpe": 0.804319591884193, "sharpe_excess": 0.4689967104873281, "max_drawdown": -0.13061718270706657, "total_return": 0.527955394146054, "turnover": 2.9276582738891808, "n_trades": 203}
FULL: {"cagr": 0.05001041423786545, "ann_vol": 0.07587514359647751, "sharpe": 0.6812447581967368, "sharpe_excess": 0.49146779951328856, "max_drawdown": -0.13061718270706657, "total_return": 1.161765203755936, "turnover": 3.0511188925620765, "n_trades": 529}
BENCHMARK: {"cagr": 0.1393506633744086, "ann_vol": 0.1696881950433651, "sharpe": 0.8540673259086992, "sharpe_excess": 0.7687401781477957, "max_drawdown": -0.3371725882604554, "total_return": 6.853299710115732, "turnover": 0.06326904369970252, "n_trades": 1}
RESULTS_JSON: {"strategy": "612_bayesian_confidence_recalibration_and_re", "data_range": ["2011-01-03", "2026-10-30"], "is": {"cagr": 0.03937864242786615, "ann_vol": 0.07132541123708812, "sharpe": 0.5773019691189246, "sharpe_excess": 0.5128996035643786, "max_drawdown": -0.09890328240576396, "total_return": 0.4148091050551279, "turnover": 3.1447504659990733, "n_trades": 326}, "oos": {"cagr": 0.0641956646533195, "ann_vol": 0.08150004766212539, "sharpe": 0.804319591884193, "sharpe_excess": 0.4689967104873281, "max_drawdown": -0.13061718270706657, "total_return": 0.527955394146054, "turnover": 2.9276582738891808, "n_trades": 203}, "full": {"cagr": 0.05001041423786545, "ann_vol": 0.07587514359647751, "sharpe": 0.6812447581967368, "sharpe_excess": 0.49146779951328856, "max_drawdown": -0.13061718270706657, "total_return": 1.161765203755936, "turnover": 3.0511188925620765, "n_trades": 529}, "benchmark": {"cagr": 0.1393506633744086, "ann_vol": 0.1696881950433651, "sharpe": 0.8540673259086992, "sharpe_excess": 0.7687401781477957, "max_drawdown": -0.3371725882604554, "total_return": 6.853299710115732, "turnover": 0.06326904369970252, "n_trades": 1}}
```
