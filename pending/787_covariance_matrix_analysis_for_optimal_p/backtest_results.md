# backtest_results — 787_covariance_matrix_analysis_for_optimal_p

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C320；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/787_covariance_matrix_analysis_for_optimal_p && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:54:40 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/787_covariance_matrix_analysis_for_optimal_p/logs/run_20261127_195440.log
- 日志 sha256：b8adb9913e0c16175e9412ef26edb724fc2364732932ad2bc9068ed4fad6d9b7
- 全样本 n_trades：535
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:51:44+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-adjusted opens/closes, forward total return with ex-date opening reinvestment
IS_RANGE: 2019-05-02 through 2022-12-30
OOS_RANGE: 2023-01-03 through 2025-12-31
ROBUSTNESS (IS only)
rho_0.3: {"cagr": 0.10168711354366011, "ann_vol": 0.19054385676193217, "sharpe": 0.604102463569499, "sharpe_excess": 0.5618171068851329, "max_drawdown": -0.3171745353429293, "total_return": 0.42685733703415507, "turnover": 4.347193579224736, "n_trades": 319}
rho_0.5: {"cagr": 0.10136317089813196, "ann_vol": 0.1905831983820724, "sharpe": 0.6024722700243974, "sharpe_excess": 0.5601963718722954, "max_drawdown": -0.3169784064590687, "total_return": 0.425317903038531, "turnover": 4.284772015047961, "n_trades": 318}
window_168: {"cagr": 0.0872279458234797, "ann_vol": 0.19614012198305625, "sharpe": 0.5249863301896394, "sharpe_excess": 0.4839372887024957, "max_drawdown": -0.34144696847505085, "total_return": 0.35931368081628, "turnover": 3.081672012912214, "n_trades": 310}
ledoit_wolf_covariance: {"cagr": 0.10042896782380284, "ann_vol": 0.19313287594938097, "sharpe": 0.5927296227585722, "sharpe_excess": 0.5510046791157979, "max_drawdown": -0.32558657757851306, "total_return": 0.42088516848373714, "turnover": 4.144323521622197, "n_trades": 370}
IS: {"cagr": 0.10151578771505076, "ann_vol": 0.1905637737255721, "sharpe": 0.6032422176973106, "sharpe_excess": 0.5609616396855157, "max_drawdown": -0.317080670325778, "total_return": 0.426043015105805, "turnover": 4.311409943093198, "n_trades": 316}
BENCHMARK_EQUAL_WEIGHT IS: {"cagr": 0.09879083332788752, "ann_vol": 0.265696079783663, "sharpe": 0.4884360986917686, "sharpe_excess": 0.45812303571861096, "max_drawdown": -0.4097605816094122, "total_return": 0.4131365499162647, "turnover": 0.7355264013226656, "n_trades": 1188}
OOS: {"cagr": 0.04332401675702102, "ann_vol": 0.11076192290343573, "sharpe": 0.438287092644298, "sharpe_excess": 0.01619071676468545, "max_drawdown": -0.12036623937387603, "total_return": 0.13491999072896932, "turnover": 2.9374782101838326, "n_trades": 219}
BENCHMARK_EQUAL_WEIGHT OOS: {"cagr": 0.15811072382479585, "ann_vol": 0.17065361617035596, "sharpe": 0.9455171443211586, "sharpe_excess": 0.6709185825660389, "max_drawdown": -0.2197736001946442, "total_return": 0.5496668512768355, "turnover": 0.41156547877486377, "n_trades": 972}
FULL: {"cagr": 0.07503050834436609, "ann_vol": 0.15975691220627533, "sharpe": 0.5331618391926711, "sharpe_excess": 0.3740259714713442, "max_drawdown": -0.317080670325778, "total_return": 0.6184447254829819, "turnover": 3.6953117539770126, "n_trades": 535}
BENCHMARK_EQUAL_WEIGHT FULL: {"cagr": 0.12500568891235986, "ann_vol": 0.2279696477546765, "sharpe": 0.6313858801835229, "sharpe_excess": 0.5198113757695271, "max_drawdown": -0.4097605816094122, "total_return": 1.1898908677329545, "turnover": 0.5902559101145874, "n_trades": 2160}
PARAM_COMBOS_TRIED: 6
LOOKAHEAD_CHECK: rolling close windows precede fills, only known opening actions affect fill sizing, split bases match, and sensitivity uses IS data only
BACKTEST_STATUS: 已回测，确有交易，待审
RESULTS_JSON: {"strategy": "787_covariance_matrix_analysis_for_optimal_p", "data_range": {"start": "2019-05-02", "end": "2025-12-31"}, "is": {"cagr": 0.10151578771505076, "ann_vol": 0.1905637737255721, "sharpe": 0.6032422176973106, "sharpe_excess": 0.5609616396855157, "max_drawdown": -0.317080670325778, "total_return": 0.426043015105805, "turnover": 4.311409943093198, "n_trades": 316}, "oos": {"cagr": 0.04332401675702102, "ann_vol": 0.11076192290343573, "sharpe": 0.438287092644298, "sharpe_excess": 0.01619071676468545, "max_drawdown": -0.12036623937387603, "total_return": 0.13491999072896932, "turnover": 2.9374782101838326, "n_trades": 219}, "full": {"cagr": 0.07503050834436609, "ann_vol": 0.15975691220627533, "sharpe": 0.5331618391926711, "sharpe_excess": 0.3740259714713442, "max_drawdown": -0.317080670325778, "total_return": 0.6184447254829819, "turnover": 3.6953117539770126, "n_trades": 535}, "benchmark": {"cagr": 0.12500568891235986, "ann_vol": 0.2279696477546765, "sharpe": 0.6313858801835229, "sharpe_excess": 0.5198113757695271, "max_drawdown": -0.4097605816094122, "total_return": 1.1898908677329545, "turnover": 0.5902559101145874, "n_trades": 2160}}
```
