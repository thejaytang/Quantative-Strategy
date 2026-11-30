# backtest_results — 559_entropic_value_at_risk_portfolio_optimiz

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C163；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/559_entropic_value_at_risk_portfolio_optimiz && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:10:08 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/559_entropic_value_at_risk_portfolio_optimiz/logs/run_20261127_101008.log
- 日志 sha256：c44e095c88c3706786f238ab47a1b1e420c3befe759a16edee50a7b78e5c878c
- 全样本 n_trades：978
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:08:28+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return closes for sector ETFs
OFFICIAL Specification(lookback_sessions=504, confidence=0.95, cost_bps=5, slippage_bps=5) | close-to-close execution lag: 1 session(s) | IS ends 2014-12-31
ROBUSTNESS (IS only)
  default Specification(lookback_sessions=504, confidence=0.95, cost_bps=5, slippage_bps=5) | {"cagr": 0.07411088118757779, "ann_vol": 0.1481218618962764, "sharpe": 0.5568061631067488, "sharpe_excess": 0.454819737139506, "max_drawdown": -0.4208327209632425, "total_return": 1.6847059174895915, "turnover": 0.788561690143493, "n_trades": 548}
  shorter_window Specification(lookback_sessions=462, confidence=0.95, cost_bps=5, slippage_bps=5) | {"cagr": 0.07336431173129286, "ann_vol": 0.14796873184195705, "sharpe": 0.5525293972813267, "sharpe_excess": 0.4504347418681936, "max_drawdown": -0.4253584046806488, "total_return": 1.6590440443995729, "turnover": 0.7975956118894892, "n_trades": 540}
  longer_window Specification(lookback_sessions=546, confidence=0.95, cost_bps=5, slippage_bps=5) | {"cagr": 0.07293837817537074, "ann_vol": 0.14862012150617546, "sharpe": 0.5480867327527607, "sharpe_excess": 0.44644212514239057, "max_drawdown": -0.4176933254773708, "total_return": 1.6445055337284682, "turnover": 0.7561379560711649, "n_trades": 549}
  lower_confidence Specification(lookback_sessions=504, confidence=0.925, cost_bps=5, slippage_bps=5) | {"cagr": 0.07364051806474223, "ann_vol": 0.14723402837012067, "sharpe": 0.556297097363117, "sharpe_excess": 0.4536955096066486, "max_drawdown": -0.4201009976114474, "total_return": 1.6685114639304732, "turnover": 0.7557270818345906, "n_trades": 552}
  higher_confidence Specification(lookback_sessions=504, confidence=0.975, cost_bps=5, slippage_bps=5) | {"cagr": 0.0744715885982787, "ann_vol": 0.1497659398049917, "sharpe": 0.5545732690637534, "sharpe_excess": 0.45370678331924613, "max_drawdown": -0.42100268198462265, "total_return": 1.6971866699841842, "turnover": 0.8344669763569174, "n_trades": 527}
  higher_cost Specification(lookback_sessions=504, confidence=0.95, cost_bps=20, slippage_bps=5) | {"cagr": 0.07169022935630795, "ann_vol": 0.1481153506730347, "sharpe": 0.5415879856519078, "sharpe_excess": 0.4395991450639943, "max_drawdown": -0.4234173967922974, "total_return": 1.6023256342338539, "turnover": 0.788561690143493, "n_trades": 548}
IS strategy | {"cagr": 0.07411088118757779, "ann_vol": 0.1481218618962764, "sharpe": 0.5568061631067488, "sharpe_excess": 0.454819737139506, "max_drawdown": -0.4208327209632425, "total_return": 1.6847059174895915, "turnover": 0.788561690143493, "n_trades": 548}
IS monthly_equal_weight_sectors | {"cagr": 0.0733736627488482, "ann_vol": 0.19310471335622525, "sharpe": 0.4633569117129384, "sharpe_excess": 0.38513971319702445, "max_drawdown": -0.5330341947483089, "total_return": 1.6593640554495346, "turnover": 0.21644812433029734, "n_trades": 1494}
OOS strategy | {"cagr": 0.08300615331340049, "ann_vol": 0.14451252785832, "sharpe": 0.6242893660016468, "sharpe_excess": 0.48332715494103196, "max_drawdown": -0.2928010592371046, "total_return": 1.446236840592626, "turnover": 0.9417704093238294, "n_trades": 430}
OOS monthly_equal_weight_sectors | {"cagr": 0.11067821640621515, "ann_vol": 0.16785767612919078, "sharpe": 0.7097749929712986, "sharpe_excess": 0.5884416305096667, "max_drawdown": -0.36886550030275006, "total_return": 2.246538918623396, "turnover": 0.16849979219685185, "n_trades": 1385}
FULL strategy | {"cagr": 0.07808832532058291, "ann_vol": 0.14650393844803614, "sharpe": 0.5866397830070301, "sharpe_excess": 0.4674230152635802, "max_drawdown": -0.4208327209632425, "total_return": 5.567426521520115, "turnover": 0.8572238729467287, "n_trades": 978}
FULL monthly_equal_weight_sectors | {"cagr": 0.08993461053679382, "ann_vol": 0.1822113712478996, "sharpe": 0.5640207913523246, "sharpe_excess": 0.4681799470041394, "max_drawdown": -0.5330341947483089, "total_return": 7.633728904805067, "turnover": 0.1949595487213483, "n_trades": 2879}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "559_entropic_value_at_risk_portfolio_optimiz", "data_range": {"start": "2001-03-01", "end": "2026-03-31"}, "is": {"cagr": 0.07411088118757779, "ann_vol": 0.1481218618962764, "sharpe": 0.5568061631067488, "sharpe_excess": 0.454819737139506, "max_drawdown": -0.4208327209632425, "total_return": 1.6847059174895915, "turnover": 0.788561690143493, "n_trades": 548}, "oos": {"cagr": 0.08300615331340049, "ann_vol": 0.14451252785832, "sharpe": 0.6242893660016468, "sharpe_excess": 0.48332715494103196, "max_drawdown": -0.2928010592371046, "total_return": 1.446236840592626, "turnover": 0.9417704093238294, "n_trades": 430}, "full": {"cagr": 0.07808832532058291, "ann_vol": 0.14650393844803614, "sharpe": 0.5866397830070301, "sharpe_excess": 0.4674230152635802, "max_drawdown": -0.4208327209632425, "total_return": 5.567426521520115, "turnover": 0.8572238729467287, "n_trades": 978}, "benchmark": {"name": "monthly_equal_weight_sectors", "is": {"cagr": 0.0733736627488482, "ann_vol": 0.19310471335622525, "sharpe": 0.4633569117129384, "sharpe_excess": 0.38513971319702445, "max_drawdown": -0.5330341947483089, "total_return": 1.6593640554495346, "turnover": 0.21644812433029734, "n_trades": 1494}, "oos": {"cagr": 0.11067821640621515, "ann_vol": 0.16785767612919078, "sharpe": 0.7097749929712986, "sharpe_excess": 0.5884416305096667, "max_drawdown": -0.36886550030275006, "total_return": 2.246538918623396, "turnover": 0.16849979219685185, "n_trades": 1385}, "full": {"cagr": 0.08993461053679382, "ann_vol": 0.1822113712478996, "sharpe": 0.5640207913523246, "sharpe_excess": 0.4681799470041394, "max_drawdown": -0.5330341947483089, "total_return": 7.633728904805067, "turnover": 0.1949595487213483, "n_trades": 2879}}}
```
