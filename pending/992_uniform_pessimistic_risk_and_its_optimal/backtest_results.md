# backtest_results — 992_uniform_pessimistic_risk_and_its_optimal

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C406；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/992_uniform_pessimistic_risk_and_its_optimal && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 20:05:22 CET；耗时：12s；退出码：0
- 日志路径：/workspace/investment-system/strategies/992_uniform_pessimistic_risk_and_its_optimal/logs/run_20261128_200522.log
- 日志 sha256：60b02e554b3655b68633d3516951c4b1ecc72dec7e7a062b3074be3324a86346
- 全样本 n_trades：353
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T17:11:31+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted OHLC, explicit ex-date cash distributions
ROBUSTNESS (IS only)
  lookback_sessions=220 {"cagr": 0.11193350176163053, "ann_vol": 0.1510151736571504, "sharpe": 0.7785124312018536, "sharpe_excess": 0.7041104009431538, "max_drawdown": -0.36633584065965297, "total_return": 2.3395611041447903, "turnover": 2.594570103068523, "n_trades": 283}
  lookback_sessions=260 {"cagr": 0.11479261702048515, "ann_vol": 0.14843936196779778, "sharpe": 0.8066992695292238, "sharpe_excess": 0.7310658044388688, "max_drawdown": -0.35608782754837165, "total_return": 2.4384642104885326, "turnover": 2.6807316633841873, "n_trades": 281}
  friction_multiplier=2 {"cagr": 0.11458715168017553, "ann_vol": 0.14930405989398418, "sharpe": 0.8016388407913835, "sharpe_excess": 0.7264020796017927, "max_drawdown": -0.3597253895059057, "total_return": 2.431268616033015, "turnover": 2.804932759333445, "n_trades": 290}
PARAM_COMBOS_TRIED: 4
IS {"cagr": 0.1161565617498912, "ann_vol": 0.14928254091982418, "sharpe": 0.8111621724628657, "sharpe_excess": 0.7359124223727957, "max_drawdown": -0.3595396342823962, "total_return": 2.4865808441967494, "turnover": 2.8062842514041906, "n_trades": 290}
BENCHMARK IS {"cagr": 0.12773334209842435, "ann_vol": 0.16327324617128863, "sharpe": 0.8184307402694012, "sharpe_excess": 0.7496433193436122, "max_drawdown": -0.3654067294331925, "total_return": 2.9203976094099833, "turnover": 0.25601535270986236, "n_trades": 432}
OOS {"cagr": 0.1095607706360735, "ann_vol": 0.1070180961926288, "sharpe": 1.0251235642036758, "sharpe_excess": 0.6374288473843945, "max_drawdown": -0.1103242355219789, "total_return": 0.28881377349780846, "turnover": 1.6287322507018467, "n_trades": 63}
BENCHMARK OOS {"cagr": 0.1470000361952133, "ann_vol": 0.1268119367521762, "sharpe": 1.1450539801620758, "sharpe_excess": 0.8170593699607253, "max_drawdown": -0.15738119084885394, "total_return": 0.39753642699919567, "turnover": 0.1956850669636017, "n_trades": 90}
FULL {"cagr": 0.11498774489769925, "ann_vol": 0.14271163528760852, "sharpe": 0.8344075460190247, "sharpe_excess": 0.7181998565163054, "max_drawdown": -0.3595396342823962, "total_return": 3.4935534144143707, "turnover": 2.598122572636745, "n_trades": 353}
BENCHMARK FULL {"cagr": 0.13111550577164444, "ann_vol": 0.1574272555488943, "sharpe": 0.8618244772962671, "sharpe_excess": 0.7564187284303759, "max_drawdown": -0.3654067294331925, "total_return": 4.47889846747099, "turnover": 0.24535047034885332, "n_trades": 522}
STATUS: 已回测（待审）
RESULTS_JSON: {"strategy": "992_uniform_pessimistic_risk_and_its_optimal", "data_range": ["2013-01-02", "2026-10-30"], "is": {"cagr": 0.1161565617498912, "ann_vol": 0.14928254091982418, "sharpe": 0.8111621724628657, "sharpe_excess": 0.7359124223727957, "max_drawdown": -0.3595396342823962, "total_return": 2.4865808441967494, "turnover": 2.8062842514041906, "n_trades": 290}, "oos": {"cagr": 0.1095607706360735, "ann_vol": 0.1070180961926288, "sharpe": 1.0251235642036758, "sharpe_excess": 0.6374288473843945, "max_drawdown": -0.1103242355219789, "total_return": 0.28881377349780846, "turnover": 1.6287322507018467, "n_trades": 63}, "full": {"cagr": 0.11498774489769925, "ann_vol": 0.14271163528760852, "sharpe": 0.8344075460190247, "sharpe_excess": 0.7181998565163054, "max_drawdown": -0.3595396342823962, "total_return": 3.4935534144143707, "turnover": 2.598122572636745, "n_trades": 353}, "benchmark": {"name": "equal_weight_sector_etfs", "cagr": 0.13111550577164444, "ann_vol": 0.1574272555488943, "sharpe": 0.8618244772962671, "sharpe_excess": 0.7564187284303759, "max_drawdown": -0.3654067294331925, "total_return": 4.47889846747099, "turnover": 0.24535047034885332, "n_trades": 522}}
```
