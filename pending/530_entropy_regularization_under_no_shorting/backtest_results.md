# backtest_results — 530_entropy_regularization_under_no_shorting

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C157；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/530_entropy_regularization_under_no_shorting && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:15:18 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/530_entropy_regularization_under_no_shorting/logs/run_20261127_091518.log
- 日志 sha256：f5ecf7150fb2f5d246e22c000c404261df88bb300789f955988a52bf72fbdfeb
- 全样本 n_trades：1020
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:12:41+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True total-return adjusted close (USD)
ROBUSTNESS: fixed in-sample-only alternatives
ROBUSTNESS_IS lower_entropy {"model": {"entropy_strength": 0.04}}: {"cagr": 0.0829526976845687, "ann_vol": 0.11114750694461854, "sharpe": 0.7727601154220506, "sharpe_excess": 0.7653218596411779, "max_drawdown": -0.15706566448042214, "total_return": 1.046790391871014, "turnover": 3.85829152790986, "n_trades": 540}
ROBUSTNESS_IS higher_entropy {"model": {"entropy_strength": 0.06}}: {"cagr": 0.07970581767352702, "ann_vol": 0.10526624213418596, "sharpe": 0.7813252141456013, "sharpe_excess": 0.7734221082948781, "max_drawdown": -0.14792150831737028, "total_return": 0.9922896539735298, "turnover": 3.3866514701480006, "n_trades": 540}
ROBUSTNESS_IS lower_risk_aversion {"model": {"risk_aversion": 4.0}}: {"cagr": 0.08369249035054471, "ann_vol": 0.11290704367576603, "sharpe": 0.7684992727594563, "sharpe_excess": 0.7611451094830045, "max_drawdown": -0.1556827169611118, "total_return": 1.0593920235742607, "turnover": 3.747726438249809, "n_trades": 540}
ROBUSTNESS_IS higher_risk_aversion {"model": {"risk_aversion": 6.0}}: {"cagr": 0.07916175709997031, "ann_vol": 0.104178829694916, "sharpe": 0.78355796199128, "sharpe_excess": 0.7756095154001119, "max_drawdown": -0.14911520753419039, "total_return": 0.9832845641516264, "turnover": 3.495888971744047, "n_trades": 540}
ROBUSTNESS_IS higher_cost {"execution": {"cost_bps": 10.0}}: {"cagr": 0.07925587845456827, "ann_vol": 0.10805883857425735, "sharpe": 0.7600454130903525, "sharpe_excess": 0.7523929827733299, "max_drawdown": -0.15310608924741376, "total_return": 0.9848398334904755, "turnover": 3.612111620858179, "n_trades": 540}
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.08120738217372891, "ann_vol": 0.1080673671960026, "sharpe": 0.7767156194359226, "sharpe_excess": 0.7690420388215778, "max_drawdown": -0.15211010554948112, "total_return": 1.0173318341065043, "turnover": 3.6124931657710704, "n_trades": 540}
BENCHMARK EQUAL_WEIGHT IS: {"cagr": 0.09027438228753737, "ann_vol": 0.09136561558961556, "sharpe": 0.991774912486489, "sharpe_excess": 0.9816894713471341, "max_drawdown": -0.15431330888926387, "total_return": 1.1745801285613178, "turnover": 0.45358681777067417, "n_trades": 540}
OOS: {"cagr": 0.11139697261400294, "ann_vol": 0.1292812351353829, "sharpe": 0.881863202211651, "sharpe_excess": 0.6943204346863596, "max_drawdown": -0.2694277445793969, "total_return": 1.3229698456653636, "turnover": 3.6385590361953777, "n_trades": 480}
BENCHMARK EQUAL_WEIGHT OOS: {"cagr": 0.07283954408544036, "ann_vol": 0.09842384388677447, "sharpe": 0.7636971323596673, "sharpe_excess": 0.5169998918637733, "max_drawdown": -0.23678388951877005, "total_return": 0.7525577378684674, "turnover": 0.2974261686778006, "n_trades": 480}
FULL: {"cagr": 0.0953019979750287, "ann_vol": 0.1185077634052279, "sharpe": 0.8276239816311723, "sharpe_excess": 0.7278024871432536, "max_drawdown": -0.2694277445793961, "total_return": 3.6862010193302117, "turnover": 3.6247519275632314, "n_trades": 1020}
BENCHMARK EQUAL_WEIGHT FULL: {"cagr": 0.08203977562232079, "ann_vol": 0.09474067431573516, "sharpe": 0.8797582051571381, "sharpe_excess": 0.7543142264306503, "max_drawdown": -0.23678388951876872, "total_return": 2.811077230925158, "turnover": 0.380144566759035, "n_trades": 1020}
RESULTS_JSON: {"strategy": "530_entropy_regularization_under_no_shorting", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08120738217372891, "ann_vol": 0.1080673671960026, "sharpe": 0.7767156194359226, "sharpe_excess": 0.7690420388215778, "max_drawdown": -0.15211010554948112, "total_return": 1.0173318341065043, "turnover": 3.6124931657710704, "n_trades": 540}, "oos": {"cagr": 0.11139697261400294, "ann_vol": 0.1292812351353829, "sharpe": 0.881863202211651, "sharpe_excess": 0.6943204346863596, "max_drawdown": -0.2694277445793969, "total_return": 1.3229698456653636, "turnover": 3.6385590361953777, "n_trades": 480}, "full": {"cagr": 0.0953019979750287, "ann_vol": 0.1185077634052279, "sharpe": 0.8276239816311723, "sharpe_excess": 0.7278024871432536, "max_drawdown": -0.2694277445793961, "total_return": 3.6862010193302117, "turnover": 3.6247519275632314, "n_trades": 1020}, "benchmark": {"name": "equal_weight_same_etfs_monthly", "is": {"cagr": 0.09027438228753737, "ann_vol": 0.09136561558961556, "sharpe": 0.991774912486489, "sharpe_excess": 0.9816894713471341, "max_drawdown": -0.15431330888926387, "total_return": 1.1745801285613178, "turnover": 0.45358681777067417, "n_trades": 540}, "oos": {"cagr": 0.07283954408544036, "ann_vol": 0.09842384388677447, "sharpe": 0.7636971323596673, "sharpe_excess": 0.5169998918637733, "max_drawdown": -0.23678388951877005, "total_return": 0.7525577378684674, "turnover": 0.2974261686778006, "n_trades": 480}, "full": {"cagr": 0.08203977562232079, "ann_vol": 0.09474067431573516, "sharpe": 0.8797582051571381, "sharpe_excess": 0.7543142264306503, "max_drawdown": -0.23678388951876872, "total_return": 2.811077230925158, "turnover": 0.380144566759035, "n_trades": 1020}}}
```
