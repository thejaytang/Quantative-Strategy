# backtest_results — 556_unified_approach_to_portfolio_optimizati

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C173；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/556_unified_approach_to_portfolio_optimizati && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:14:24 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/556_unified_approach_to_portfolio_optimizati/logs/run_20261127_101424.log
- 日志 sha256：6f843db4cf071a733ae2c42f7b1d8da608a9e723f44b3fab69fb3c63c0df38fc
- 全样本 n_trades：623
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:12:04+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return
DATA_SOURCE: Yahoo Finance via yfinance download
SHARPE_EXCESS_PROXY: BIL adjusted daily return
ROBUSTNESS (IS only)
lookback=420: {"cagr": 0.07509117885949057, "ann_vol": 0.19847323416856358, "sharpe": 0.4641815933856819, "sharpe_excess": 0.4615065562663232, "max_drawdown": -0.4470973479421648, "total_return": 0.7831506616356201, "turnover": 3.2541283099762053, "n_trades": 304}
  OPTIMIZER_FALLBACKS mean_variance=0 tail_match=0
lookback=588: {"cagr": 0.050860662603990026, "ann_vol": 0.19885662035962354, "sharpe": 0.34904383559580143, "sharpe_excess": 0.3464457362686512, "max_drawdown": -0.4638399089866708, "total_return": 0.48629354523842294, "turnover": 3.1201308361371676, "n_trades": 302}
  OPTIMIZER_FALLBACKS mean_variance=0 tail_match=0
tail_tilt=0.25: {"cagr": 0.06868114352052768, "ann_vol": 0.19040605978868289, "sharpe": 0.444216044172671, "sharpe_excess": 0.4414394471975152, "max_drawdown": -0.43622448948867565, "total_return": 0.6999718958956549, "turnover": 2.7554955047052303, "n_trades": 327}
  OPTIMIZER_FALLBACKS mean_variance=0 tail_match=0
tail_tilt=0.75: {"cagr": 0.0557777753455988, "ann_vol": 0.2018381819371937, "sharpe": 0.37000240825820835, "sharpe_excess": 0.36741525332513447, "max_drawdown": -0.4796599371415542, "total_return": 0.5427640134929301, "turnover": 3.4608079562453273, "n_trades": 300}
  OPTIMIZER_FALLBACKS mean_variance=0 tail_match=0
mean_variance_only: {"cagr": 0.06888580730699356, "ann_vol": 0.18474468066698602, "sharpe": 0.45306141697142255, "sharpe_excess": 0.4502017630846503, "max_drawdown": -0.3938513121405005, "total_return": 0.7025742623661548, "turnover": 1.109453621546643, "n_trades": 286}
  OPTIMIZER_FALLBACKS mean_variance=0 tail_match=0
cost_and_slippage_multiplier=2: {"cagr": 0.05644904412817531, "ann_vol": 0.1968355463954612, "sharpe": 0.37755284218527946, "sharpe_excess": 0.3748974879199665, "max_drawdown": -0.4646122355159552, "total_return": 0.5506169415947093, "turnover": 3.409032233915702, "n_trades": 312}
  OPTIMIZER_FALLBACKS mean_variance=0 tail_match=0
DEFAULT_OPTIMIZER_FALLBACKS mean_variance=0 tail_match=0
IS: {"cagr": 0.06005957429736419, "ann_vol": 0.19680370661098517, "sharpe": 0.39491875535392323, "sharpe_excess": 0.39225457653663015, "max_drawdown": -0.46243964794800774, "total_return": 0.5934580409703172, "turnover": 3.4103092806085322, "n_trades": 312}
OOS: {"cagr": 0.10270347223240894, "ann_vol": 0.32379947443404566, "sharpe": 0.4644937863707107, "sharpe_excess": 0.3894223128194425, "max_drawdown": -0.5985832716818191, "total_return": 1.1818631197468021, "turnover": 1.8128459291521324, "n_trades": 311}
FULL: {"cagr": 0.08116070029969169, "ann_vol": 0.26788031380633903, "sharpe": 0.4257278028138034, "sharpe_excess": 0.3794223665839493, "max_drawdown": -0.6504092570071055, "total_return": 2.476707332457141, "turnover": 2.611974588814591, "n_trades": 623}
BENCHMARK: XLE buy and hold
BENCHMARK_IS: {"cagr": 0.047932470145057415, "ann_vol": 0.21834749296110229, "sharpe": 0.32377777226057003, "sharpe_excess": 0.3213904314180243, "max_drawdown": -0.46745764978192406, "total_return": 0.45353105245811576, "turnover": 0.12506122789282254, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.07292210746755501, "ann_vol": 0.3178334010467547, "sharpe": 0.3817913988815595, "sharpe_excess": 0.3053175826515617, "max_drawdown": -0.6681303291832448, "total_return": 0.7536343349928851, "turnover": 0.0, "n_trades": 0}
BENCHMARK_FULL: {"cagr": 0.060347464195664724, "ann_vol": 0.2726126466727653, "sharpe": 0.3521790937376921, "sharpe_excess": 0.3066791956860711, "max_drawdown": -0.7126276756710129, "total_return": 1.5489619605689016, "turnover": 0.06256169278038066, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "556_ unified_approach_to_portfolio_optimizati", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.06005957429736419, "ann_vol": 0.19680370661098517, "sharpe": 0.39491875535392323, "sharpe_excess": 0.39225457653663015, "max_drawdown": -0.46243964794800774, "total_return": 0.5934580409703172, "turnover": 3.4103092806085322, "n_trades": 312}, "oos": {"cagr": 0.10270347223240894, "ann_vol": 0.32379947443404566, "sharpe": 0.4644937863707107, "sharpe_excess": 0.3894223128194425, "max_drawdown": -0.5985832716818191, "total_return": 1.1818631197468021, "turnover": 1.8128459291521324, "n_trades": 311}, "full": {"cagr": 0.08116070029969169, "ann_vol": 0.26788031380633903, "sharpe": 0.4257278028138034, "sharpe_excess": 0.3794223665839493, "max_drawdown": -0.6504092570071055, "total_return": 2.476707332457141, "turnover": 2.611974588814591, "n_trades": 623}, "benchmark": {"is": {"cagr": 0.047932470145057415, "ann_vol": 0.21834749296110229, "sharpe": 0.32377777226057003, "sharpe_excess": 0.3213904314180243, "max_drawdown": -0.46745764978192406, "total_return": 0.45353105245811576, "turnover": 0.12506122789282254, "n_trades": 1}, "oos": {"cagr": 0.07292210746755501, "ann_vol": 0.3178334010467547, "sharpe": 0.3817913988815595, "sharpe_excess": 0.3053175826515617, "max_drawdown": -0.6681303291832448, "total_return": 0.7536343349928851, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.060347464195664724, "ann_vol": 0.2726126466727653, "sharpe": 0.3521790937376921, "sharpe_excess": 0.3066791956860711, "max_drawdown": -0.7126276756710129, "total_return": 1.5489619605689016, "turnover": 0.06256169278038066, "n_trades": 1}}}
```
