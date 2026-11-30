# backtest_results — 1106_diversification_quotients_based_on_var_a

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C566；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1106_diversification_quotients_based_on_var_a && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:13:07 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1106_diversification_quotients_based_on_var_a/logs/run_20261129_151307.log
- 日志 sha256：d8b36fef4c2184d76653f98ee4e3a8c936cc0a7e2907b7fd9606b836329424a7
- 全样本 n_trades：1046
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:56:32+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted Open/Close; separate ex-date distributions
ROBUSTNESS (IS only)
  lookback=500 alpha=0.1 friction_bps=5 {"cagr": 0.0440610471934042, "ann_vol": 0.07174325453280521, "sharpe": 0.6369382657169744, "sharpe_excess": 0.6034846703392556, "max_drawdown": -0.19917100854893643, "total_return": 0.4731121129555744, "turnover": 4.878046406197425, "n_trades": 578}
  lookback=400 alpha=0.1 friction_bps=5 {"cagr": 0.04518363992310004, "ann_vol": 0.07321597015393676, "sharpe": 0.6402655126079744, "sharpe_excess": 0.607896120051534, "max_drawdown": -0.20458750289867644, "total_return": 0.4874034485326333, "turnover": 6.297764944114293, "n_trades": 586}
  lookback=600 alpha=0.1 friction_bps=5 {"cagr": 0.04660322962540886, "ann_vol": 0.07110011450498173, "sharpe": 0.6762704286137284, "sharpe_excess": 0.6425522049668635, "max_drawdown": -0.12934682992624247, "total_return": 0.50565209894804, "turnover": 4.475377734004987, "n_trades": 568}
  lookback=500 alpha=0.075 friction_bps=5 {"cagr": 0.04769933974809293, "ann_vol": 0.06968718825866774, "sharpe": 0.7035623413578742, "sharpe_excess": 0.6692916866773875, "max_drawdown": -0.1878795582085302, "total_return": 0.5198783020560276, "turnover": 6.111847157636442, "n_trades": 587}
  lookback=500 alpha=0.125 friction_bps=5 {"cagr": 0.049170399792726416, "ann_vol": 0.07030025586741855, "sharpe": 0.7180022806165364, "sharpe_excess": 0.6839731956403641, "max_drawdown": -0.15440473605095495, "total_return": 0.5391586055750957, "turnover": 5.096467766224765, "n_trades": 601}
  lookback=500 alpha=0.1 friction_bps=10 {"cagr": 0.04151720177322016, "ann_vol": 0.07176903073177159, "sharpe": 0.6027397023302674, "sharpe_excess": 0.5693477869635893, "max_drawdown": -0.2012905027754086, "total_return": 0.4411779368547042, "turnover": 4.8769602324178125, "n_trades": 578}
IS: {"cagr": 0.0440610471934042, "ann_vol": 0.07174325453280521, "sharpe": 0.6369382657169744, "sharpe_excess": 0.6034846703392556, "max_drawdown": -0.19917100854893643, "total_return": 0.4731121129555744, "turnover": 4.878046406197425, "n_trades": 578}
BENCHMARK (monthly equal weight) IS: {"cagr": 0.04658126452319822, "ann_vol": 0.08365719235463426, "sharpe": 0.5861088880811577, "sharpe_excess": 0.5570633067817946, "max_drawdown": -0.1353218629064209, "total_return": 0.5053682316996919, "turnover": 0.41124487061053216, "n_trades": 972}
OOS: {"cagr": 0.03659765066638121, "ann_vol": 0.09020713702609112, "sharpe": 0.44360523216527153, "sharpe_excess": 0.1632826014108417, "max_drawdown": -0.22361170834165667, "total_return": 0.28535698003627497, "turnover": 4.06749552637959, "n_trades": 468}
BENCHMARK (monthly equal weight) OOS: {"cagr": 0.0844085788122435, "ann_vol": 0.10513721863818272, "sharpe": 0.8236101427906392, "sharpe_excess": 0.5830393212225498, "max_drawdown": -0.20523025321963173, "total_return": 0.7611323488677386, "turnover": 0.31130393189567673, "n_trades": 756}
FULL: {"cagr": 0.04079014969061867, "ann_vol": 0.08033233383879401, "sharpe": 0.5379138615166517, "sharpe_excess": 0.38351816695590235, "max_drawdown": -0.22361170834165633, "total_return": 0.8934749367634252, "turnover": 4.523531110849664, "n_trades": 1046}
BENCHMARK (monthly equal weight) FULL: {"cagr": 0.0629608884213384, "ann_vol": 0.09365516938858953, "sharpe": 0.6989469379142261, "sharpe_excess": 0.5663076938896147, "max_drawdown": -0.20523025321963217, "total_return": 1.6511526898041438, "turnover": 0.36753312803147015, "n_trades": 1728}
PARAM_COMBOS_TRIED: 6
已回测（待审查）
RESULTS_JSON: {"strategy": "1106_ diversification_quotients_based_on_var_a", "data_range": ["2010-01-04", "2025-12-31"], "benchmark": {"cagr": 0.0629608884213384, "ann_vol": 0.09365516938858953, "sharpe": 0.6989469379142261, "sharpe_excess": 0.5663076938896147, "max_drawdown": -0.20523025321963217, "total_return": 1.6511526898041438, "turnover": 0.36753312803147015, "n_trades": 1728}, "is": {"cagr": 0.0440610471934042, "ann_vol": 0.07174325453280521, "sharpe": 0.6369382657169744, "sharpe_excess": 0.6034846703392556, "max_drawdown": -0.19917100854893643, "total_return": 0.4731121129555744, "turnover": 4.878046406197425, "n_trades": 578}, "oos": {"cagr": 0.03659765066638121, "ann_vol": 0.09020713702609112, "sharpe": 0.44360523216527153, "sharpe_excess": 0.1632826014108417, "max_drawdown": -0.22361170834165667, "total_return": 0.28535698003627497, "turnover": 4.06749552637959, "n_trades": 468}, "full": {"cagr": 0.04079014969061867, "ann_vol": 0.08033233383879401, "sharpe": 0.5379138615166517, "sharpe_excess": 0.38351816695590235, "max_drawdown": -0.22361170834165633, "total_return": 0.8934749367634252, "turnover": 4.523531110849664, "n_trades": 1046}}
```
