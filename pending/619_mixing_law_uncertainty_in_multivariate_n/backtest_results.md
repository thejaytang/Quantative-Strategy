# backtest_results — 619_mixing_law_uncertainty_in_multivariate_n

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C210；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/619_mixing_law_uncertainty_in_multivariate_n && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:32:03 CET；耗时：49s；退出码：0
- 日志路径：/workspace/investment-system/strategies/619_mixing_law_uncertainty_in_multivariate_n/logs/run_20261127_183203.log
- 日志 sha256：5f4b3aeca32f0143ac0a024b8c938dc4b84581d08fbf274882d4c069049da9d0
- 全样本 n_trades：899
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:23:23+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized OHLC (auto_adjust=False); total return via ex-date distributions and previous close
ADJUSTMENT_AUDIT: max gap vs Yahoo Adj Close 0.014 bps, 0 asset-sessions above 25 bps
ROBUSTNESS (IS only; official configuration fixed)
  lookback=210 {"cagr": 0.005445090258419771, "ann_vol": 0.0035931438382098353, "sharpe": 1.5131125298765464, "sharpe_excess": 0.4877672946823353, "max_drawdown": -0.003884039499004177, "total_return": 0.06148499476780955, "turnover": 0.22892252197880378, "n_trades": 589}
  lookback=294 {"cagr": 0.005435789168587446, "ann_vol": 0.0036057957352205678, "sharpe": 1.505250421760745, "sharpe_excess": 0.48295178796018734, "max_drawdown": -0.004131137784910366, "total_return": 0.06137710215962611, "turnover": 0.2033097242081858, "n_trades": 583}
  annual_reference=4.0% {"cagr": 0.005029568736907741, "ann_vol": 0.003147765174265699, "sharpe": 1.5954065148209748, "sharpe_excess": 0.4452197377530949, "max_drawdown": -0.0030490203877455713, "total_return": 0.05667466017879019, "turnover": 0.1843200701615577, "n_trades": 589}
  annual_reference=6.0% {"cagr": 0.005677555528910139, "ann_vol": 0.004123686934584482, "sharpe": 1.374998222789036, "sharpe_excess": 0.45518810746889227, "max_drawdown": -0.00542924404660905, "total_return": 0.0641848315813438, "turnover": 0.25069443751506515, "n_trades": 589}
  cost_multiplier=2 {"cagr": 0.005245245806518417, "ann_vol": 0.0036146897140435195, "sharpe": 1.4491209194722638, "sharpe_excess": 0.4080924510664281, "max_drawdown": -0.003778692300818065, "total_return": 0.05916899259545416, "turnover": 0.2176423698496621, "n_trades": 589}
DIAGNOSTICS: 197 monthly signals; 172 retained multiple mixing families; EM cap reached in 0/2585 fits across all runs; risky fills IS=456, OOS=245
LOOK_AHEAD_CHECK: close signal and trailing model validation; later open fills; ex-date actions and split-normalized ratios; IS-only variants, continuous frozen-spec OOS
IS: {"cagr": 0.005354657693223741, "ann_vol": 0.003604780618216224, "sharpe": 1.4832869497936774, "sharpe_excess": 0.451357019313432, "max_drawdown": -0.0037730453526105823, "total_return": 0.060436399968014864, "turnover": 0.2176841886231891, "n_trades": 589}
OOS: {"cagr": 0.03273378387547554, "ann_vol": 0.003292378594100455, "sharpe": 9.785302004425915, "sharpe_excess": 0.5807818451266995, "max_drawdown": -0.0017421178904379886, "total_return": 0.1895476654642687, "turnover": 0.09929249342597192, "n_trades": 310}
FULL: {"cagr": 0.014282747743263435, "ann_vol": 0.003593790901851519, "sharpe": 3.9480775501033984, "sharpe_excess": 0.48421259209118045, "max_drawdown": -0.0037730453526105823, "total_return": 0.26143964395528485, "turnover": 0.17872709580084334, "n_trades": 899}
BENCHMARK: {"cagr": 0.14371636969858348, "ann_vol": 0.17121927800405676, "sharpe": 0.8702991927204677, "sharpe_excess": 0.7940445150818443, "max_drawdown": -0.33717263923504426, "total_return": 8.017340741880219, "turnover": 0.061030788216262594, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
RUN_STATUS: 已回测
REVIEW_STATUS: pending review
RESULTS_JSON: {"strategy": "619_mixing_law_uncertainty_in_multivariate_n", "data_range": ["2010-01-04", "2026-06-01"], "is": {"cagr": 0.005354657693223741, "ann_vol": 0.003604780618216224, "sharpe": 1.4832869497936774, "sharpe_excess": 0.451357019313432, "max_drawdown": -0.0037730453526105823, "total_return": 0.060436399968014864, "turnover": 0.2176841886231891, "n_trades": 589}, "oos": {"cagr": 0.03273378387547554, "ann_vol": 0.003292378594100455, "sharpe": 9.785302004425915, "sharpe_excess": 0.5807818451266995, "max_drawdown": -0.0017421178904379886, "total_return": 0.1895476654642687, "turnover": 0.09929249342597192, "n_trades": 310}, "full": {"cagr": 0.014282747743263435, "ann_vol": 0.003593790901851519, "sharpe": 3.9480775501033984, "sharpe_excess": 0.48421259209118045, "max_drawdown": -0.0037730453526105823, "total_return": 0.26143964395528485, "turnover": 0.17872709580084334, "n_trades": 899}, "benchmark": {"cagr": 0.14371636969858348, "ann_vol": 0.17121927800405676, "sharpe": 0.8702991927204677, "sharpe_excess": 0.7940445150818443, "max_drawdown": -0.33717263923504426, "total_return": 8.017340741880219, "turnover": 0.061030788216262594, "n_trades": 1}}
```
