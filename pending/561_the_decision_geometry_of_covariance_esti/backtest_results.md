# backtest_results — 561_the_decision_geometry_of_covariance_esti

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C165；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/561_the_decision_geometry_of_covariance_esti && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 10:20:43 CET；耗时：31s；退出码：0
- 日志路径：/workspace/investment-system/strategies/561_the_decision_geometry_of_covariance_esti/logs/run_20261127_102043.log
- 日志 sha256：b7b10c3d97810a16df05aaa14dce03955469e84231d7a065584ae7cc7962bf9d
- 全样本 n_trades：4520
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T09:17:30+00:00
PRICE_ADJUSTMENT: yfinance Adj Close total-return (splits and distributions)
ROBUSTNESS (IS only)
sensitivity lookback_210: {"cagr": 0.11271405019199454, "ann_vol": 0.1016745001212374, "sharpe": 1.10152433245403, "sharpe_excess": 1.0953860659117025, "max_drawdown": -0.10565284716594026, "total_return": 1.3470178350372146, "turnover": 4.8377029426769225, "n_trades": 1981}
sensitivity lookback_294: {"cagr": 0.10923193234165329, "ann_vol": 0.10171067983790616, "sharpe": 1.0703238272081348, "sharpe_excess": 1.0643453204835815, "max_drawdown": -0.10521812941697961, "total_return": 1.2889848973013462, "turnover": 3.9501004807445, "n_trades": 1913}
sensitivity clip_0.5pct: {"cagr": 0.10905581576014267, "ann_vol": 0.10107527342877452, "sharpe": 1.074854411780978, "sharpe_excess": 1.0686759518605942, "max_drawdown": -0.1057611513353196, "total_return": 1.286083393630451, "turnover": 4.235006421183248, "n_trades": 1997}
sensitivity clip_2pct: {"cagr": 0.10827492867629451, "ann_vol": 0.10113087742463694, "sharpe": 1.067348883534364, "sharpe_excess": 1.0611725577013487, "max_drawdown": -0.10504270651151881, "total_return": 1.2732570789157878, "turnover": 4.2197660005665325, "n_trades": 1940}
alternatives unclipped: {"cagr": 0.11091855828960351, "ann_vol": 0.101173919988667, "sharpe": 1.0905020240937728, "sharpe_excess": 1.084370575966398, "max_drawdown": -0.104022966419403, "total_return": 1.3169354741796395, "turnover": 4.173734039680458, "n_trades": 2080}
alternatives double_friction: {"cagr": 0.10255356682636108, "ann_vol": 0.10100890730692486, "sharpe": 1.0172575275545372, "sharpe_excess": 1.0111402506231046, "max_drawdown": -0.10649673377301527, "total_return": 1.1811866461870029, "turnover": 4.25342241429696, "n_trades": 1952}
PARAM_COMBOS_TRIED: 7
OFFICIAL IS: {"cagr": 0.10725534640448231, "ann_vol": 0.10097678826942713, "sharpe": 1.0597066009051685, "sharpe_excess": 1.0535123035160316, "max_drawdown": -0.10622055029710908, "total_return": 1.2566049077884927, "turnover": 4.254293235511512, "n_trades": 1952}
BENCHMARK SPY IS: {"cagr": 0.13589168600439328, "ann_vol": 0.14625083844456005, "sharpe": 0.9446985248964754, "sharpe_excess": 0.9405141680364651, "max_drawdown": -0.18605463331920857, "total_return": 1.7671747969693041, "turnover": 0.12506122789282254, "n_trades": 1}
OFFICIAL OOS: {"cagr": 0.09044134258879954, "ann_vol": 0.1478075746777077, "sharpe": 0.6599654058865342, "sharpe_excess": 0.4956446588376865, "max_drawdown": -0.29104388036973083, "total_return": 0.9955949350185584, "turnover": 4.948894920309213, "n_trades": 2568}
BENCHMARK SPY OOS: {"cagr": 0.1424997702664148, "ann_vol": 0.1945606956065112, "sharpe": 0.7824199289069472, "sharpe_excess": 0.6574556897024542, "max_drawdown": -0.33717265401236185, "total_return": 1.8953497475152208, "turnover": 0.0, "n_trades": 0}
OFFICIAL FULL: {"cagr": 0.09882036253479409, "ann_vol": 0.1265500124470651, "sharpe": 0.8082115199524837, "sharpe_excess": 0.7100640397602447, "max_drawdown": -0.29104388036973095, "total_return": 3.503269324320753, "turnover": 4.60142146317756, "n_trades": 4520}
BENCHMARK SPY FULL: {"cagr": 0.13918929455655205, "ann_vol": 0.17207651395138934, "sharpe": 0.8437645546063642, "sharpe_excess": 0.7714648538655976, "max_drawdown": -0.3371726540123623, "total_return": 7.011938849735577, "turnover": 0.06256169278038066, "n_trades": 1}
DECISION_DIAGNOSTICS full: {"executed_rebalances": 192, "median_weight_concentration": 0.10241367038901256, "median_fitted_condition": 757.2980122896029, "median_projected_disagreement": 0.05553054739533521}
RESULTS_JSON: {"strategy": "561_ the_decision_geometry_of_covariance_esti", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.10725534640448231, "ann_vol": 0.10097678826942713, "sharpe": 1.0597066009051685, "sharpe_excess": 1.0535123035160316, "max_drawdown": -0.10622055029710908, "total_return": 1.2566049077884927, "turnover": 4.254293235511512, "n_trades": 1952}, "oos": {"cagr": 0.09044134258879954, "ann_vol": 0.1478075746777077, "sharpe": 0.6599654058865342, "sharpe_excess": 0.4956446588376865, "max_drawdown": -0.29104388036973083, "total_return": 0.9955949350185584, "turnover": 4.948894920309213, "n_trades": 2568}, "full": {"cagr": 0.09882036253479409, "ann_vol": 0.1265500124470651, "sharpe": 0.8082115199524837, "sharpe_excess": 0.7100640397602447, "max_drawdown": -0.29104388036973095, "total_return": 3.503269324320753, "turnover": 4.60142146317756, "n_trades": 4520}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.13589168600439328, "ann_vol": 0.14625083844456005, "sharpe": 0.9446985248964754, "sharpe_excess": 0.9405141680364651, "max_drawdown": -0.18605463331920857, "total_return": 1.7671747969693041, "turnover": 0.12506122789282254, "n_trades": 1}, "oos": {"cagr": 0.1424997702664148, "ann_vol": 0.1945606956065112, "sharpe": 0.7824199289069472, "sharpe_excess": 0.6574556897024542, "max_drawdown": -0.33717265401236185, "total_return": 1.8953497475152208, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13918929455655205, "ann_vol": 0.17207651395138934, "sharpe": 0.8437645546063642, "sharpe_excess": 0.7714648538655976, "max_drawdown": -0.3371726540123623, "total_return": 7.011938849735577, "turnover": 0.06256169278038066, "n_trades": 1}}}
```
