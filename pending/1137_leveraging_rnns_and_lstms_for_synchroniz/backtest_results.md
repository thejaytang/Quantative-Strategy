# backtest_results — 1137_leveraging_rnns_and_lstms_for_synchroniz

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C597；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1137_leveraging_rnns_and_lstms_for_synchroniz && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:44:39 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1137_leveraging_rnns_and_lstms_for_synchroniz/logs/run_20261129_154439.log
- 日志 sha256：f9df6e9733dbb61f5f2de7f529683032b36827dc371873b617549e2c73d17f88
- 全样本 n_trades：2876
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:42:58+00:00
PRICE_ADJUSTMENT: Yahoo Finance yfinance auto_adjust=True total-return Open and Close
ROBUSTNESS (IS only)
{"block": 15, "recurrence_quantile": 0.45, "friction_multiplier": 1, "cagr": 0.0020820255133089383, "ann_vol": 0.1692762483604273, "sharpe": 0.09686873955466593, "sharpe_excess": 0.060301299935101076, "max_drawdown": -0.31819862863423654, "total_return": 0.01430548877707194, "turnover": 25.023966740335073, "n_trades": 1551}
{"block": 25, "recurrence_quantile": 0.45, "friction_multiplier": 1, "cagr": 0.04204847068541606, "ann_vol": 0.16590669778717373, "sharpe": 0.33113158103532747, "sharpe_excess": 0.29379382883473343, "max_drawdown": -0.2898415954991169, "total_return": 0.3248391092479337, "turnover": 18.98081088698468, "n_trades": 1452}
{"block": 20, "recurrence_quantile": 0.4, "friction_multiplier": 1, "cagr": 0.02044969704619537, "ann_vol": 0.1677821431830269, "sharpe": 0.204489268098376, "sharpe_excess": 0.16760747300007336, "max_drawdown": -0.31385201952249897, "total_return": 0.14826216043125262, "turnover": 22.535461248051565, "n_trades": 1509}
{"block": 20, "recurrence_quantile": 0.5, "friction_multiplier": 1, "cagr": 0.028116285544151243, "ann_vol": 0.1671531956153081, "sharpe": 0.2494206683071972, "sharpe_excess": 0.21239070190598677, "max_drawdown": -0.2954620571361678, "total_return": 0.20848382827396383, "turnover": 21.666064961139842, "n_trades": 1497}
{"block": 20, "recurrence_quantile": 0.45, "friction_multiplier": 2, "cagr": -0.01700781423259423, "ann_vol": 0.16695411465979354, "sharpe": -0.019302316913428638, "sharpe_excess": -0.05636776220668278, "max_drawdown": -0.3559238879363229, "total_return": -0.11054971800934243, "turnover": 21.697956080299143, "n_trades": 1498}
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.026594619335714498, "ann_vol": 0.16656651847597786, "sharpe": 0.2408182778442534, "sharpe_excess": 0.2036594560924238, "max_drawdown": -0.28819298409495775, "total_return": 0.19632126090823543, "turnover": 21.738845630399563, "n_trades": 1498}
OOS: {"cagr": -0.013395609906116879, "ann_vol": 0.1905877387123783, "sharpe": 0.02500489122733345, "sharpe_excess": -0.11394101476534935, "max_drawdown": -0.41312442480973344, "total_return": -0.07649487708159286, "turnover": 23.48788626488833, "n_trades": 1378}
FULL: {"cagr": 0.007860351215387418, "ann_vol": 0.17807946202542985, "sharpe": 0.13324435159333364, "sharpe_excess": 0.045590576901817226, "max_drawdown": -0.48140842645275594, "total_return": 0.10480881310496581, "turnover": 22.549576124004545, "n_trades": 2876}
BENCHMARK: {"name": "Equal-weight NSE universe buy-and-hold", "cagr": 0.1117990959821431, "ann_vol": 0.16537002037971557, "sharpe": 0.723803957383155, "sharpe_excess": 0.6288971288363969, "max_drawdown": -0.35473652355571006, "total_return": 2.8540941152975665, "turnover": 0.07839674407520529, "n_trades": 8}
RESULTS_JSON: {"strategy": "1137_ leveraging_rnns_and_lstms_for_synchroniz", "data_range": {"start": "2013-01-01", "end": "2025-12-31"}, "is": {"cagr": 0.026594619335714498, "ann_vol": 0.16656651847597786, "sharpe": 0.2408182778442534, "sharpe_excess": 0.2036594560924238, "max_drawdown": -0.28819298409495775, "total_return": 0.19632126090823543, "turnover": 21.738845630399563, "n_trades": 1498}, "oos": {"cagr": -0.013395609906116879, "ann_vol": 0.1905877387123783, "sharpe": 0.02500489122733345, "sharpe_excess": -0.11394101476534935, "max_drawdown": -0.41312442480973344, "total_return": -0.07649487708159286, "turnover": 23.48788626488833, "n_trades": 1378}, "full": {"cagr": 0.007860351215387418, "ann_vol": 0.17807946202542985, "sharpe": 0.13324435159333364, "sharpe_excess": 0.045590576901817226, "max_drawdown": -0.48140842645275594, "total_return": 0.10480881310496581, "turnover": 22.549576124004545, "n_trades": 2876}, "benchmark": {"name": "Equal-weight NSE universe buy-and-hold", "cagr": 0.1117990959821431, "ann_vol": 0.16537002037971557, "sharpe": 0.723803957383155, "sharpe_excess": 0.6288971288363969, "max_drawdown": -0.35473652355571006, "total_return": 2.8540941152975665, "turnover": 0.07839674407520529, "n_trades": 8}}
```
