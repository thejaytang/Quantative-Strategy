# backtest_results — 1123_dynamic_investment_strategies_through_ma

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C583；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1123_dynamic_investment_strategies_through_ma && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:28:52 CET；耗时：8s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1123_dynamic_investment_strategies_through_ma/logs/run_20261129_152852.log
- 日志 sha256：75638e845a0d5c5e196bf660823e2be1308944661a891346143ddfba6e4fa477
- 全样本 n_trades：3840
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/1123_dynamic_investment_strategies_through_ma/strategy.py:54: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  raw = pd.read_csv(snapshot, header=[0, 1], index_col=0,
DATA_FETCHED_AT: 2026-11-29T14:26:44+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False; split-adjusted Open/Close, explicit ex-date cash distributions
ROBUSTNESS (IS only):
  default: {"cagr": 0.02758933427715382, "ann_vol": 0.06108725736948122, "sharpe": 0.4760856961519788, "sharpe_excess": 0.4094751953002941, "max_drawdown": -0.08012747640702711, "total_return": 0.163980744910039, "turnover": 23.718235175646093, "n_trades": 1902}
  volatility_sessions=16: {"cagr": 0.03174960962963258, "ann_vol": 0.06049011131401487, "sharpe": 0.5469903058230119, "sharpe_excess": 0.4796079668778575, "max_drawdown": -0.09508713878762909, "total_return": 0.19051822786532435, "turnover": 25.115993155776415, "n_trades": 2304}
  volatility_sessions=28: {"cagr": 0.04905182228591398, "ann_vol": 0.06159372208716783, "sharpe": 0.8083138437818064, "sharpe_excess": 0.7417314012603757, "max_drawdown": -0.09283655862188878, "total_return": 0.30627235180894474, "turnover": 18.730823667996976, "n_trades": 1704}
  states=8: {"cagr": 0.04823381647572211, "ann_vol": 0.06252523539368207, "sharpe": 0.7847243144813056, "sharpe_excess": 0.7197706507349824, "max_drawdown": -0.08017695878093145, "total_return": 0.30059948480498555, "turnover": 22.16188332945105, "n_trades": 1644}
  states=12: {"cagr": 0.04020200019714437, "ann_vol": 0.06154292003657915, "sharpe": 0.6712552392092531, "sharpe_excess": 0.6049499021947835, "max_drawdown": -0.07045111349257993, "total_return": 0.245964909632572, "turnover": 19.698169147071905, "n_trades": 1962}
  frictions_x2: {"cagr": 0.010693677707479754, "ann_vol": 0.06139687997229541, "sharpe": 0.20395108006506035, "sharpe_excess": 0.1379079877173515, "max_drawdown": -0.09481461475883712, "total_return": 0.061143579044077745, "turnover": 23.69662530141457, "n_trades": 1902}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: IS targets and results match the full-run IS prefix; close signals are lagged, dividends are recognized at ex-date close, and split-adjusted opening prices determine fills
BENCHMARK_METHOD: same-universe monthly equal weight
IS: {"cagr": 0.02758933427715382, "ann_vol": 0.06108725736948122, "sharpe": 0.4760856961519788, "sharpe_excess": 0.4094751953002941, "max_drawdown": -0.08012747640702711, "total_return": 0.163980744910039, "turnover": 23.718235175646093, "n_trades": 1902}
OOS: {"cagr": 0.09197433546607292, "ann_vol": 0.1026664911908013, "sharpe": 0.9084794281058403, "sharpe_excess": 0.6622581076479908, "max_drawdown": -0.2415851651257126, "total_return": 0.8487597300783101, "turnover": 10.296670159051299, "n_trades": 1938}
FULL: {"cagr": 0.06289788112838823, "ann_vol": 0.08670978934867202, "sharpe": 0.7469178363602295, "sharpe_excess": 0.5641003571312363, "max_drawdown": -0.24158516512571382, "total_return": 1.1519207277762158, "turnover": 16.25709985372353, "n_trades": 3840}
BENCHMARK: {"cagr": 0.09000797145207651, "ann_vol": 0.09466525714762326, "sharpe": 0.957923039988546, "sharpe_excess": 0.7904641178205226, "max_drawdown": -0.24436458567534447, "total_return": 1.9528909765009077, "turnover": 0.368640283791916, "n_trades": 906}
RESULTS_JSON: {"strategy": "1123_dynamic_investment_strategies_through_ma", "data_range": ["2013-06-03", "2025-12-31"], "is": {"cagr": 0.02758933427715382, "ann_vol": 0.06108725736948122, "sharpe": 0.4760856961519788, "sharpe_excess": 0.4094751953002941, "max_drawdown": -0.08012747640702711, "total_return": 0.163980744910039, "turnover": 23.718235175646093, "n_trades": 1902}, "oos": {"cagr": 0.09197433546607292, "ann_vol": 0.1026664911908013, "sharpe": 0.9084794281058403, "sharpe_excess": 0.6622581076479908, "max_drawdown": -0.2415851651257126, "total_return": 0.8487597300783101, "turnover": 10.296670159051299, "n_trades": 1938}, "full": {"cagr": 0.06289788112838823, "ann_vol": 0.08670978934867202, "sharpe": 0.7469178363602295, "sharpe_excess": 0.5641003571312363, "max_drawdown": -0.24158516512571382, "total_return": 1.1519207277762158, "turnover": 16.25709985372353, "n_trades": 3840}, "benchmark": {"cagr": 0.09000797145207651, "ann_vol": 0.09466525714762326, "sharpe": 0.957923039988546, "sharpe_excess": 0.7904641178205226, "max_drawdown": -0.24436458567534447, "total_return": 1.9528909765009077, "turnover": 0.368640283791916, "n_trades": 906}}
```
