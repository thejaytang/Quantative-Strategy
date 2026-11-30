# backtest_results — 934_markowitz_portfolio_construction_at_seve

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C367；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/934_markowitz_portfolio_construction_at_seve && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 13:11:53 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/934_markowitz_portfolio_construction_at_seve/logs/run_20261128_131153.log
- 日志 sha256：0cd1f53d664777e10a72063d1ccdf248828ef7f6e31f625a44bb5da839fe3ff1
- 全样本 n_trades：956
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T12:10:45+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (yfinance auto_adjust=False); separate ex-date distributions, no backward dividend adjustment
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.11479564511772744, "ann_vol": 0.13753057732209514, "sharpe": 0.8591902632770055, "sharpe_excess": 0.8576847384021608, "max_drawdown": -0.2240163828197721, "total_return": 1.3833484541540169, "turnover": 1.7642792371732925, "n_trades": 430}
mean_uncertainty_low: {"cagr": 0.11547935904033402, "ann_vol": 0.13814108354520252, "sharpe": 0.8604487141732189, "sharpe_excess": 0.8589644184376724, "max_drawdown": -0.22261662512339886, "total_return": 1.3950557599243827, "turnover": 1.7765903986350735, "n_trades": 439}
mean_uncertainty_high: {"cagr": 0.11615314849888292, "ann_vol": 0.13683874364633852, "sharpe": 0.8717307135527638, "sharpe_excess": 0.8701798163671063, "max_drawdown": -0.2241713712886938, "total_return": 1.406642318935333, "turnover": 1.7545150919899746, "n_trades": 429}
covariance_uncertainty_low: {"cagr": 0.11481481254311987, "ann_vol": 0.13755106908908904, "sharpe": 0.8592079811319909, "sharpe_excess": 0.8577035142968111, "max_drawdown": -0.22388121586677223, "total_return": 1.3836759766169715, "turnover": 1.7643709688127063, "n_trades": 431}
covariance_uncertainty_high: {"cagr": 0.11477607867155437, "ann_vol": 0.1375102395758509, "sharpe": 0.8591691313513334, "sharpe_excess": 0.8576626430297514, "max_drawdown": -0.22415148838088628, "total_return": 1.3830141540526735, "turnover": 1.764629285159382, "n_trades": 431}
risk_aversion_low: {"cagr": 0.11739439798222451, "ann_vol": 0.13877311969655956, "sharpe": 0.8695298131102779, "sharpe_excess": 0.8680459697461584, "max_drawdown": -0.2214106339423777, "total_return": 1.4281154171391752, "turnover": 1.7816469649399396, "n_trades": 436}
risk_aversion_high: {"cagr": 0.11734088813834775, "ann_vol": 0.1364161227223627, "sharpe": 0.8818060265297323, "sharpe_excess": 0.880225873999421, "max_drawdown": -0.22417137128869347, "total_return": 1.4271862737566239, "turnover": 1.7352609031910253, "n_trades": 435}
double_cost_and_slippage: {"cagr": 0.11130579562771459, "ann_vol": 0.13697609537550054, "sharpe": 0.8392087347625917, "sharpe_excess": 0.8376784377334721, "max_drawdown": -0.22425945316158047, "total_return": 1.324367934482615, "turnover": 1.3564639594087469, "n_trades": 450}
IS: {"cagr": 0.11479564511772744, "ann_vol": 0.13753057732209514, "sharpe": 0.8591902632770055, "sharpe_excess": 0.8576847384021608, "max_drawdown": -0.2240163828197721, "total_return": 1.3833484541540169, "turnover": 1.7642792371732925, "n_trades": 430}
OOS: {"cagr": 0.11544555164813652, "ann_vol": 0.16392366315825968, "sharpe": 0.7488491384880477, "sharpe_excess": 0.6123165038361666, "max_drawdown": -0.30627292339293255, "total_return": 1.6662794147103228, "turnover": 2.413632120887373, "n_trades": 526}
FULL: {"cagr": 0.11513939787662464, "ann_vol": 0.15204689656300382, "sharpe": 0.7931276306050795, "sharpe_excess": 0.7147750586582109, "max_drawdown": -0.30627292339293266, "total_return": 5.354672921392468, "turnover": 2.107786305218487, "n_trades": 956}
BENCHMARK: same-universe monthly equal weight
BENCHMARK_IS: {"cagr": 0.14013217394434152, "ann_vol": 0.17130012283571674, "sharpe": 0.8515079325252445, "sharpe_excess": 0.8504051435074496, "max_drawdown": -0.2780820294296986, "total_return": 1.8522631160336611, "turnover": 0.3879421162360189, "n_trades": 864}
BENCHMARK_OOS: {"cagr": 0.12436347085346489, "ann_vol": 0.17466402919646534, "sharpe": 0.7589675835282095, "sharpe_excess": 0.6308593238349717, "max_drawdown": -0.3662859595441378, "total_return": 1.8638382310363761, "turnover": 0.3127365320760783, "n_trades": 972}
BENCHMARK_FULL: {"cagr": 0.13176318930558706, "ann_vol": 0.17306807649048894, "sharpe": 0.8021595710654481, "sharpe_excess": 0.7333161441993767, "max_drawdown": -0.36628595954413756, "total_return": 7.168420156672207, "turnover": 0.348158432566752, "n_trades": 1836}
PARAM_COMBOS_TRIED: 8
LOOK_AHEAD_CHECK: first-session close signals; lagged open sizing and fills; no delayed-release inputs; split-adjusted price relatives and ex-date distributions; fixed defaults, IS-only variants and identical isolated IS path
STATUS: 已回测，待审查
RESULTS_JSON: {"strategy": "934_ markowitz_portfolio_construction_at_seve", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.11479564511772744, "ann_vol": 0.13753057732209514, "sharpe": 0.8591902632770055, "sharpe_excess": 0.8576847384021608, "max_drawdown": -0.2240163828197721, "total_return": 1.3833484541540169, "turnover": 1.7642792371732925, "n_trades": 430}, "oos": {"cagr": 0.11544555164813652, "ann_vol": 0.16392366315825968, "sharpe": 0.7488491384880477, "sharpe_excess": 0.6123165038361666, "max_drawdown": -0.30627292339293255, "total_return": 1.6662794147103228, "turnover": 2.413632120887373, "n_trades": 526}, "full": {"cagr": 0.11513939787662464, "ann_vol": 0.15204689656300382, "sharpe": 0.7931276306050795, "sharpe_excess": 0.7147750586582109, "max_drawdown": -0.30627292339293266, "total_return": 5.354672921392468, "turnover": 2.107786305218487, "n_trades": 956}, "benchmark": {"cagr": 0.13176318930558706, "ann_vol": 0.17306807649048894, "sharpe": 0.8021595710654481, "sharpe_excess": 0.7333161441993767, "max_drawdown": -0.36628595954413756, "total_return": 7.168420156672207, "turnover": 0.348158432566752, "n_trades": 1836}}
```
