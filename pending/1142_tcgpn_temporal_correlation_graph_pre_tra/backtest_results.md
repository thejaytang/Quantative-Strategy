# backtest_results — 1142_tcgpn_temporal_correlation_graph_pre_tra

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C602；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1142_tcgpn_temporal_correlation_graph_pre_tra && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:49:52 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1142_tcgpn_temporal_correlation_graph_pre_tra/logs/run_20261129_154952.log
- 日志 sha256：ea6af58c7162a490c1e9d462e8fb64ca17552cc82fd36c54113851ca1a1bc5a5
- 全样本 n_trades：899
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:43:50+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False); explicit ex-date cash distributions
ROBUSTNESS (IS only)
lookback_24: {"cagr": 0.15707754569278487, "ann_vol": 0.2570635118679845, "sharpe": 0.6962051090948586, "sharpe_excess": 0.6578005334136803, "max_drawdown": -0.42824647879102573, "total_return": 1.0728166585494368, "turnover": 21.263044426417682, "n_trades": 451}
lookback_36: {"cagr": 0.2072027879217051, "ann_vol": 0.24182051650327596, "sharpe": 0.8995547741276477, "sharpe_excess": 0.8587989701675562, "max_drawdown": -0.3141375272613318, "total_return": 1.561985243287542, "turnover": 20.12220455409383, "n_trades": 439}
no_graph: {"cagr": 0.11346214198095561, "ann_vol": 0.2880333981775288, "sharpe": 0.5187510385726154, "sharpe_excess": 0.4844843371311601, "max_drawdown": -0.4625036726516738, "total_return": 0.7107716997840325, "turnover": 19.41794813821314, "n_trades": 432}
higher_cost: {"cagr": 0.22998157778015527, "ann_vol": 0.22957683785155197, "sharpe": 1.0163223280785567, "sharpe_excess": 0.9734403357929657, "max_drawdown": -0.31272211240184566, "total_return": 1.812783419760298, "turnover": 20.968734743165605, "n_trades": 448}
IS: {"cagr": 0.256089504883918, "ann_vol": 0.2294809063133786, "sharpe": 1.1082488349375383, "sharpe_excess": 1.0653586883663704, "max_drawdown": -0.3099901396410013, "total_return": 2.1239925951924357, "turnover": 20.987639394543354, "n_trades": 448}
BENCHMARK VTI IS: {"cagr": 0.15747063088563884, "ann_vol": 0.1917687845060838, "sharpe": 0.8593063140181274, "sharpe_excess": 0.8077708189049742, "max_drawdown": -0.3500028759232753, "total_return": 1.076337164517775, "turnover": 0.21734942799254803, "n_trades": 20}
OOS: {"cagr": 0.05499164293227832, "ann_vol": 0.21146641863466284, "sharpe": 0.35862735955356234, "sharpe_excess": 0.21381052867159328, "max_drawdown": -0.3740392824502361, "total_return": 0.30552083429760524, "turnover": 21.168633468643232, "n_trades": 451}
BENCHMARK VTI OOS: {"cagr": 0.13100444419235702, "ann_vol": 0.17472985025658153, "sharpe": 0.791891331828013, "sharpe_excess": 0.616508187505487, "max_drawdown": -0.2533561083027883, "total_return": 0.8461235289561335, "turnover": 0.014126914141832684, "n_trades": 20}
FULL: {"cagr": 0.1513174386939513, "ann_vol": 0.2206996359787979, "sharpe": 0.7486273675038827, "sharpe_excess": 0.6569265813498272, "max_drawdown": -0.3740392824502369, "total_return": 3.0784374192151596, "turnover": 21.077992442671974, "n_trades": 899}
BENCHMARK VTI FULL: {"cagr": 0.14418206946304069, "ann_vol": 0.18342618373371697, "sharpe": 0.8264829298601032, "sharpe_excess": 0.7160786887991072, "max_drawdown": -0.3500028759232753, "total_return": 2.8331748934623473, "turnover": 0.11589984371146299, "n_trades": 40}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: lagged close features, open-priced fills, ex-date distributions, split-scale ratios, pre-evaluation fit and IS-only variants
已回测
RESULTS_JSON: {"strategy": "1142_tcgpn_temporal_correlation_graph_pre_tra", "data_range": ["2016-01-04", "2025-12-31"], "is": {"cagr": 0.256089504883918, "ann_vol": 0.2294809063133786, "sharpe": 1.1082488349375383, "sharpe_excess": 1.0653586883663704, "max_drawdown": -0.3099901396410013, "total_return": 2.1239925951924357, "turnover": 20.987639394543354, "n_trades": 448}, "oos": {"cagr": 0.05499164293227832, "ann_vol": 0.21146641863466284, "sharpe": 0.35862735955356234, "sharpe_excess": 0.21381052867159328, "max_drawdown": -0.3740392824502361, "total_return": 0.30552083429760524, "turnover": 21.168633468643232, "n_trades": 451}, "full": {"cagr": 0.1513174386939513, "ann_vol": 0.2206996359787979, "sharpe": 0.7486273675038827, "sharpe_excess": 0.6569265813498272, "max_drawdown": -0.3740392824502369, "total_return": 3.0784374192151596, "turnover": 21.077992442671974, "n_trades": 899}, "benchmark": {"cagr": 0.14418206946304069, "ann_vol": 0.18342618373371697, "sharpe": 0.8264829298601032, "sharpe_excess": 0.7160786887991072, "max_drawdown": -0.3500028759232753, "total_return": 2.8331748934623473, "turnover": 0.11589984371146299, "n_trades": 40}}
```
