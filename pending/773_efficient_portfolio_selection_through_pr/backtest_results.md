# backtest_results — 773_efficient_portfolio_selection_through_pr

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C314；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/773_efficient_portfolio_selection_through_pr && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:47:28 CET；耗时：14s；退出码：0
- 日志路径：/workspace/investment-system/strategies/773_efficient_portfolio_selection_through_pr/logs/run_20261127_194728.log
- 日志 sha256：4291762b85a464c602fd9ba451ff3a63b71e88f28626226860bbe4efe3ba9e75
- 全样本 n_trades：615
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:43:02+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC with forward ex-date reinvestment at open
ROBUSTNESS (IS only)
  momentum_105 {"cagr": 0.126335195629391, "ann_vol": 0.12027996929679197, "sharpe": 1.0495626423315523, "sharpe_excess": 1.005368071282832, "max_drawdown": -0.15369729368580642, "total_return": 1.5853605610267802, "turnover": 5.08557317075904, "n_trades": 346}
  momentum_147 {"cagr": 0.11207557104455712, "ann_vol": 0.12040457481013188, "sharpe": 0.9427560513613827, "sharpe_excess": 0.8986625658517143, "max_drawdown": -0.16890512989057904, "total_return": 1.3352969665590524, "turnover": 4.671217783427745, "n_trades": 341}
  select_2 {"cagr": 0.12532168548987332, "ann_vol": 0.12425802037126037, "sharpe": 1.0126464264075112, "sharpe_excess": 0.9697109495034238, "max_drawdown": -0.1793769567689707, "total_return": 1.5668446691502815, "turnover": 6.46705545278572, "n_trades": 242}
  select_4 {"cagr": 0.12801526518863038, "ann_vol": 0.11966144795085579, "sharpe": 1.0668210458962033, "sharpe_excess": 1.0223712735267962, "max_drawdown": -0.1459456967594368, "total_return": 1.6163113108058815, "turnover": 4.161962374315329, "n_trades": 446}
  all_pairs {"cagr": 0.10566256671469754, "ann_vol": 0.12016029768200825, "sharpe": 0.8962780010427636, "sharpe_excess": 0.8521460789870364, "max_drawdown": -0.15369729368580642, "total_return": 1.2299156150842467, "turnover": 4.329115396968339, "n_trades": 337}
PARAM_COMBOS_TRIED: 6
LOOKAHEAD_CHECK: month-end close then later open; open-only sizing; price and ex-date history available by signal close; split-normalized quotes and causal distribution factors; variants ended at the IS cut.
已回测 | 待审查
IS: {"cagr": 0.11661648750746023, "ann_vol": 0.1208797435343328, "sharpe": 0.9732485989440401, "sharpe_excess": 0.9292072253123743, "max_drawdown": -0.1558988991502146, "total_return": 1.4125254746638345, "turnover": 5.172856308418164, "n_trades": 347}
OOS: {"cagr": 0.11640328338362815, "ann_vol": 0.18779807945574298, "sharpe": 0.6805403441261949, "sharpe_excess": 0.5411251035614878, "max_drawdown": -0.30266456406816644, "total_return": 0.9327138791506346, "turnover": 5.947944197636241, "n_trades": 268}
FULL: {"cagr": 0.11652514393782676, "ann_vol": 0.1531463736415883, "sharpe": 0.796609627550391, "sharpe_excess": 0.7035239524430001, "max_drawdown": -0.30266456406816655, "total_return": 3.6627214686872414, "turnover": 5.504911006412727, "n_trades": 615}
BENCHMARK SPY: {"cagr": 0.14741886027829576, "ann_vol": 0.16667154402656997, "sharpe": 0.9088179667310716, "sharpe_excess": 0.8232848277036157, "max_drawdown": -0.3372273754868015, "total_return": 5.826716097982642, "turnover": 0.0715193897011363, "n_trades": 1}
RESULTS_JSON: {"strategy": "773_ efficient_portfolio_selection_through_pr", "data_range": {"start": "2012-01-03", "end": "2025-12-31", "warmup_start": "2010-01-04", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.11661648750746023, "ann_vol": 0.1208797435343328, "sharpe": 0.9732485989440401, "sharpe_excess": 0.9292072253123743, "max_drawdown": -0.1558988991502146, "total_return": 1.4125254746638345, "turnover": 5.172856308418164, "n_trades": 347}, "oos": {"cagr": 0.11640328338362815, "ann_vol": 0.18779807945574298, "sharpe": 0.6805403441261949, "sharpe_excess": 0.5411251035614878, "max_drawdown": -0.30266456406816644, "total_return": 0.9327138791506346, "turnover": 5.947944197636241, "n_trades": 268}, "full": {"cagr": 0.11652514393782676, "ann_vol": 0.1531463736415883, "sharpe": 0.796609627550391, "sharpe_excess": 0.7035239524430001, "max_drawdown": -0.30266456406816655, "total_return": 3.6627214686872414, "turnover": 5.504911006412727, "n_trades": 615}, "benchmark": {"cagr": 0.14741886027829576, "ann_vol": 0.16667154402656997, "sharpe": 0.9088179667310716, "sharpe_excess": 0.8232848277036157, "max_drawdown": -0.3372273754868015, "total_return": 5.826716097982642, "turnover": 0.0715193897011363, "n_trades": 1}}
```
