# backtest_results — 1017_on_consistency_of_optimal_portfolio_choi

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C439；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1017_on_consistency_of_optimal_portfolio_choi && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 01:23:22 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1017_on_consistency_of_optimal_portfolio_choi/logs/run_20261129_012322.log
- 日志 sha256：7d1646e5dab3a79246cb7367e0aedceb67486432e9ceead375f6739764611bef
- 全样本 n_trades：301
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T23:52:21.711465+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized opens and closes, explicit ex-date distributions
IS: {"cagr": 0.0743774745390664, "ann_vol": 0.0896445029971201, "sharpe": 0.8453038635942989, "sharpe_excess": 0.8394868558672046, "max_drawdown": -0.12294938232941155, "total_return": 0.7737166348760425, "turnover": 2.5579912366551136, "n_trades": 152}
OOS: {"cagr": 0.052516028449458796, "ann_vol": 0.10489301764023021, "sharpe": 0.5406350031050876, "sharpe_excess": 0.3091367477992572, "max_drawdown": -0.19880701706004023, "total_return": 0.5044879039951822, "turnover": 2.8366360452023027, "n_trades": 149}
FULL: {"cagr": 0.06339600653520527, "ann_vol": 0.09755305343678204, "sharpe": 0.6790928326913287, "sharpe_excess": 0.552066829624301, "max_drawdown": -0.19880701706004011, "total_return": 1.6685352222860446, "turnover": 2.697244395200938, "n_trades": 301}
BENCHMARK 60% SPY / 40% IEF IS: {"cagr": 0.10185472412605812, "ann_vol": 0.07818468517954862, "sharpe": 1.2799201603285202, "sharpe_excess": 1.2712879085215074, "max_drawdown": -0.0837518275892506, "total_return": 1.1701673429896364, "turnover": 0.34658499224960254, "n_trades": 192}
BENCHMARK 60% SPY / 40% IEF OOS: {"cagr": 0.09282878037285802, "ann_vol": 0.11445870167032496, "sharpe": 0.8329663887821329, "sharpe_excess": 0.6206797011732853, "max_drawdown": -0.2117549129747267, "total_return": 1.0307294556338933, "turnover": 0.23795417842451064, "n_trades": 192}
BENCHMARK 60% SPY / 40% IEF FULL: {"cagr": 0.09733471511902803, "ann_vol": 0.0979934534477204, "sharpe": 0.997070468264166, "sharpe_excess": 0.8700706097000089, "max_drawdown": -0.21175491297472737, "total_return": 3.4070227470638423, "turnover": 0.2922965810661384, "n_trades": 384}
ROBUSTNESS (IS only)
default: {"cagr": 0.0743774745390664, "ann_vol": 0.0896445029971201, "sharpe": 0.8453038635942989, "sharpe_excess": 0.8394868558672046, "max_drawdown": -0.12294938232941155, "total_return": 0.7737166348760425, "turnover": 2.5579912366551136, "n_trades": 152}
volatility_45: {"cagr": 0.07469556746138895, "ann_vol": 0.08899019409107446, "sharpe": 0.8541793841388459, "sharpe_excess": 0.8482827697001936, "max_drawdown": -0.12018717414887248, "total_return": 0.7779159057617939, "turnover": 2.684698285106412, "n_trades": 152}
volatility_75: {"cagr": 0.07409389822774504, "ann_vol": 0.08989690395611084, "sharpe": 0.8402521167568561, "sharpe_excess": 0.8344812322554519, "max_drawdown": -0.1299101240564623, "total_return": 0.7699803495657003, "turnover": 2.464763505001401, "n_trades": 153}
risk_aversion_6: {"cagr": 0.07259221271848726, "ann_vol": 0.09936190227623998, "sharpe": 0.7552037854117729, "sharpe_excess": 0.750065446364114, "max_drawdown": -0.1543280336455568, "total_return": 0.7503092957547794, "turnover": 2.8750821229904187, "n_trades": 150}
risk_aversion_10: {"cagr": 0.07542273078620787, "ann_vol": 0.08429025241078512, "sharpe": 0.9049811764734468, "sharpe_excess": 0.8986796045267003, "max_drawdown": -0.11744732725593943, "total_return": 0.7875481584965089, "turnover": 2.3771338315449975, "n_trades": 157}
constant_risk_aversion: {"cagr": 0.07101417635639584, "ann_vol": 0.0856643243262071, "sharpe": 0.8438771547926863, "sharpe_excess": 0.8377542597132774, "max_drawdown": -0.12539194244311136, "total_return": 0.7298444394627126, "turnover": 2.327562317575965, "n_trades": 155}
double_friction: {"cagr": 0.07300409030721311, "ann_vol": 0.08965632063493979, "sharpe": 0.8309334558609311, "sharpe_excess": 0.8251207468504732, "max_drawdown": -0.12454614453419566, "total_return": 0.7556854820976002, "turnover": 2.5575509418303084, "n_trades": 152}
PARAM_COMBOS_TRIED: 7
LOOK_AHEAD_SELF_CHECK: Close signals precede open fills by the configured lag. ETF-only inputs use split-normalized bars and credit ex-date distributions after open sizing. IS-only runs match the full path's IS prefix.
RESULTS_JSON: {"strategy": "1017_ on_consistency_of_optimal_portfolio_choi", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "is_end": "2017-12-29", "oos_start": "2018-01-02"}, "is": {"cagr": 0.0743774745390664, "ann_vol": 0.0896445029971201, "sharpe": 0.8453038635942989, "sharpe_excess": 0.8394868558672046, "max_drawdown": -0.12294938232941155, "total_return": 0.7737166348760425, "turnover": 2.5579912366551136, "n_trades": 152}, "oos": {"cagr": 0.052516028449458796, "ann_vol": 0.10489301764023021, "sharpe": 0.5406350031050876, "sharpe_excess": 0.3091367477992572, "max_drawdown": -0.19880701706004023, "total_return": 0.5044879039951822, "turnover": 2.8366360452023027, "n_trades": 149}, "full": {"cagr": 0.06339600653520527, "ann_vol": 0.09755305343678204, "sharpe": 0.6790928326913287, "sharpe_excess": 0.552066829624301, "max_drawdown": -0.19880701706004011, "total_return": 1.6685352222860446, "turnover": 2.697244395200938, "n_trades": 301}, "benchmark": {"cagr": 0.09733471511902803, "ann_vol": 0.0979934534477204, "sharpe": 0.997070468264166, "sharpe_excess": 0.8700706097000089, "max_drawdown": -0.21175491297472737, "total_return": 3.4070227470638423, "turnover": 0.2922965810661384, "n_trades": 384}}
```
