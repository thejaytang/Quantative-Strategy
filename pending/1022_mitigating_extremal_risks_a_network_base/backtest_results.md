# backtest_results — 1022_mitigating_extremal_risks_a_network_base

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C446；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1022_mitigating_extremal_risks_a_network_base && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 02:06:32 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1022_mitigating_extremal_risks_a_network_base/logs/run_20261129_020632.log
- 日志 sha256：e2637c6728d077160e30112d4ca3fd292218e092bb072eab6368674cdf9d200f
- 全样本 n_trades：196
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T00:27:24+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close; forward total return with ex-date open reinvestment
ROBUSTNESS: in-sample only
  edge_threshold_0.12 {"cagr": 0.10100647997243084, "ann_vol": 0.12218994445035389, "sharpe": 0.8486485208561072, "sharpe_excess": 0.7625694017438381, "max_drawdown": -0.2213352613982973, "total_return": 3.2252569838355383, "turnover": 3.651311852219603, "n_trades": 158}
  edge_threshold_0.18 {"cagr": 0.08021948597053674, "ann_vol": 0.12073806119652339, "sharpe": 0.6994901067023597, "sharpe_excess": 0.6121792452527596, "max_drawdown": -0.22341456800288406, "total_return": 2.176012501362074, "turnover": 4.59117014251529, "n_trades": 214}
  lookback_315 {"cagr": 0.08628530843238513, "ann_vol": 0.11993880858901498, "sharpe": 0.7500744924673154, "sharpe_excess": 0.662376213351109, "max_drawdown": -0.22133526139829518, "total_return": 2.453844506177487, "turnover": 3.9619789901134554, "n_trades": 170}
  cost_and_slippage_x2.0 {"cagr": 0.0909311987126582, "ann_vol": 0.12236062816534782, "sharpe": 0.7724780679710913, "sharpe_excess": 0.6865823834125219, "max_drawdown": -0.22228874314074243, "total_return": 2.6818025370342906, "turnover": 4.376357293400473, "n_trades": 184}
IS: {"cagr": 0.09572531065614043, "ann_vol": 0.1223648409827403, "sharpe": 0.8083006461302044, "sharpe_excess": 0.7224091585866425, "max_drawdown": -0.22133526139829685, "total_return": 2.9316977822015624, "turnover": 4.380868990700406, "n_trades": 184}
BENCHMARK SPY IS: {"cagr": 0.13724766462904237, "ann_vol": 0.17049562519778344, "sharpe": 0.8400863301067039, "sharpe_excess": 0.778108954252932, "max_drawdown": -0.33722737548691006, "total_return": 5.862714355479825, "turnover": 0.06670594905889024, "n_trades": 1}
TAIL_RISK STRATEGY IS: {"daily_var": 0.012020881619633883, "daily_es": 0.01768995435929921}
TAIL_RISK SPY IS: {"daily_var": 0.016528359834682926, "daily_es": 0.026187971391183763}
OOS: {"cagr": 0.21392002595646908, "ann_vol": 0.16664909420682386, "sharpe": 1.2465413538894539, "sharpe_excess": 0.9997911476415576, "max_drawdown": -0.1532544430935444, "total_return": 0.2120538092350459, "turnover": 4.158315148783289, "n_trades": 12}
BENCHMARK SPY OOS: {"cagr": 0.1787204546529051, "ann_vol": 0.19486704501423727, "sharpe": 0.9400424742064447, "sharpe_excess": 0.7289943846129281, "max_drawdown": -0.18753270723339777, "total_return": 0.17718323248619372, "turnover": 0.0, "n_trades": 0}
TAIL_RISK STRATEGY OOS: {"daily_var": 0.014751032229898708, "daily_es": 0.02616413632277559}
TAIL_RISK SPY OOS: {"daily_var": 0.016594027882646745, "daily_es": 0.027919849129408744}
FULL: {"cagr": 0.10272097133319891, "ann_vol": 0.1255561219859233, "sharpe": 0.84160552627779, "sharpe_excess": 0.7427830714613981, "max_drawdown": -0.22133526139829685, "total_return": 3.7654292736783823, "turnover": 4.367042335511718, "n_trades": 196}
BENCHMARK SPY FULL: {"cagr": 0.13978120307257824, "ann_vol": 0.17208437485201167, "sharpe": 0.8467542006605857, "sharpe_excess": 0.7743123774078841, "max_drawdown": -0.33722737548691006, "total_return": 7.078672268613152, "turnover": 0.06256169278038065, "n_trades": 1}
TAIL_RISK STRATEGY FULL: {"daily_var": 0.012153212141782221, "daily_es": 0.018277936747979798}
TAIL_RISK SPY FULL: {"daily_var": 0.016528359834682926, "daily_es": 0.02629573136012906}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1022_ mitigating_extremal_risks_a_network_base", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.09572531065614043, "ann_vol": 0.1223648409827403, "sharpe": 0.8083006461302044, "sharpe_excess": 0.7224091585866425, "max_drawdown": -0.22133526139829685, "total_return": 2.9316977822015624, "turnover": 4.380868990700406, "n_trades": 184}, "oos": {"cagr": 0.21392002595646908, "ann_vol": 0.16664909420682386, "sharpe": 1.2465413538894539, "sharpe_excess": 0.9997911476415576, "max_drawdown": -0.1532544430935444, "total_return": 0.2120538092350459, "turnover": 4.158315148783289, "n_trades": 12}, "full": {"cagr": 0.10272097133319891, "ann_vol": 0.1255561219859233, "sharpe": 0.84160552627779, "sharpe_excess": 0.7427830714613981, "max_drawdown": -0.22133526139829685, "total_return": 3.7654292736783823, "turnover": 4.367042335511718, "n_trades": 196}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.13724766462904237, "ann_vol": 0.17049562519778344, "sharpe": 0.8400863301067039, "sharpe_excess": 0.778108954252932, "max_drawdown": -0.33722737548691006, "total_return": 5.862714355479825, "turnover": 0.06670594905889024, "n_trades": 1}, "oos": {"cagr": 0.1787204546529051, "ann_vol": 0.19486704501423727, "sharpe": 0.9400424742064447, "sharpe_excess": 0.7289943846129281, "max_drawdown": -0.18753270723339777, "total_return": 0.17718323248619372, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13978120307257824, "ann_vol": 0.17208437485201167, "sharpe": 0.8467542006605857, "sharpe_excess": 0.7743123774078841, "max_drawdown": -0.33722737548691006, "total_return": 7.078672268613152, "turnover": 0.06256169278038065, "n_trades": 1}}}
```
