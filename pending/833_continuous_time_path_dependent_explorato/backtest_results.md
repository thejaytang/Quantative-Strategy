# backtest_results — 833_continuous_time_path_dependent_explorato

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C438；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/833_continuous_time_path_dependent_explorato && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:14:01 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/833_continuous_time_path_dependent_explorato/logs/run_20261128_041401.log
- 日志 sha256：23ea1fa56a7f6a5f7447511bd4eec52c2f265f5169c856a08603fcd3ff09731e
- 全样本 n_trades：644
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:09:38+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, repair=False; split-normalized OHLC + ex-date distributions reinvested at the open in total-return units
ROBUSTNESS (IS only)
moment_lookback_60: {"cagr": 0.02517218208210048, "ann_vol": 0.10824357666911952, "sharpe": 0.2839102591448479, "sharpe_excess": 0.23749159740444892, "max_drawdown": -0.16611877164413247, "total_return": 0.42442755010116606, "turnover": 9.371179962296269, "n_trades": 531}
moment_lookback_90: {"cagr": 0.043516382846470414, "ann_vol": 0.1069726798854327, "sharpe": 0.451852194745777, "sharpe_excess": 0.40479344171911774, "max_drawdown": -0.18946518488322783, "total_return": 0.8333592458169656, "turnover": 8.19103574191553, "n_trades": 536}
drawdown_sensitivity_7: {"cagr": 0.05610012759514693, "ann_vol": 0.11119221364838608, "sharpe": 0.5466785732674969, "sharpe_excess": 0.501327419093823, "max_drawdown": -0.15690591378560936, "total_return": 1.1743390512362275, "turnover": 8.649376680205265, "n_trades": 533}
drawdown_sensitivity_13: {"cagr": 0.050967143255464586, "ann_vol": 0.1054464158532415, "sharpe": 0.5243329240482648, "sharpe_excess": 0.47656558704418256, "max_drawdown": -0.14762678722225742, "total_return": 1.0286955247994918, "turnover": 8.221375778503894, "n_trades": 521}
constant_risk_aversion: {"cagr": 0.06644383703530465, "ann_vol": 0.11948930121755535, "sharpe": 0.5983410533414305, "sharpe_excess": 0.5560974064279948, "max_drawdown": -0.17539690608054337, "total_return": 1.4978250413010747, "turnover": 9.35280715662827, "n_trades": 561}
higher_friction: {"cagr": 0.04413640870191027, "ann_vol": 0.10775966774583094, "sharpe": 0.4548497166694242, "sharpe_excess": 0.4081374045428783, "max_drawdown": -0.1606717111351148, "total_return": 0.8489216113290818, "turnover": 8.373453718090133, "n_trades": 528}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.053678587070957295, "ann_vol": 0.10822093540467033, "sharpe": 0.5374500849544974, "sharpe_excess": 0.49087755144781, "max_drawdown": -0.15111449266874566, "total_return": 1.104459834534842, "turnover": 8.425175345459786, "n_trades": 529}
BENCHMARK SPY IS: {"cagr": 0.1315894813049283, "ann_vol": 0.18358821749410958, "sharpe": 0.7656086562785004, "sharpe_excess": 0.7378093723153616, "max_drawdown": -0.3372273754869104, "total_return": 4.807665503335246, "turnover": 0.07020308191529609, "n_trades": 1}
OOS: {"cagr": -0.010824785208779386, "ann_vol": 0.09582860290295446, "sharpe": -0.06565237072895769, "sharpe_excess": -0.5588078349304194, "max_drawdown": -0.13175388428247004, "total_return": -0.02936121158720162, "turnover": 10.281090609432377, "n_trades": 115}
BENCHMARK SPY OOS: {"cagr": 0.22067161123788237, "ann_vol": 0.15212431059260156, "sharpe": 1.3867759771054513, "sharpe_excess": 1.0758721446479322, "max_drawdown": -0.18753270723339732, "total_return": 0.7262984619505417, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.04299228564507329, "ann_vol": 0.10631896026190193, "sharpe": 0.4492384502824418, "sharpe_excess": 0.3379263923464696, "max_drawdown": -0.15111449266874566, "total_return": 1.0426703440562943, "turnover": 8.724656526970799, "n_trades": 644}
BENCHMARK SPY FULL: {"cagr": 0.14551146383972458, "ann_vol": 0.17887706789200503, "sharpe": 0.8492859670825345, "sharpe_excess": 0.7827105807598335, "max_drawdown": -0.3372273754869104, "total_return": 9.025764025930895, "turnover": 0.05887470807957245, "n_trades": 1}
已回测
RESULTS_JSON: {"strategy": "833_ continuous_time_path_dependent_explorato", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.053678587070957295, "ann_vol": 0.10822093540467033, "sharpe": 0.5374500849544974, "sharpe_excess": 0.49087755144781, "max_drawdown": -0.15111449266874566, "total_return": 1.104459834534842, "turnover": 8.425175345459786, "n_trades": 529}, "oos": {"cagr": -0.010824785208779386, "ann_vol": 0.09582860290295446, "sharpe": -0.06565237072895769, "sharpe_excess": -0.5588078349304194, "max_drawdown": -0.13175388428247004, "total_return": -0.02936121158720162, "turnover": 10.281090609432377, "n_trades": 115}, "full": {"cagr": 0.04299228564507329, "ann_vol": 0.10631896026190193, "sharpe": 0.4492384502824418, "sharpe_excess": 0.3379263923464696, "max_drawdown": -0.15111449266874566, "total_return": 1.0426703440562943, "turnover": 8.724656526970799, "n_trades": 644}, "benchmark": {"cagr": 0.14551146383972458, "ann_vol": 0.17887706789200503, "sharpe": 0.8492859670825345, "sharpe_excess": 0.7827105807598335, "max_drawdown": -0.3372273754869104, "total_return": 9.025764025930895, "turnover": 0.05887470807957245, "n_trades": 1}}
```
