# backtest_results — 1151_the_gt_score_a_robust_objective_function

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C613；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1151_the_gt_score_a_robust_objective_function && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:54:33 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1151_the_gt_score_a_robust_objective_function/logs/run_20261129_155433.log
- 日志 sha256：62de0cbb8e12a433230e985192e2376859f3f78a5cc6c77dedfd1cdd36e1a4d2
- 全样本 n_trades：512
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:51:06+00:00
PRICE_ADJUSTMENT: Yahoo Finance via yfinance auto_adjust total-return OHLC
ROBUSTNESS (IS only)
CASE signal_span=7
FIT 2015-01-01 | training 2010-12-02..2014-12-01 | fast=6 slow=22 loss=190.495678 exits=72
FIT 2016-01-01 | training 2011-12-02..2015-12-01 | fast=6 slow=22 loss=193.920269 exits=80
FIT 2017-01-01 | training 2012-12-03..2016-12-01 | fast=6 slow=26 loss=193.173390 exits=89
FIT 2018-01-01 | training 2013-12-02..2017-12-01 | fast=6 slow=26 loss=193.292027 exits=96
FIT 2019-01-01 | training 2014-12-02..2018-11-30 | fast=15 slow=22 loss=188.499332 exits=98
FIT 2020-01-01 | training 2015-12-02..2019-11-29 | fast=6 slow=48 loss=182.427729 exits=93
ROBUSTNESS signal_span=7 {"cagr": 0.056776132391717526, "ann_vol": 0.15112013693678059, "sharpe": 0.44081155509334763, "sharpe_excess": 0.3879291859873166, "max_drawdown": -0.21675558892910252, "total_return": 0.3925243742613027, "turnover": 14.87999645293443, "n_trades": 307}
CASE signal_span=11
FIT 2015-01-01 | training 2010-12-02..2014-12-01 | fast=6 slow=40 loss=191.158058 exits=83
FIT 2016-01-01 | training 2011-12-02..2015-12-01 | fast=6 slow=22 loss=194.502309 exits=85
FIT 2017-01-01 | training 2012-12-03..2016-12-01 | fast=18 slow=22 loss=193.209603 exits=92
FIT 2018-01-01 | training 2013-12-02..2017-12-01 | fast=9 slow=22 loss=193.404231 exits=103
FIT 2019-01-01 | training 2014-12-02..2018-11-30 | fast=9 slow=22 loss=188.590135 exits=98
FIT 2020-01-01 | training 2015-12-02..2019-11-29 | fast=6 slow=32 loss=182.929456 exits=95
ROBUSTNESS signal_span=11 {"cagr": 0.060907214265895515, "ann_vol": 0.14839984818251692, "sharpe": 0.4724307548733348, "sharpe_excess": 0.41864935566047273, "max_drawdown": -0.22186845777993913, "total_return": 0.42548457269693785, "turnover": 16.095011785895228, "n_trades": 324}
CASE cost_multiplier=2
FIT 2015-01-01 | training 2010-12-02..2014-12-01 | fast=6 slow=26 loss=192.161924 exits=81
FIT 2016-01-01 | training 2011-12-02..2015-12-01 | fast=9 slow=22 loss=194.963935 exits=85
FIT 2017-01-01 | training 2012-12-03..2016-12-01 | fast=6 slow=22 loss=194.076430 exits=92
FIT 2018-01-01 | training 2013-12-02..2017-12-01 | fast=6 slow=22 loss=194.071195 exits=99
FIT 2019-01-01 | training 2014-12-02..2018-11-30 | fast=9 slow=22 loss=189.176999 exits=94
FIT 2020-01-01 | training 2015-12-02..2019-11-29 | fast=9 slow=32 loss=185.742513 exits=97
ROBUSTNESS cost_multiplier=2 {"cagr": 0.056051810401756885, "ann_vol": 0.15028834878888167, "sharpe": 0.4378436120990006, "sharpe_excess": 0.38468345787747976, "max_drawdown": -0.21832865574342553, "total_return": 0.3868112737458378, "turnover": 15.428045926684659, "n_trades": 314}
OFFICIAL signal_span=9 commission_bps=2 slippage_bps=3
FIT 2015-01-01 | training 2010-12-02..2014-12-01 | fast=6 slow=26 loss=191.310505 exits=81
FIT 2016-01-01 | training 2011-12-02..2015-12-01 | fast=9 slow=22 loss=194.228591 exits=85
FIT 2017-01-01 | training 2012-12-03..2016-12-01 | fast=6 slow=22 loss=193.249738 exits=92
FIT 2018-01-01 | training 2013-12-02..2017-12-01 | fast=6 slow=22 loss=193.158184 exits=99
FIT 2019-01-01 | training 2014-12-02..2018-11-30 | fast=9 slow=22 loss=187.659324 exits=94
FIT 2020-01-01 | training 2015-12-02..2019-11-29 | fast=9 slow=32 loss=183.669516 exits=97
FIT 2021-01-01 | training 2016-12-02..2020-12-01 | fast=6 slow=22 loss=180.430769 exits=83
PARAM_COMBOS_TRIED: 625
IS: {"cagr": 0.06421104230131669, "ann_vol": 0.15026740563830357, "sharpe": 0.48911278917093065, "sharpe_excess": 0.4359548959513144, "max_drawdown": -0.21675558892910207, "total_return": 0.45230994805192726, "turnover": 15.433123633722865, "n_trades": 314}
OOS: {"cagr": 0.06324184825696832, "ann_vol": 0.13707811072375495, "sharpe": 0.5159813840221208, "sharpe_excess": 0.3116156531702616, "max_drawdown": -0.2368380160356962, "total_return": 0.2770596952171904, "turnover": 14.43046612739515, "n_trades": 198}
FULL: {"cagr": 0.06382379805925575, "ann_vol": 0.1451150652672416, "sharpe": 0.4988597656432292, "sharpe_excess": 0.38870012196857023, "max_drawdown": -0.2368380160356961, "total_return": 0.8546864996200938, "turnover": 15.03261854872312, "n_trades": 512}
BENCHMARK: {"cagr": 0.12967983909731773, "ann_vol": 0.17616586518919872, "sharpe": 0.7807682869892418, "sharpe_excess": 0.6898195019805462, "max_drawdown": -0.33717258826045604, "total_return": 2.3784167377045504, "turnover": 0.10010892804789974, "n_trades": 1}
BENCHMARK_IS: {"cagr": 0.1258427787216232, "ann_vol": 0.1833665601992353, "sharpe": 0.7387760616638415, "sharpe_excess": 0.6950391164854438, "max_drawdown": -0.33717258826045604, "total_return": 1.0354582673838193, "turnover": 0.16669362208372981, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.1354734178125907, "ann_vol": 0.1648381599768576, "sharpe": 0.8533752176633154, "sharpe_excess": 0.6831999074164571, "max_drawdown": -0.24496371769512082, "total_return": 0.6597818741068087, "turnover": 0.0, "n_trades": 0}
DATA_RANGE: 2015-01-02 to 2024-12-31
已回测
RESULTS_JSON: {"strategy": "1151_ the_gt_score_a_robust_objective_function", "data_range": ["2015-01-02", "2024-12-31"], "is": {"cagr": 0.06421104230131669, "ann_vol": 0.15026740563830357, "sharpe": 0.48911278917093065, "sharpe_excess": 0.4359548959513144, "max_drawdown": -0.21675558892910207, "total_return": 0.45230994805192726, "turnover": 15.433123633722865, "n_trades": 314}, "oos": {"cagr": 0.06324184825696832, "ann_vol": 0.13707811072375495, "sharpe": 0.5159813840221208, "sharpe_excess": 0.3116156531702616, "max_drawdown": -0.2368380160356962, "total_return": 0.2770596952171904, "turnover": 14.43046612739515, "n_trades": 198}, "full": {"cagr": 0.06382379805925575, "ann_vol": 0.1451150652672416, "sharpe": 0.4988597656432292, "sharpe_excess": 0.38870012196857023, "max_drawdown": -0.2368380160356961, "total_return": 0.8546864996200938, "turnover": 15.03261854872312, "n_trades": 512}, "benchmark": {"cagr": 0.12967983909731773, "ann_vol": 0.17616586518919872, "sharpe": 0.7807682869892418, "sharpe_excess": 0.6898195019805462, "max_drawdown": -0.33717258826045604, "total_return": 2.3784167377045504, "turnover": 0.10010892804789974, "n_trades": 1}}
```
