# backtest_results — 1094_emergence_of_statistical_financial_facto

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C554；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1094_emergence_of_statistical_financial_facto && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:48:56 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1094_emergence_of_statistical_financial_facto/logs/run_20261129_144856.log
- 日志 sha256：07a74248af44c818dd754e7c8317e9ebc9b763ca0aa436c6723a6b34347200c8
- 全样本 n_trades：1100
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:45:30+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open and Close via yfinance auto_adjust=False, with explicit ex-date distributions
ROBUSTNESS: IS only; each variant changes one default choice
IS lookback=189: {"cagr": 0.11265558447980295, "ann_vol": 0.12011769488416635, "sharpe": 0.9490351164518385, "sharpe_excess": 0.9283969348342725, "max_drawdown": -0.14668284143365695, "total_return": 1.6092211080387844, "turnover": 1.5732917893160654, "n_trades": 602}
IS lookback=315: {"cagr": 0.11421929014445098, "ann_vol": 0.1199459054171035, "sharpe": 0.9619356804773858, "sharpe_excess": 0.941262922946303, "max_drawdown": -0.14518434524541057, "total_return": 1.642350900148621, "turnover": 1.0174699690893418, "n_trades": 569}
IS modes=2: {"cagr": 0.114275804599687, "ann_vol": 0.11962408957919528, "sharpe": 0.9646222711932534, "sharpe_excess": 0.9439103003902766, "max_drawdown": -0.14154978064939916, "total_return": 1.6435552237111617, "turnover": 1.185283154649073, "n_trades": 609}
IS modes=4: {"cagr": 0.11358250044940865, "ann_vol": 0.11964493398315884, "sharpe": 0.959271353238307, "sharpe_excess": 0.9385404137267654, "max_drawdown": -0.1473946178160418, "total_return": 1.6288145660085962, "turnover": 1.1463808778617102, "n_trades": 577}
IS costs=2x: {"cagr": 0.11133714922547644, "ann_vol": 0.11977280725102633, "sharpe": 0.9415154900438928, "sharpe_excess": 0.9208359483852067, "max_drawdown": -0.14575826351175358, "total_return": 1.5815751748256086, "turnover": 1.124944259237898, "n_trades": 585}
IS: {"cagr": 0.11258837858047399, "ann_vol": 0.11976167143860422, "sharpe": 0.9509911821505951, "sharpe_excess": 0.930294576057289, "max_drawdown": -0.14554187437101995, "total_return": 1.6078055467015173, "turnover": 1.12511061743583, "n_trades": 585}
BENCHMARK SPY IS: {"cagr": 0.11522630099819642, "ann_vol": 0.14912445693842935, "sharpe": 0.8061821913965729, "sharpe_excess": 0.7896948093310677, "max_drawdown": -0.1933878002684809, "total_return": 1.6638835379264476, "turnover": 0.11119622427042923, "n_trades": 1}
OOS: {"cagr": 0.1209177342859884, "ann_vol": 0.16311924087273783, "sharpe": 0.7817993941793011, "sharpe_excess": 0.6266629068747838, "max_drawdown": -0.31901955858015296, "total_return": 1.219367884432268, "turnover": 1.4107555501397986, "n_trades": 515}
BENCHMARK SPY OOS: {"cagr": 0.1723314403457914, "ann_vol": 0.1977454090586149, "sharpe": 0.903402309410917, "sharpe_excess": 0.7754211692343711, "max_drawdown": -0.3369981365621445, "total_return": 2.0356860020560807, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.11622379411406314, "ann_vol": 0.14036447245150244, "sharpe": 0.853888259620756, "sharpe_excess": 0.76522647653852, "max_drawdown": -0.31901955858015296, "total_return": 4.7876798791936945, "turnover": 1.250044782833192, "n_trades": 1100}
BENCHMARK SPY FULL: {"cagr": 0.1398522212177824, "ann_vol": 0.17207543585122337, "sharpe": 0.8471512758682164, "sharpe_excess": 0.7748575933552727, "max_drawdown": -0.3369981365621446, "total_return": 7.086713967190942, "turnover": 0.06256169278038066, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
已回测
RESULTS_JSON: {"strategy": "1094_ emergence_of_statistical_financial_facto", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.11258837858047399, "ann_vol": 0.11976167143860422, "sharpe": 0.9509911821505951, "sharpe_excess": 0.930294576057289, "max_drawdown": -0.14554187437101995, "total_return": 1.6078055467015173, "turnover": 1.12511061743583, "n_trades": 585}, "oos": {"cagr": 0.1209177342859884, "ann_vol": 0.16311924087273783, "sharpe": 0.7817993941793011, "sharpe_excess": 0.6266629068747838, "max_drawdown": -0.31901955858015296, "total_return": 1.219367884432268, "turnover": 1.4107555501397986, "n_trades": 515}, "full": {"cagr": 0.11622379411406314, "ann_vol": 0.14036447245150244, "sharpe": 0.853888259620756, "sharpe_excess": 0.76522647653852, "max_drawdown": -0.31901955858015296, "total_return": 4.7876798791936945, "turnover": 1.250044782833192, "n_trades": 1100}, "benchmark": {"cagr": 0.1398522212177824, "ann_vol": 0.17207543585122337, "sharpe": 0.8471512758682164, "sharpe_excess": 0.7748575933552727, "max_drawdown": -0.3369981365621446, "total_return": 7.086713967190942, "turnover": 0.06256169278038066, "n_trades": 1}}
```
