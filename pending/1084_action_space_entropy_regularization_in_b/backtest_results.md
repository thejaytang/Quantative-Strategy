# backtest_results — 1084_action_space_entropy_regularization_in_b

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C544；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1084_action_space_entropy_regularization_in_b && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:27:21 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1084_action_space_entropy_regularization_in_b/logs/run_20261129_142721.log
- 日志 sha256：2bbdcf81a6a3b9e9d8a5230f2d537301221e7ac93570223e332d1e5244467c68
- 全样本 n_trades：991
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:24:04+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-adjusted Open/Close, ex-date dividends and capital gains added explicitly
ROBUSTNESS (IS only)
default: {"cagr": 0.11597237354172973, "ann_vol": 0.13379721827582655, "sharpe": 0.8873002548654183, "sharpe_excess": 0.8827744701299745, "max_drawdown": -0.17883744352795694, "total_return": 1.4024825700036958, "turnover": 2.267480080249684, "n_trades": 499}
lookback_sessions=168: {"cagr": 0.12376364887581781, "ann_vol": 0.1336820127759565, "sharpe": 0.9400055064505436, "sharpe_excess": 0.9354577670910245, "max_drawdown": -0.17645254080394057, "total_return": 1.5397827141321074, "turnover": 2.3256090580001483, "n_trades": 514}
lookback_sessions=210: {"cagr": 0.1171426469385104, "ann_vol": 0.13316118847701658, "sharpe": 0.8987724733244253, "sharpe_excess": 0.8943109258934556, "max_drawdown": -0.16766441165601698, "total_return": 1.4226815325995599, "turnover": 1.9846669421585947, "n_trades": 497}
risk_aversion=3: {"cagr": 0.11599549384946628, "ann_vol": 0.13676440914203422, "sharpe": 0.871157001430575, "sharpe_excess": 0.8667719886934616, "max_drawdown": -0.18650919807787636, "total_return": 1.4028801962876658, "turnover": 2.215387515335096, "n_trades": 484}
risk_aversion=5: {"cagr": 0.11685566197509822, "ann_vol": 0.13209734285332392, "sharpe": 0.9029943872104179, "sharpe_excess": 0.8983785618504152, "max_drawdown": -0.16869661226942656, "total_return": 1.4177144626114915, "turnover": 2.235616106746689, "n_trades": 506}
cost_multiplier=2: {"cagr": 0.10597210311511085, "ann_vol": 0.13625508602938083, "sharpe": 0.8076788454075889, "sharpe_excess": 0.8033139333972761, "max_drawdown": -0.18074502282428373, "total_return": 1.2357982723717842, "turnover": 1.5702225827694485, "n_trades": 551}
LOOK_AHEAD_CHECK: signal uses lagged closes, fills use only current open and prior positions; ex-date actions reach the model at close; checked 7 split events; the truncated IS run exactly matches the official IS prefix
PARAM_COMBOS_TRIED: 6
STRATEGY IS: {"cagr": 0.11597237354172973, "ann_vol": 0.13379721827582655, "sharpe": 0.8873002548654183, "sharpe_excess": 0.8827744701299745, "max_drawdown": -0.17883744352795694, "total_return": 1.4024825700036958, "turnover": 2.267480080249684, "n_trades": 499}
BENCHMARK IS: {"cagr": 0.13274980836854633, "ann_vol": 0.14436217567101067, "sharpe": 0.9359491937030546, "sharpe_excess": 0.9316356843395079, "max_drawdown": -0.18490140641240616, "total_return": 1.7066214961666781, "turnover": 0.3611283893782631, "n_trades": 864}
STRATEGY OOS: {"cagr": 0.10979246426975675, "ann_vol": 0.17808518696638373, "sharpe": 0.6743100906894659, "sharpe_excess": 0.5378262510662236, "max_drawdown": -0.30352552449689973, "total_return": 1.2963417301671378, "turnover": 2.3979602339846555, "n_trades": 492}
BENCHMARK OOS: {"cagr": 0.1168616984871218, "ann_vol": 0.18430674514378725, "sharpe": 0.6923452091158174, "sharpe_excess": 0.5604731277443276, "max_drawdown": -0.366390534270828, "total_return": 1.4156989549744652, "turnover": 0.3224295381163594, "n_trades": 864}
STRATEGY FULL: {"cagr": 0.1128796649789705, "ann_vol": 0.1574751301211395, "sharpe": 0.7582221560149797, "sharpe_excess": 0.6792610275914387, "max_drawdown": -0.3035255244968995, "total_return": 4.51692098149873, "turnover": 2.33268773163165, "n_trades": 991}
BENCHMARK FULL: {"cagr": 0.12478164854189244, "ann_vol": 0.1655134062539011, "sharpe": 0.7936616536353587, "sharpe_excess": 0.7184917089713168, "max_drawdown": -0.36639053427082746, "total_return": 5.538382719801297, "turnover": 0.3417885807580622, "n_trades": 1728}
MIN_CASH: strategy=0 | benchmark=0
已回测 | 确有交易 | 待审查
RESULTS_JSON: {"strategy": "1084_ action_space_entropy_regularization_in_b", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.11597237354172973, "ann_vol": 0.13379721827582655, "sharpe": 0.8873002548654183, "sharpe_excess": 0.8827744701299745, "max_drawdown": -0.17883744352795694, "total_return": 1.4024825700036958, "turnover": 2.267480080249684, "n_trades": 499}, "oos": {"cagr": 0.10979246426975675, "ann_vol": 0.17808518696638373, "sharpe": 0.6743100906894659, "sharpe_excess": 0.5378262510662236, "max_drawdown": -0.30352552449689973, "total_return": 1.2963417301671378, "turnover": 2.3979602339846555, "n_trades": 492}, "full": {"cagr": 0.1128796649789705, "ann_vol": 0.1574751301211395, "sharpe": 0.7582221560149797, "sharpe_excess": 0.6792610275914387, "max_drawdown": -0.3035255244968995, "total_return": 4.51692098149873, "turnover": 2.33268773163165, "n_trades": 991}, "benchmark": {"name": "Monthly equal-weight sector ETFs", "cagr": 0.12478164854189244, "ann_vol": 0.1655134062539011, "sharpe": 0.7936616536353587, "sharpe_excess": 0.7184917089713168, "max_drawdown": -0.36639053427082746, "total_return": 5.538382719801297, "turnover": 0.3417885807580622, "n_trades": 1728}}
```
