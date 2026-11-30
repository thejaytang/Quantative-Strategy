# backtest_results — 696_estimating_covariance_for_global_minimum

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C265；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/696_estimating_covariance_for_global_minimum && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:16:17 CET；耗时：46s；退出码：0
- 日志路径：/workspace/investment-system/strategies/696_estimating_covariance_for_global_minimum/logs/run_20261127_191617.log
- 日志 sha256：1de7db54edff88fac7f846b895838db5343315ccc4d7bd55844f5f0b4e6ae6c8
- 全样本 n_trades：1645
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/696_estimating_covariance_for_global_minimum/strategy.py:97: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
DATA_FETCHED_AT: 2026-11-27T18:12:34+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-normalized OHLC; total return with ex-date distributions applied to the previous close
ROBUSTNESS (IS only)
components_2: {"cagr": 0.0829410165435025, "ann_vol": 0.056346684598199206, "sharpe": 1.4425160342398642, "sharpe_excess": 1.3352911137743686, "max_drawdown": -0.07268368198989039, "total_return": 0.7456572627758142, "turnover": 1.8617401716993995, "n_trades": 920}
components_4: {"cagr": 0.07912858457114513, "ann_vol": 0.05509644581581714, "sharpe": 1.4099559485340742, "sharpe_excess": 1.30058464309532, "max_drawdown": -0.073529730845879, "total_return": 0.7031382003725075, "turnover": 1.9368908357361896, "n_trades": 930}
slow_sessions_210: {"cagr": 0.08086789310478815, "ann_vol": 0.05525121492175091, "sharpe": 1.4353166079486759, "sharpe_excess": 1.3261084285446345, "max_drawdown": -0.0758349460795672, "total_return": 0.7224248333665004, "turnover": 1.874063138296295, "n_trades": 933}
slow_sessions_294: {"cagr": 0.08022100274823818, "ann_vol": 0.055520047782717824, "sharpe": 1.417850032409061, "sharpe_excess": 1.3091307758384134, "max_drawdown": -0.0794072507922362, "total_return": 0.7152299286589046, "turnover": 1.8210543472456477, "n_trades": 942}
slow_pca_without_learning: {"cagr": 0.08502878753217957, "ann_vol": 0.05574081348326641, "sharpe": 1.4921457220323564, "sharpe_excess": 1.3833213256987489, "max_drawdown": -0.08130182083183757, "total_return": 0.7693247236193994, "turnover": 1.3820984264549707, "n_trades": 688}
friction_2x: {"cagr": 0.07840472847180502, "ann_vol": 0.05540037034155604, "sharpe": 1.390408180292819, "sharpe_excess": 1.2814514622734239, "max_drawdown": -0.07750872517259355, "total_return": 0.695166304777076, "turnover": 1.826107138256034, "n_trades": 937}
LOOKAHEAD_CHECK: {"signal_to_fill_sessions": 1, "signal_data": "close and ex-date actions", "size_price": "fill-session open", "IS_prefix_matches": true, "last_training_label_before_oos": "2019-12-02", "oos_coefficients_frozen": true}
IS: {"cagr": 0.08037614925266823, "ann_vol": 0.05538843766648379, "sharpe": 1.4236804074816936, "sharpe_excess": 1.3147078821566949, "max_drawdown": -0.07620269757916531, "total_return": 0.7169531615310951, "turnover": 1.826439306259177, "n_trades": 937}
BENCHMARK IS (monthly equal weight): {"cagr": 0.10313861908008115, "ann_vol": 0.08751355063079962, "sharpe": 1.165660816383629, "sharpe_excess": 1.0961126508134431, "max_drawdown": -0.12850578484088304, "total_return": 0.9864255267486721, "turnover": 0.4363329783695433, "n_trades": 1008}
OOS: {"cagr": 0.04500994756001764, "ann_vol": 0.08824132375722009, "sharpe": 0.543148711000074, "sharpe_excess": 0.2467338266817238, "max_drawdown": -0.17168297782971498, "total_return": 0.30142471057836007, "turnover": 1.8980653807819414, "n_trades": 708}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.10807856915941993, "ann_vol": 0.14823465609331513, "sharpe": 0.7667908267474826, "sharpe_excess": 0.5901864943192632, "max_drawdown": -0.27058801252876474, "total_return": 0.8480591342227712, "turnover": 0.36524388164101707, "n_trades": 864}
FULL: {"cagr": 0.06392029017525847, "ann_vol": 0.07240973476080197, "sharpe": 0.8920478515112652, "sharpe_excess": 0.6802024063904482, "max_drawdown": -0.17168297782971542, "total_return": 1.2344852713222192, "turnover": 1.859470535733284, "n_trades": 1645}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.10541399452027522, "ann_vol": 0.11939655932031476, "sharpe": 0.8994014124119845, "sharpe_excess": 0.7707790510111322, "max_drawdown": -0.27058801252876474, "total_return": 2.6710318391611483, "turnover": 0.4035493826916786, "n_trades": 1872}
PARAM_COMBOS_TRIED: 7
已回测
RESULTS_JSON: {"strategy": "696_ estimating_covariance_for_global_minimum", "data_range": {"warmup_start": "2008-01-02", "start": "2013-01-02", "is_end": "2019-12-31", "oos_start": "2020-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08037614925266823, "ann_vol": 0.05538843766648379, "sharpe": 1.4236804074816936, "sharpe_excess": 1.3147078821566949, "max_drawdown": -0.07620269757916531, "total_return": 0.7169531615310951, "turnover": 1.826439306259177, "n_trades": 937}, "oos": {"cagr": 0.04500994756001764, "ann_vol": 0.08824132375722009, "sharpe": 0.543148711000074, "sharpe_excess": 0.2467338266817238, "max_drawdown": -0.17168297782971498, "total_return": 0.30142471057836007, "turnover": 1.8980653807819414, "n_trades": 708}, "full": {"cagr": 0.06392029017525847, "ann_vol": 0.07240973476080197, "sharpe": 0.8920478515112652, "sharpe_excess": 0.6802024063904482, "max_drawdown": -0.17168297782971542, "total_return": 1.2344852713222192, "turnover": 1.859470535733284, "n_trades": 1645}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.10541399452027522, "ann_vol": 0.11939655932031476, "sharpe": 0.8994014124119845, "sharpe_excess": 0.7707790510111322, "max_drawdown": -0.27058801252876474, "total_return": 2.6710318391611483, "turnover": 0.4035493826916786, "n_trades": 1872, "is": {"cagr": 0.10313861908008115, "ann_vol": 0.08751355063079962, "sharpe": 1.165660816383629, "sharpe_excess": 1.0961126508134431, "max_drawdown": -0.12850578484088304, "total_return": 0.9864255267486721, "turnover": 0.4363329783695433, "n_trades": 1008}, "oos": {"cagr": 0.10807856915941993, "ann_vol": 0.14823465609331513, "sharpe": 0.7667908267474826, "sharpe_excess": 0.5901864943192632, "max_drawdown": -0.27058801252876474, "total_return": 0.8480591342227712, "turnover": 0.36524388164101707, "n_trades": 864}, "full": {"cagr": 0.10541399452027522, "ann_vol": 0.11939655932031476, "sharpe": 0.8994014124119845, "sharpe_excess": 0.7707790510111322, "max_drawdown": -0.27058801252876474, "total_return": 2.6710318391611483, "turnover": 0.4035493826916786, "n_trades": 1872}}}
```
