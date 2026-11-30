# backtest_results — 762_portfolio_selection_via_topological_data

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C308；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/762_portfolio_selection_via_topological_data && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:49:27 CET；耗时：73s；退出码：0
- 日志路径：/workspace/investment-system/strategies/762_portfolio_selection_via_topological_data/logs/run_20261127_194927.log
- 日志 sha256：036b7923b92c730bf35b769c0e8220d0d0c70a8fdae64623f9870896880fdd93
- 全样本 n_trades：1153
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:43:16+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; Adj Close signals; split-adjusted Open/Close fills and marks; ex-date cash inferred from adjustment factors
ROBUSTNESS (IS only; comparisons do not change the default)
  lookback=105 {"cagr": 0.16659329136941547, "ann_vol": 0.14252691174721152, "sharpe": 1.1526744541118357, "sharpe_excess": 1.0634984247526982, "max_drawdown": -0.18153384907877002, "total_return": 0.6929398905976578, "turnover": 11.692082256100548, "n_trades": 634}
  lookback=147 {"cagr": 0.12978494824175546, "ann_vol": 0.14208345729613317, "sharpe": 0.930020564134426, "sharpe_excess": 0.8403246018515722, "max_drawdown": -0.1547514484671284, "total_return": 0.5172911695451137, "turnover": 11.486004388582995, "n_trades": 601}
  clusters=10 {"cagr": 0.14968759385882358, "ann_vol": 0.14730609735856573, "sharpe": 1.0208650952948972, "sharpe_excess": 0.9344580416022116, "max_drawdown": -0.18901465445728538, "total_return": 0.6105756803415867, "turnover": 11.847182878388555, "n_trades": 598}
  clusters=12 {"cagr": 0.13161111200572995, "ann_vol": 0.14452604684738077, "sharpe": 0.9279950767136512, "sharpe_excess": 0.8397512773238961, "max_drawdown": -0.19876034365016693, "total_return": 0.5256869974727716, "turnover": 11.339724842073919, "n_trades": 625}
  costs_and_slippage=2x {"cagr": 0.13166853020052138, "ann_vol": 0.14465236707190413, "sharpe": 0.9276650776448094, "sharpe_excess": 0.8395597185071488, "max_drawdown": -0.19203736608872957, "total_return": 0.5259515104680998, "turnover": 11.436079294500267, "n_trades": 614}
PARAM_COMBOS_TRIED: 6
STRATEGY IS {"cagr": 0.14465747116007543, "ann_vol": 0.14471981941361325, "sharpe": 1.0061957000408925, "sharpe_excess": 0.9181292422413992, "max_drawdown": -0.18865230825642854, "total_return": 0.5866268025069794, "turnover": 11.447901472133026, "n_trades": 614}
BENCHMARK SPY IS {"cagr": 0.21184201814236814, "ann_vol": 0.1903783345465113, "sharpe": 1.1047632071544826, "sharpe_excess": 1.037996764388874, "max_drawdown": -0.2449639566009063, "total_return": 0.9280007101744903, "turnover": 0.29239053629297534, "n_trades": 1}
STRATEGY OOS {"cagr": 0.09674148894701085, "ann_vol": 0.12049029863572296, "sharpe": 0.8267376135960202, "sharpe_excess": 0.43862680197688547, "max_drawdown": -0.16054798174116003, "total_return": 0.23907959401017087, "turnover": 12.233982697855948, "n_trades": 539}
BENCHMARK SPY OOS {"cagr": 0.21227645915268067, "ann_vol": 0.15822830798375748, "sharpe": 1.2955162296381513, "sharpe_excess": 0.9991692231753969, "max_drawdown": -0.187552341614579, "total_return": 0.5634187263242836, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL {"cagr": 0.12502525646120355, "ann_vol": 0.13540424243032254, "sharpe": 0.9379724603964836, "sharpe_excess": 0.7420788754192309, "max_drawdown": -0.18865230825642854, "total_return": 0.9659568942960071, "turnover": 11.765921885029229, "n_trades": 1153}
BENCHMARK SPY FULL {"cagr": 0.21201775871691209, "ann_vol": 0.17801469844950887, "sharpe": 1.1693661946838387, "sharpe_excess": 1.020300469384057, "max_drawdown": -0.2449639566009063, "total_return": 2.014272414653314, "turnover": 0.17409975916199985, "n_trades": 1}
RUN_STATUS: 已回测（待审查）
RESULTS_JSON: {"strategy": "762_portfolio_selection_via_topological_data", "data_range": "2020-04-01 / 2025-12-31", "is": {"cagr": 0.14465747116007543, "ann_vol": 0.14471981941361325, "sharpe": 1.0061957000408925, "sharpe_excess": 0.9181292422413992, "max_drawdown": -0.18865230825642854, "total_return": 0.5866268025069794, "turnover": 11.447901472133026, "n_trades": 614}, "oos": {"cagr": 0.09674148894701085, "ann_vol": 0.12049029863572296, "sharpe": 0.8267376135960202, "sharpe_excess": 0.43862680197688547, "max_drawdown": -0.16054798174116003, "total_return": 0.23907959401017087, "turnover": 12.233982697855948, "n_trades": 539}, "full": {"cagr": 0.12502525646120355, "ann_vol": 0.13540424243032254, "sharpe": 0.9379724603964836, "sharpe_excess": 0.7420788754192309, "max_drawdown": -0.18865230825642854, "total_return": 0.9659568942960071, "turnover": 11.765921885029229, "n_trades": 1153}, "benchmark": {"name": "SPY", "is": {"cagr": 0.21184201814236814, "ann_vol": 0.1903783345465113, "sharpe": 1.1047632071544826, "sharpe_excess": 1.037996764388874, "max_drawdown": -0.2449639566009063, "total_return": 0.9280007101744903, "turnover": 0.29239053629297534, "n_trades": 1}, "oos": {"cagr": 0.21227645915268067, "ann_vol": 0.15822830798375748, "sharpe": 1.2955162296381513, "sharpe_excess": 0.9991692231753969, "max_drawdown": -0.187552341614579, "total_return": 0.5634187263242836, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.21201775871691209, "ann_vol": 0.17801469844950887, "sharpe": 1.1693661946838387, "sharpe_excess": 1.020300469384057, "max_drawdown": -0.2449639566009063, "total_return": 2.014272414653314, "turnover": 0.17409975916199985, "n_trades": 1}}}
```
