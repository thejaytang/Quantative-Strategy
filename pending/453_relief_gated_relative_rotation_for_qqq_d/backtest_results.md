# backtest_results — 453_relief_gated_relative_rotation_for_qqq_d

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=high, channel=codex-cli）；来源候选 C103；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/453_relief_gated_relative_rotation_for_qqq_d && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 08:02:57 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/453_relief_gated_relative_rotation_for_qqq_d/logs/run_20261127_080257.log
- 日志 sha256：c1594b6b4bf6fe4ce0005c3c1c3565a9d89a7ece9f52355212033c92987bff8d
- 全样本 n_trades：6994
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T06:52:00.726802+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, ETF split- and distribution-adjusted closes
PARAM_COMBOS_TRIED: 64
IS_LAMBDAS: (0.25, 0.25, 1.0) (fit through 2026-07-08)
Date Range: 2013-01-02 to 2026-11-25
IS: {"cagr": 0.16679956590062806, "ann_vol": 0.17232810867392595, "sharpe": 0.9818564453423485, "sharpe_excess": 0.8881626089075463, "max_drawdown": -0.2924379933209589, "total_return": 7.0103578933456525, "turnover": 4.496105953908541, "n_trades": 6798}
OOS: {"cagr": -0.17564448945276323, "ann_vol": 0.20151270946854336, "sharpe": -0.8573656856772425, "sharpe_excess": -1.0394875710104845, "max_drawdown": -0.1262414743678334, "total_return": -0.07236339289085314, "turnover": 2.9719349842586738, "n_trades": 196}
FULL: {"cagr": 0.15549467026024777, "ann_vol": 0.17324944648429552, "sharpe": 0.9213192295449398, "sharpe_excess": 0.8248149155529859, "max_drawdown": -0.2924379933209589, "total_return": 6.430701217913139, "turnover": 4.453392555273799, "n_trades": 6994}
BENCHMARK (QQQ buy and hold, IS): {"cagr": 0.20244884441831035, "ann_vol": 0.2084973090565298, "sharpe": 0.9890089151030351, "sharpe_excess": 0.9115843998803282, "max_drawdown": -0.351187237854629, "total_return": 11.02115098523444, "turnover": 0.07413945278022947, "n_trades": 1}
BENCHMARK (QQQ buy and hold, OOS): {"cagr": -0.28565214799016503, "ann_vol": 0.2725603126642845, "sharpe": -1.0967797361949296, "sharpe_excess": -1.2312482465979282, "max_drawdown": -0.19904953042554363, "total_return": -0.12262122836976419, "turnover": 0.0, "n_trades": 0}
BENCHMARK (QQQ buy and hold, FULL): {"cagr": 0.1850284709945187, "ann_vol": 0.21062372479854466, "sharpe": 0.9118133422255453, "sharpe_excess": 0.8324409274023239, "max_drawdown": -0.351187237854629, "total_return": 9.547102685006596, "turnover": 0.07206176722905348, "n_trades": 1}
RESULTS_JSON: {"strategy": "453_relief_gated_relative_rotation_for_qqq_d", "data_range": {"start": "2013-01-02", "end": "2026-11-25"}, "is": {"cagr": 0.16679956590062806, "ann_vol": 0.17232810867392595, "sharpe": 0.9818564453423485, "sharpe_excess": 0.8881626089075463, "max_drawdown": -0.2924379933209589, "total_return": 7.0103578933456525, "turnover": 4.496105953908541, "n_trades": 6798}, "oos": {"cagr": -0.17564448945276323, "ann_vol": 0.20151270946854336, "sharpe": -0.8573656856772425, "sharpe_excess": -1.0394875710104845, "max_drawdown": -0.1262414743678334, "total_return": -0.07236339289085314, "turnover": 2.9719349842586738, "n_trades": 196}, "full": {"cagr": 0.15549467026024777, "ann_vol": 0.17324944648429552, "sharpe": 0.9213192295449398, "sharpe_excess": 0.8248149155529859, "max_drawdown": -0.2924379933209589, "total_return": 6.430701217913139, "turnover": 4.453392555273799, "n_trades": 6994}, "benchmark": {"cagr": 0.1850284709945187, "ann_vol": 0.21062372479854466, "sharpe": 0.9118133422255453, "sharpe_excess": 0.8324409274023239, "max_drawdown": -0.351187237854629, "total_return": 9.547102685006596, "turnover": 0.07206176722905348, "n_trades": 1}}
```
