# backtest_results — 842_machine_learning_based_stress_testing_fr

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C468；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/842_machine_learning_based_stress_testing_fr && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:14:10 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/842_machine_learning_based_stress_testing_fr/logs/run_20261128_041410.log
- 日志 sha256：1801ad5cbdad54f0d5a69df6abd586a1fc3ca6f9163703af1975fd053e11c497
- 全样本 n_trades：396
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:10:53+00:00
PRICE_ADJUSTMENT: Yahoo Finance yfinance auto_adjust=False; split-normalized OHLC, prior-position cash distributions, and vendor Adj Close signal ratios.
ROBUSTNESS (IS ONLY)
  official: {"cagr": 0.19850643629228393, "ann_vol": 0.10759128697487141, "sharpe": 1.7372936383161508, "sharpe_excess": 1.0341210547170177, "max_drawdown": -0.16535194721976865, "total_return": 0.5804668148536889, "turnover": 0.9764683452678248, "n_trades": 261}
  lookback_sessions=210: {"cagr": 0.1968835570129055, "ann_vol": 0.10760294132841708, "sharpe": 1.7245162125602327, "sharpe_excess": 1.0217729523590435, "max_drawdown": -0.16487250004970766, "total_return": 0.5750627472799028, "turnover": 1.095275765264762, "n_trades": 261}
  lookback_sessions=294: {"cagr": 0.20136747330962845, "ann_vol": 0.10750749917264657, "sharpe": 1.7607596982483242, "sharpe_excess": 1.0550594574953607, "max_drawdown": -0.16330723777352263, "total_return": 0.5900211163021629, "turnover": 1.0143753067457075, "n_trades": 261}
  n_components=4: {"cagr": 0.2020325156107643, "ann_vol": 0.1075535764328669, "sharpe": 1.765199191499241, "sharpe_excess": 1.0602818419969837, "max_drawdown": -0.16287545696356787, "total_return": 0.5922469812591371, "turnover": 1.0190799846035028, "n_trades": 261}
  n_components=6: {"cagr": 0.19973298004311735, "ann_vol": 0.10759263388592692, "sharpe": 1.7467895513495209, "sharpe_excess": 1.0429022898138218, "max_drawdown": -0.16514925125880198, "total_return": 0.5845585393902459, "turnover": 1.073617317556705, "n_trades": 261}
  higher_friction: {"cagr": 0.19616942805615856, "ann_vol": 0.10761814521878312, "sharpe": 1.7187374275110519, "sharpe_excess": 1.016926264092069, "max_drawdown": -0.16580569666933476, "total_return": 0.5726882945549938, "turnover": 0.9755464729440149, "n_trades": 261}
IS: {"cagr": 0.19850643629228393, "ann_vol": 0.10759128697487141, "sharpe": 1.7372936383161508, "sharpe_excess": 1.0341210547170177, "max_drawdown": -0.16535194721976865, "total_return": 0.5804668148536889, "turnover": 0.9764683452678248, "n_trades": 261}
BENCHMARK_IS (equal_sector_monthly): {"cagr": 0.20144121995046382, "ann_vol": 0.11573192353851258, "sharpe": 1.64412032696209, "sharpe_excess": 0.9945521874597036, "max_drawdown": -0.1778021890405691, "total_return": 0.5902678500307377, "turnover": 0.735780614053516, "n_trades": 261}
OOS: {"cagr": 0.02588595129038529, "ann_vol": 0.11972639314692328, "sharpe": 0.27319371709437923, "sharpe_excess": -0.5782026056790817, "max_drawdown": -0.1303036007823376, "total_return": 0.03162415250582362, "turnover": 0.8015150316316003, "n_trades": 135}
BENCHMARK_OOS (equal_sector_monthly): {"cagr": 0.00966803555763951, "ann_vol": 0.12112837676088575, "sharpe": 0.13984693095037387, "sharpe_excess": -0.686536613660497, "max_drawdown": -0.13473394349677026, "total_return": 0.01179051794382091, "turnover": 0.43812541041829434, "n_trades": 135}
FULL: {"cagr": 0.13939718569537551, "ann_vol": 0.11171155265197646, "sharpe": 1.2242870742881047, "sharpe_excess": 0.4308853855008132, "max_drawdown": -0.16535194721976865, "total_return": 0.6304477384370155, "turnover": 0.9195714519560442, "n_trades": 396}
BENCHMARK_FULL (equal_sector_monthly): {"cagr": 0.1353800345326912, "ann_vol": 0.1175612193086496, "sharpe": 1.1390295828558556, "sharpe_excess": 0.3908614168243806, "max_drawdown": -0.1778021890405691, "total_return": 0.609017931652007, "turnover": 0.6389796103289259, "n_trades": 396}
LOOK_AHEAD_CHECK: prior-session-close fit, open-only sizing, prior-date BIL/FX, split-normalized prices, ex-date cash after open, IS prefix equality.
MIN_CASH_FRACTION: 0
SKIPPED_MONTHLY_REBALANCES: 2
PARAM_COMBOS_TRIED: 6
已回测
RESULTS_JSON: {"strategy": "842_machine_learning_based_stress_testing_fr", "data_range": {"start": "2023-01-02", "end": "2026-10-30"}, "is": {"cagr": 0.19850643629228393, "ann_vol": 0.10759128697487141, "sharpe": 1.7372936383161508, "sharpe_excess": 1.0341210547170177, "max_drawdown": -0.16535194721976865, "total_return": 0.5804668148536889, "turnover": 0.9764683452678248, "n_trades": 261}, "oos": {"cagr": 0.02588595129038529, "ann_vol": 0.11972639314692328, "sharpe": 0.27319371709437923, "sharpe_excess": -0.5782026056790817, "max_drawdown": -0.1303036007823376, "total_return": 0.03162415250582362, "turnover": 0.8015150316316003, "n_trades": 135}, "full": {"cagr": 0.13939718569537551, "ann_vol": 0.11171155265197646, "sharpe": 1.2242870742881047, "sharpe_excess": 0.4308853855008132, "max_drawdown": -0.16535194721976865, "total_return": 0.6304477384370155, "turnover": 0.9195714519560442, "n_trades": 396}, "benchmark": {"cagr": 0.1353800345326912, "ann_vol": 0.1175612193086496, "sharpe": 1.1390295828558556, "sharpe_excess": 0.3908614168243806, "max_drawdown": -0.1778021890405691, "total_return": 0.609017931652007, "turnover": 0.6389796103289259, "n_trades": 396}}
```
