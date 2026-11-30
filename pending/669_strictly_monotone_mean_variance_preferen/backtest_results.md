# backtest_results — 669_strictly_monotone_mean_variance_preferen

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C245；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/669_strictly_monotone_mean_variance_preferen && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:03:39 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/669_strictly_monotone_mean_variance_preferen/logs/run_20261127_190339.log
- 日志 sha256：cc094e42ad6a8d844e0e48ad5fd18e4242a35b17e493e35863e50195d7691a27
- 全样本 n_trades：584
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:00:49+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, total-return adjusted daily Open and Close
ROBUSTNESS IS ONLY
theta=8 {"cagr": 0.036184586462426394, "ann_vol": 0.10749077423347242, "sharpe": 0.3845991421375398, "sharpe_excess": 0.36331509361865244, "max_drawdown": -0.17381998393630116, "total_return": 0.4260220592048387, "turnover": 3.0585356983760925, "n_trades": 337, "floor_binding_signals": 8}
theta=12 {"cagr": 0.04306155758631891, "ann_vol": 0.10151808924370948, "sharpe": 0.4662444278659689, "sharpe_excess": 0.4436781742433331, "max_drawdown": -0.15513202081364008, "total_return": 0.5233817981615367, "turnover": 2.9836527516990383, "n_trades": 362, "floor_binding_signals": 31}
zeta=0.1 {"cagr": 0.04030998292883203, "ann_vol": 0.10428655722888065, "sharpe": 0.431273769404944, "sharpe_excess": 0.40932119443486753, "max_drawdown": -0.16478428445180504, "total_return": 0.483731221997282, "turnover": 2.969562887397404, "n_trades": 348, "floor_binding_signals": 8}
zeta=0.3 {"cagr": 0.039860080381317387, "ann_vol": 0.10463499736625212, "sharpe": 0.4260497594060292, "sharpe_excess": 0.40417223756076953, "max_drawdown": -0.16478428445180693, "total_return": 0.4773371507129449, "turnover": 2.9779951791279484, "n_trades": 348, "floor_binding_signals": 29}
friction_x2 {"cagr": 0.03797624016327128, "ann_vol": 0.10438769858821179, "sharpe": 0.4094404753184866, "sharpe_excess": 0.38752863243193875, "max_drawdown": -0.16629927592372185, "total_return": 0.4508321834300111, "turnover": 2.9728139454802576, "n_trades": 348, "floor_binding_signals": 12}
mean_variance {"cagr": 0.04250943881937275, "ann_vol": 0.10371946889773623, "sharpe": 0.4534215645295306, "sharpe_excess": 0.43132940318062946, "max_drawdown": -0.16478428445180715, "total_return": 0.5153500699078892, "turnover": 2.9098908309113214, "n_trades": 349}
LOOK_AHEAD_CHECK: IS prefix match, close-to-open lag 1 session(s), no macro releases, total-return ratios, IS-only robustness
SMMV_FLOOR_BINDING_SIGNALS: IS 12/120, FULL 42/204
IS: {"cagr": 0.04013962670104254, "ann_vol": 0.10440596927245326, "sharpe": 0.42933090836469295, "sharpe_excess": 0.40740438389880335, "max_drawdown": -0.16478428445180515, "total_return": 0.48130717444225124, "turnover": 2.973127693189161, "n_trades": 348}
BENCHMARK SPY IS: {"cagr": 0.12995774820623618, "ann_vol": 0.16463345769550677, "sharpe": 0.8247123611474009, "sharpe_excess": 0.8098761625978513, "max_drawdown": -0.27131723985519696, "total_return": 2.3867238618017197, "turnover": 0.10008892026773629, "n_trades": 1}
OOS: {"cagr": 0.14247607035309984, "ann_vol": 0.11970559748779788, "sharpe": 1.172970148121812, "sharpe_excess": 0.9617761050644794, "max_drawdown": -0.166879166016347, "total_return": 1.5351962182721004, "turnover": 3.3213658659802787, "n_trades": 236}
BENCHMARK SPY OOS: {"cagr": 0.17223659583212858, "ann_vol": 0.19775771489926608, "sharpe": 0.9029493677105841, "sharpe_excess": 0.7749500219141714, "max_drawdown": -0.33717276936381824, "total_return": 2.0339711539803775, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.08110177023035425, "ann_vol": 0.11098499956703156, "sharpe": 0.7583730174747193, "sharpe_excess": 0.6524823414001502, "max_drawdown": -0.17526745529581778, "total_return": 2.755404346745307, "turnover": 3.1164623948057115, "n_trades": 584}
BENCHMARK SPY FULL: {"cagr": 0.1471718527467194, "ann_vol": 0.17899374201657434, "sharpe": 0.8569438002335843, "sharpe_excess": 0.7907791806160578, "max_drawdown": -0.33717276936381857, "total_return": 9.275222503203388, "turnover": 0.05889235813695615, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "669_strictly_monotone_mean_variance_preferen", "data_range": {"start": "2009-01-02", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.04013962670104254, "ann_vol": 0.10440596927245326, "sharpe": 0.42933090836469295, "sharpe_excess": 0.40740438389880335, "max_drawdown": -0.16478428445180515, "total_return": 0.48130717444225124, "turnover": 2.973127693189161, "n_trades": 348}, "oos": {"cagr": 0.14247607035309984, "ann_vol": 0.11970559748779788, "sharpe": 1.172970148121812, "sharpe_excess": 0.9617761050644794, "max_drawdown": -0.166879166016347, "total_return": 1.5351962182721004, "turnover": 3.3213658659802787, "n_trades": 236}, "full": {"cagr": 0.08110177023035425, "ann_vol": 0.11098499956703156, "sharpe": 0.7583730174747193, "sharpe_excess": 0.6524823414001502, "max_drawdown": -0.17526745529581778, "total_return": 2.755404346745307, "turnover": 3.1164623948057115, "n_trades": 584}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12995774820623618, "ann_vol": 0.16463345769550677, "sharpe": 0.8247123611474009, "sharpe_excess": 0.8098761625978513, "max_drawdown": -0.27131723985519696, "total_return": 2.3867238618017197, "turnover": 0.10008892026773629, "n_trades": 1}, "oos": {"cagr": 0.17223659583212858, "ann_vol": 0.19775771489926608, "sharpe": 0.9029493677105841, "sharpe_excess": 0.7749500219141714, "max_drawdown": -0.33717276936381824, "total_return": 2.0339711539803775, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1471718527467194, "ann_vol": 0.17899374201657434, "sharpe": 0.8569438002335843, "sharpe_excess": 0.7907791806160578, "max_drawdown": -0.33717276936381857, "total_return": 9.275222503203388, "turnover": 0.05889235813695615, "n_trades": 1}}}
```
