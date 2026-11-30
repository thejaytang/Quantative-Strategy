# backtest_results — 851_dynamic_etf_portfolio_optimization_using

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C494；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/851_dynamic_etf_portfolio_optimization_using && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:23:20 CET；耗时：24s；退出码：0
- 日志路径：/workspace/investment-system/strategies/851_dynamic_etf_portfolio_optimization_using/logs/run_20261128_042320.log
- 日志 sha256：8063dc64cd5e3b1118747cd0601c3d67937427b4bd82ab24eaeaeaffb97be7e9
- 全样本 n_trades：1163
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:20:01+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized open/close with ex-date distribution reinvestment
ROBUSTNESS (IS only)
Default: {"cagr": 0.07451728602228247, "ann_vol": 0.07290095738258162, "sharpe": 1.0224938925496376, "sharpe_excess": 0.9503317486759715, "max_drawdown": -0.09807590676783384, "total_return": 0.775054946007953, "turnover": 6.221892178549188, "n_trades": 733}
Ridge penalty 0.5x: {"cagr": 0.06907585474793199, "ann_vol": 0.07633098332276786, "sharpe": 0.913372792877347, "sharpe_excess": 0.8445987882983748, "max_drawdown": -0.10524726235065007, "total_return": 0.7045420349954361, "turnover": 7.58712402331479, "n_trades": 761}
Ridge penalty 2x: {"cagr": 0.07281324281414192, "ann_vol": 0.07159438113874418, "sharpe": 1.0176617069322276, "sharpe_excess": 0.9440445628231443, "max_drawdown": -0.09303215365292805, "total_return": 0.752703672086656, "turnover": 5.380188344552126, "n_trades": 724}
Trailing 63-session downside moment: {"cagr": 0.07196975631150448, "ann_vol": 0.06840203663415721, "sharpe": 1.0503743251747715, "sharpe_excess": 0.9733652596066644, "max_drawdown": -0.09589913136049444, "total_return": 0.7417313693579264, "turnover": 4.791200527340821, "n_trades": 687}
IS: {"cagr": 0.07451728602228247, "ann_vol": 0.07290095738258162, "sharpe": 1.0224938925496376, "sharpe_excess": 0.9503317486759715, "max_drawdown": -0.09807590676783384, "total_return": 0.775054946007953, "turnover": 6.221892178549188, "n_trades": 733}
BENCHMARK equal-weight IS: {"cagr": 0.10785545297112287, "ann_vol": 0.10037353175194924, "sharpe": 1.0708849608953332, "sharpe_excess": 1.0177962798323599, "max_drawdown": -0.14811344051077535, "total_return": 1.2654720916384363, "turnover": 0.39582624000927535, "n_trades": 1152}
OOS: {"cagr": 0.05838429729967709, "ann_vol": 0.12687434294231795, "sharpe": 0.5110027546672116, "sharpe_excess": 0.3049654526288498, "max_drawdown": -0.3063837851202571, "total_return": 0.4043299628128927, "turnover": 4.426131534130208, "n_trades": 430}
BENCHMARK equal-weight OOS: {"cagr": 0.11874860717608504, "ann_vol": 0.1638536330555153, "sharpe": 0.7671996166408654, "sharpe_excess": 0.607467905192366, "max_drawdown": -0.30550257943557424, "total_return": 0.9571382911693593, "turnover": 0.3424385160542312, "n_trades": 864}
FULL: {"cagr": 0.0675758742417063, "ann_vol": 0.09965300638531685, "sharpe": 0.7062701155948223, "sharpe_excess": 0.5636995419973062, "max_drawdown": -0.306383785120257, "total_return": 1.492762846318199, "turnover": 5.45257199338333, "n_trades": 1163}
BENCHMARK equal-weight FULL: {"cagr": 0.11250913229624726, "ann_vol": 0.1313596528820688, "sharpe": 0.8776979120339883, "sharpe_excess": 0.7692228016380456, "max_drawdown": -0.30550257943557446, "total_return": 3.433842178121081, "turnover": 0.37295445372398944, "n_trades": 2016}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "851_ dynamic_etf_portfolio_optimization_using", "data_range": ["2012-01-03", "2025-12-31"], "is": {"cagr": 0.07451728602228247, "ann_vol": 0.07290095738258162, "sharpe": 1.0224938925496376, "sharpe_excess": 0.9503317486759715, "max_drawdown": -0.09807590676783384, "total_return": 0.775054946007953, "turnover": 6.221892178549188, "n_trades": 733}, "oos": {"cagr": 0.05838429729967709, "ann_vol": 0.12687434294231795, "sharpe": 0.5110027546672116, "sharpe_excess": 0.3049654526288498, "max_drawdown": -0.3063837851202571, "total_return": 0.4043299628128927, "turnover": 4.426131534130208, "n_trades": 430}, "full": {"cagr": 0.0675758742417063, "ann_vol": 0.09965300638531685, "sharpe": 0.7062701155948223, "sharpe_excess": 0.5636995419973062, "max_drawdown": -0.306383785120257, "total_return": 1.492762846318199, "turnover": 5.45257199338333, "n_trades": 1163}, "benchmark": {"cagr": 0.11250913229624726, "ann_vol": 0.1313596528820688, "sharpe": 0.8776979120339883, "sharpe_excess": 0.7692228016380456, "max_drawdown": -0.30550257943557446, "total_return": 3.433842178121081, "turnover": 0.37295445372398944, "n_trades": 2016}}
```
