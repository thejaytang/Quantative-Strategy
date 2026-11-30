# backtest_results — 670_high_dimensional_covariance_matrix_estim

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C247；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/670_high_dimensional_covariance_matrix_estim && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:04:05 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/670_high_dimensional_covariance_matrix_estim/logs/run_20261127_190405.log
- 日志 sha256：cd93f4fa75d5b95a192baf467675d9442812f67c64d07ae4aa9ec92b9ec58004
- 全样本 n_trades：2374
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
/workspace/investment-system/strategies/670_high_dimensional_covariance_matrix_estim/strategy.py:67: Pandas4Warning: The 'float_precision' argument is deprecated. Use the default float precision instead.
  bars = pd.read_csv(source, header=[0, 1], index_col=0, parse_dates=True,
DATA_FETCHED_AT: 2026-11-27T18:00:19+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized OHLC; total return from ex-date distributions and previous close
ROBUSTNESS (IS only)
window_70: {"cagr": 0.017907788130927305, "ann_vol": 0.025127323615981707, "sharpe": 0.7189629448485293, "sharpe_excess": 0.5911173247464608, "max_drawdown": -0.05889349046899761, "total_return": 0.13197465835027744, "turnover": 2.4672961807544764, "n_trades": 1349}
window_100: {"cagr": 0.017500099873368757, "ann_vol": 0.02476399368691168, "sharpe": 0.7129682622913094, "sharpe_excess": 0.5834282026052213, "max_drawdown": -0.05618480575408702, "total_return": 0.12881202980492334, "turnover": 1.7939176780554433, "n_trades": 1213}
hierarchy_only: {"cagr": 0.017421285594207303, "ann_vol": 0.024616246262891165, "sharpe": 0.7139504135217409, "sharpe_excess": 0.583340586601902, "max_drawdown": -0.05527404347911957, "total_return": 0.1282015046648013, "turnover": 2.178803264844534, "n_trades": 1051}
double_friction: {"cagr": 0.015921514965505423, "ann_vol": 0.02487819308721669, "sharpe": 0.6473952170429832, "sharpe_excess": 0.5187709868315209, "max_drawdown": -0.05713003678276596, "total_return": 0.11663751198596684, "turnover": 2.024056911739987, "n_trades": 1292}
IS: {"cagr": 0.017568162974461732, "ann_vol": 0.024838186745138508, "sharpe": 0.7136053392257959, "sharpe_excess": 0.5844325010069501, "max_drawdown": -0.05696490195562087, "total_return": 0.1293395000327302, "turnover": 2.0243107360182386, "n_trades": 1292}
BENCHMARK IS (monthly equal weight): {"cagr": 0.054202972646112624, "ann_vol": 0.08942208554624376, "sharpe": 0.6350857893699008, "sharpe_excess": 0.5993031186133262, "max_drawdown": -0.15930532078026982, "total_return": 0.4457918716206788, "turnover": 0.42455966553455604, "n_trades": 3528}
OOS: {"cagr": 0.020237069059956703, "ann_vol": 0.046046115234061775, "sharpe": 0.45820349937980004, "sharpe_excess": -0.09095408647579241, "max_drawdown": -0.1367997526583653, "total_return": 0.15018998187183263, "turnover": 2.2226741328168425, "n_trades": 1082}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.10355393489150688, "ann_vol": 0.13345341237186495, "sharpe": 0.8056054036882425, "sharpe_excess": 0.6159629093480956, "max_drawdown": -0.2758640593613447, "total_return": 0.9901035875163537, "turnover": 0.34843613982330973, "n_trades": 3528}
FULL: {"cagr": 0.01890174215269136, "ann_vol": 0.03698935665236842, "sharpe": 0.524788173203129, "sharpe_excess": 0.14031067843032738, "max_drawdown": -0.13679975265836564, "total_return": 0.29895497906979496, "turnover": 2.1234924344175408, "n_trades": 2374}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.07859623522332937, "ann_vol": 0.11358673989860706, "sharpe": 0.7232423700174515, "sharpe_excess": 0.5978356338879729, "max_drawdown": -0.2758640593613445, "total_return": 1.8772755905142668, "turnover": 0.38649790267893286, "n_trades": 7056}
PARAM_COMBOS_TRIED: 5
已回测
RESULTS_JSON: {"strategy": "670_ high_dimensional_covariance_matrix_estim", "data_range": {"start": "2012-01-03", "is_end": "2018-12-31", "oos_start": "2019-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.017568162974461732, "ann_vol": 0.024838186745138508, "sharpe": 0.7136053392257959, "sharpe_excess": 0.5844325010069501, "max_drawdown": -0.05696490195562087, "total_return": 0.1293395000327302, "turnover": 2.0243107360182386, "n_trades": 1292}, "oos": {"cagr": 0.020237069059956703, "ann_vol": 0.046046115234061775, "sharpe": 0.45820349937980004, "sharpe_excess": -0.09095408647579241, "max_drawdown": -0.1367997526583653, "total_return": 0.15018998187183263, "turnover": 2.2226741328168425, "n_trades": 1082}, "full": {"cagr": 0.01890174215269136, "ann_vol": 0.03698935665236842, "sharpe": 0.524788173203129, "sharpe_excess": 0.14031067843032738, "max_drawdown": -0.13679975265836564, "total_return": 0.29895497906979496, "turnover": 2.1234924344175408, "n_trades": 2374}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.07859623522332937, "ann_vol": 0.11358673989860706, "sharpe": 0.7232423700174515, "sharpe_excess": 0.5978356338879729, "max_drawdown": -0.2758640593613445, "total_return": 1.8772755905142668, "turnover": 0.38649790267893286, "n_trades": 7056, "is": {"cagr": 0.054202972646112624, "ann_vol": 0.08942208554624376, "sharpe": 0.6350857893699008, "sharpe_excess": 0.5993031186133262, "max_drawdown": -0.15930532078026982, "total_return": 0.4457918716206788, "turnover": 0.42455966553455604, "n_trades": 3528}, "oos": {"cagr": 0.10355393489150688, "ann_vol": 0.13345341237186495, "sharpe": 0.8056054036882425, "sharpe_excess": 0.6159629093480956, "max_drawdown": -0.2758640593613447, "total_return": 0.9901035875163537, "turnover": 0.34843613982330973, "n_trades": 3528}, "full": {"cagr": 0.07859623522332937, "ann_vol": 0.11358673989860706, "sharpe": 0.7232423700174515, "sharpe_excess": 0.5978356338879729, "max_drawdown": -0.2758640593613445, "total_return": 1.8772755905142668, "turnover": 0.38649790267893286, "n_trades": 7056}}}
```
