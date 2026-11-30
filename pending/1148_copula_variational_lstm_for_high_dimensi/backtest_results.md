# backtest_results — 1148_copula_variational_lstm_for_high_dimensi

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C609；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1148_copula_variational_lstm_for_high_dimensi && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:52:27 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1148_copula_variational_lstm_for_high_dimensi/logs/run_20261129_155227.log
- 日志 sha256：f962dd8b71feceec9a6362924aa4da022ddbe7b928ff2c7af5a619c2e2758dc6
- 全样本 n_trades：652
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:47:54+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; explicit ex-date cash distributions
ROBUSTNESS (IS only)
  default: {"cagr": 0.03128163796911121, "ann_vol": 0.09826074162787514, "sharpe": 0.3627202566280616, "sharpe_excess": 0.30081864727796015, "max_drawdown": -0.20552355219306617, "total_return": 0.24032308621371623, "turnover": 8.24546301599438, "n_trades": 345}
  risk_window=84: {"cagr": 0.028719589613217078, "ann_vol": 0.09640637807663209, "sharpe": 0.3420242184757402, "sharpe_excess": 0.2789528936514524, "max_drawdown": -0.18878334574472977, "total_return": 0.21893760382691818, "turnover": 8.470693597134444, "n_trades": 344}
  risk_window=168: {"cagr": 0.036276484412972376, "ann_vol": 0.0974828000097731, "sharpe": 0.4143855114197268, "sharpe_excess": 0.3519725238672284, "max_drawdown": -0.20555294517833933, "total_return": 0.2829409840124719, "turnover": 8.177659177341278, "n_trades": 342}
  ridge_penalty=0.15: {"cagr": 0.02888942851524634, "ann_vol": 0.1006869590660804, "sharpe": 0.3333154801356431, "sharpe_excess": 0.2728978140691517, "max_drawdown": -0.20625019159229518, "total_return": 0.2203454066309083, "turnover": 8.73032286710093, "n_trades": 342}
  ridge_penalty=0.4: {"cagr": 0.03386706350183033, "ann_vol": 0.09580515813213049, "sharpe": 0.3956689331494406, "sharpe_excess": 0.33220240944791457, "max_drawdown": -0.1924233407309739, "total_return": 0.2622288449916552, "turnover": 7.923659511957766, "n_trades": 339}
  execution_cost_x2: {"cagr": 0.02704791925973926, "ann_vol": 0.09828790100238613, "sharpe": 0.32078880579114644, "sharpe_excess": 0.258915293884287, "max_drawdown": -0.20808267802819025, "total_return": 0.20515514655880573, "turnover": 8.241102922894038, "n_trades": 345}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: signal lag; close-time data; split-normalized return ratios; matured IS training labels; exact IS prefix replay.
IS: {"cagr": 0.03128163796911121, "ann_vol": 0.09826074162787514, "sharpe": 0.3627202566280616, "sharpe_excess": 0.30081864727796015, "max_drawdown": -0.20552355219306617, "total_return": 0.24032308621371623, "turnover": 8.24546301599438, "n_trades": 345}
OOS: {"cagr": 0.050483916394201245, "ann_vol": 0.14750288697619582, "sharpe": 0.4085250414501314, "sharpe_excess": 0.23128109016797657, "max_drawdown": -0.31770864289741085, "total_return": 0.3427554702812079, "turnover": 9.221996339119544, "n_trades": 307}
FULL: {"cagr": 0.04009299673946232, "ann_vol": 0.12341707010178495, "sharpe": 0.3807722964332697, "sharpe_excess": 0.2565432592768592, "max_drawdown": -0.33565099596655, "total_return": 0.6654506089295507, "turnover": 8.695803153998279, "n_trades": 652}
BENCHMARK (monthly equal-weight): {"cagr": 0.0721867020514817, "ann_vol": 0.10703149571908672, "sharpe": 0.704919943769062, "sharpe_excess": 0.5618252271203797, "max_drawdown": -0.22403229924776558, "total_return": 1.4705559324636384, "turnover": 0.3455415447699853, "n_trades": 780}
RESULTS_JSON: {"strategy": "1148_copula_variational_lstm_for_high_dimensi", "data_range": ["2013-01-02", "2025-12-31"], "is": {"cagr": 0.03128163796911121, "ann_vol": 0.09826074162787514, "sharpe": 0.3627202566280616, "sharpe_excess": 0.30081864727796015, "max_drawdown": -0.20552355219306617, "total_return": 0.24032308621371623, "turnover": 8.24546301599438, "n_trades": 345}, "oos": {"cagr": 0.050483916394201245, "ann_vol": 0.14750288697619582, "sharpe": 0.4085250414501314, "sharpe_excess": 0.23128109016797657, "max_drawdown": -0.31770864289741085, "total_return": 0.3427554702812079, "turnover": 9.221996339119544, "n_trades": 307}, "full": {"cagr": 0.04009299673946232, "ann_vol": 0.12341707010178495, "sharpe": 0.3807722964332697, "sharpe_excess": 0.2565432592768592, "max_drawdown": -0.33565099596655, "total_return": 0.6654506089295507, "turnover": 8.695803153998279, "n_trades": 652}, "benchmark": {"cagr": 0.0721867020514817, "ann_vol": 0.10703149571908672, "sharpe": 0.704919943769062, "sharpe_excess": 0.5618252271203797, "max_drawdown": -0.22403229924776558, "total_return": 1.4705559324636384, "turnover": 0.3455415447699853, "n_trades": 780}}
```
