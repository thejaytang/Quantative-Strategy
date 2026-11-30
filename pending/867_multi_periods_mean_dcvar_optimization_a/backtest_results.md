# backtest_results — 867_multi_periods_mean_dcvar_optimization_a

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C538；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/867_multi_periods_mean_dcvar_optimization_a && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:38:59 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/867_multi_periods_mean_dcvar_optimization_a/logs/run_20261128_043859.log
- 日志 sha256：cde64cc06dbbad170fb518875b86c4758bfeb4286b4711c0ef4495a1c5b55bf1
- 全样本 n_trades：480
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:29:21+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC; cash distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
  dcvar_limit=0.055 {"cagr": 0.11663791626975883, "ann_vol": 0.10628324410298023, "sharpe": 1.091430572366506, "sharpe_excess": 1.051534692020903, "max_drawdown": -0.1323497391178421, "total_return": 2.008591275284572, "turnover": 1.2431294025800408, "n_trades": 325}
  dcvar_limit=0.085 {"cagr": 0.11337929666266988, "ann_vol": 0.12732773527568414, "sharpe": 0.9074314942202113, "sharpe_excess": 0.8741046624211251, "max_drawdown": -0.1986650212943324, "total_return": 1.9220728956631805, "turnover": 1.400629174295269, "n_trades": 298}
  friction=2x {"cagr": 0.12382929846439428, "ann_vol": 0.11888611001765191, "sharpe": 1.0417067392047727, "sharpe_excess": 1.0058948616519356, "max_drawdown": -0.16961742109667044, "total_return": 2.207736848549882, "turnover": 1.0845470667042425, "n_trades": 325}
IS {"cagr": 0.12053565698722468, "ann_vol": 0.11855551806192509, "sharpe": 1.019513808696397, "sharpe_excess": 0.983648601138206, "max_drawdown": -0.16584286883624122, "total_return": 2.115102022476071, "turnover": 1.3811618452536218, "n_trades": 322}
BENCHMARK SPY IS {"cagr": 0.1334916373925572, "ann_vol": 0.14690879374421387, "sharpe": 0.9267415093469474, "sharpe_excess": 0.8977119273937801, "max_drawdown": -0.19351847234803576, "total_return": 2.493972003611099, "turnover": 0.10005892358833537, "n_trades": 1}
OOS {"cagr": 0.11870073104423384, "ann_vol": 0.13115631089563806, "sharpe": 0.9210064260739571, "sharpe_excess": 0.7219442245296298, "max_drawdown": -0.23136534705570078, "total_return": 0.9566371471571202, "turnover": 2.059232825813282, "n_trades": 158}
BENCHMARK SPY OOS {"cagr": 0.15035271956882323, "ann_vol": 0.20744531436948357, "sharpe": 0.7793599405271051, "sharpe_excess": 0.6531625108342771, "max_drawdown": -0.3372273754869104, "total_return": 1.3121742991252825, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.11984766341329478, "ann_vol": 0.12341235251770233, "sharpe": 0.979169102648313, "sharpe_excess": 0.878423790067788, "max_drawdown": -0.23136534705570055, "total_return": 5.095124334360968, "turnover": 1.635269956258584, "n_trades": 480}
BENCHMARK SPY FULL {"cagr": 0.13978120307257536, "ann_vol": 0.17208437485201167, "sharpe": 0.8467542006605849, "sharpe_excess": 0.7743123774078795, "max_drawdown": -0.3372273754869103, "total_return": 7.078672268612818, "turnover": 0.06256169278038066, "n_trades": 1}
PLANNED_DCVAR_MAX: 0.07000000
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "867_multi_periods_mean_dcvar_optimization_a", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.12053565698722468, "ann_vol": 0.11855551806192509, "sharpe": 1.019513808696397, "sharpe_excess": 0.983648601138206, "max_drawdown": -0.16584286883624122, "total_return": 2.115102022476071, "turnover": 1.3811618452536218, "n_trades": 322}, "oos": {"cagr": 0.11870073104423384, "ann_vol": 0.13115631089563806, "sharpe": 0.9210064260739571, "sharpe_excess": 0.7219442245296298, "max_drawdown": -0.23136534705570078, "total_return": 0.9566371471571202, "turnover": 2.059232825813282, "n_trades": 158}, "full": {"cagr": 0.11984766341329478, "ann_vol": 0.12341235251770233, "sharpe": 0.979169102648313, "sharpe_excess": 0.878423790067788, "max_drawdown": -0.23136534705570055, "total_return": 5.095124334360968, "turnover": 1.635269956258584, "n_trades": 480}, "benchmark": {"cagr": 0.13978120307257536, "ann_vol": 0.17208437485201167, "sharpe": 0.8467542006605849, "sharpe_excess": 0.7743123774078795, "max_drawdown": -0.3372273754869103, "total_return": 7.078672268612818, "turnover": 0.06256169278038066, "n_trades": 1}}
```
