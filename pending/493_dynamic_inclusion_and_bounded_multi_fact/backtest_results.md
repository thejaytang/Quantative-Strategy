# backtest_results — 493_dynamic_inclusion_and_bounded_multi_fact

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C125；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/493_dynamic_inclusion_and_bounded_multi_fact && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 08:42:40 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/493_dynamic_inclusion_and_bounded_multi_fact/logs/run_20261127_084240.log
- 日志 sha256：acd18256622d06de3ddcb47608037203d578439431b8667e8932ad62d7ec4447
- 全样本 n_trades：602
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T07:15:45+00:00
PRICE_ADJUSTMENT: yfinance Adj Close total-return proxy (auto_adjust=False); Close x Volume for liquidity
ROBUSTNESS (IS only; official parameters fixed before evaluation)
  official: {"cagr": 0.11105759912214586, "ann_vol": 0.15055534657521594, "sharpe": 0.7750634693193862, "sharpe_excess": 0.758730594097137, "max_drawdown": -0.1989142624561, "total_return": 1.5757469216375868, "turnover": 0.24857844368617488, "n_trades": 323}
  lower_tilt {"tilt_strength": 0.3}: {"cagr": 0.1112775155443324, "ann_vol": 0.15056232731851812, "sharpe": 0.7763494136379397, "sharpe_excess": 0.7600148332016511, "max_drawdown": -0.19816824653626852, "total_return": 1.58033090830593, "turnover": 0.23465142825757176, "n_trades": 323}
  higher_tilt {"tilt_strength": 0.5}: {"cagr": 0.11098541212355162, "ann_vol": 0.15057167876310348, "sharpe": 0.7745642031865805, "sharpe_excess": 0.7582341660642876, "max_drawdown": -0.1998478372925373, "total_return": 1.574243818291655, "turnover": 0.2572422038528479, "n_trades": 323}
  lower_liquidity_floor {"min_dollar_volume": 7500000}: {"cagr": 0.11091446940220795, "ann_vol": 0.15075449828219667, "sharpe": 0.7733849429719517, "sharpe_excess": 0.7570764198463696, "max_drawdown": -0.19891426245610078, "total_return": 1.5727673832592344, "turnover": 0.21500224152052103, "n_trades": 325}
  higher_liquidity_floor {"min_dollar_volume": 12500000}: {"cagr": 0.10963626987278641, "ann_vol": 0.15012387285917075, "sharpe": 0.7683275527816913, "sharpe_excess": 0.7519543927387382, "max_drawdown": -0.19891426245609978, "total_return": 1.546294551822451, "turnover": 0.26773370397030816, "n_trades": 315}
  higher_slippage {"slippage_bps": 20.0}: {"cagr": 0.11041506957658709, "ann_vol": 0.15054263868624324, "sharpe": 0.7712721390780145, "sharpe_excess": 0.7549428888623875, "max_drawdown": -0.19891426245609956, "total_return": 1.5623953260891001, "turnover": 0.2486058779805735, "n_trades": 323}
IS: {"cagr": 0.11105759912214586, "ann_vol": 0.15055534657521594, "sharpe": 0.7750634693193862, "sharpe_excess": 0.758730594097137, "max_drawdown": -0.1989142624561, "total_return": 1.5757469216375868, "turnover": 0.24857844368617488, "n_trades": 323}
BENCHMARK IS: {"cagr": 0.11262652038624776, "ann_vol": 0.15118395480395316, "sharpe": 0.7818059818433777, "sharpe_excess": 0.765528953755067, "max_drawdown": -0.19938719795069693, "total_return": 1.6086088457527614, "turnover": 0.20718443562999292, "n_trades": 323}
OOS: {"cagr": 0.14672014566503977, "ann_vol": 0.19309460169339146, "sharpe": 0.8062252678219488, "sharpe_excess": 0.675106969257846, "max_drawdown": -0.35897856105858317, "total_return": 1.6017066506341475, "turnover": 0.11463772210341333, "n_trades": 279}
BENCHMARK OOS: {"cagr": 0.14821187600645347, "ann_vol": 0.19549859096640126, "sharpe": 0.8053665781475849, "sharpe_excess": 0.6758714497843512, "max_drawdown": -0.3639634481952475, "total_return": 1.6254364514029342, "turnover": 0.07026712063326832, "n_trades": 279}
FULL: {"cagr": 0.126516997682117, "ann_vol": 0.17045393802769815, "sharpe": 0.7846240919083144, "sharpe_excess": 0.7116043255848308, "max_drawdown": -0.3589785610585835, "total_return": 5.701337896374921, "turnover": 0.18999602072751176, "n_trades": 602}
BENCHMARK FULL: {"cagr": 0.1280529430432047, "ann_vol": 0.1719584690443361, "sharpe": 0.7871911157962701, "sharpe_excess": 0.7148139146769596, "max_drawdown": -0.3639634481952475, "total_return": 5.848736751091491, "turnover": 0.14730012290776745, "n_trades": 602}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "493_dynamic_inclusion_and_bounded_multi_fact", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.11105759912214586, "ann_vol": 0.15055534657521594, "sharpe": 0.7750634693193862, "sharpe_excess": 0.758730594097137, "max_drawdown": -0.1989142624561, "total_return": 1.5757469216375868, "turnover": 0.24857844368617488, "n_trades": 323}, "oos": {"cagr": 0.14672014566503977, "ann_vol": 0.19309460169339146, "sharpe": 0.8062252678219488, "sharpe_excess": 0.675106969257846, "max_drawdown": -0.35897856105858317, "total_return": 1.6017066506341475, "turnover": 0.11463772210341333, "n_trades": 279}, "full": {"cagr": 0.126516997682117, "ann_vol": 0.17045393802769815, "sharpe": 0.7846240919083144, "sharpe_excess": 0.7116043255848308, "max_drawdown": -0.3589785610585835, "total_return": 5.701337896374921, "turnover": 0.18999602072751176, "n_trades": 602}, "benchmark": {"name": "Equal weight, same dynamic eligibility", "is": {"cagr": 0.11262652038624776, "ann_vol": 0.15118395480395316, "sharpe": 0.7818059818433777, "sharpe_excess": 0.765528953755067, "max_drawdown": -0.19938719795069693, "total_return": 1.6086088457527614, "turnover": 0.20718443562999292, "n_trades": 323}, "oos": {"cagr": 0.14821187600645347, "ann_vol": 0.19549859096640126, "sharpe": 0.8053665781475849, "sharpe_excess": 0.6758714497843512, "max_drawdown": -0.3639634481952475, "total_return": 1.6254364514029342, "turnover": 0.07026712063326832, "n_trades": 279}, "full": {"cagr": 0.1280529430432047, "ann_vol": 0.1719584690443361, "sharpe": 0.7871911157962701, "sharpe_excess": 0.7148139146769596, "max_drawdown": -0.3639634481952475, "total_return": 5.848736751091491, "turnover": 0.14730012290776745, "n_trades": 602}}}
```
