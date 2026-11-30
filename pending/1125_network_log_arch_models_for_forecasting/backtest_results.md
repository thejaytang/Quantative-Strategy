# backtest_results — 1125_network_log_arch_models_for_forecasting

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C585；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1125_network_log_arch_models_for_forecasting && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:29:44 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1125_network_log_arch_models_for_forecasting/logs/run_20261129_152944.log
- 日志 sha256：0ba1863e587aac589bd5d0fa5a1e9c38df43a3ca857977611624afb0ed12ba34
- 全样本 n_trades：1539
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:27:00+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, forward ex-date distribution reinvestment at open
ROBUSTNESS: IS only, fixed default and alternatives
IS default: {"cagr": 0.11689014396625885, "ann_vol": 0.13492655740161508, "sharpe": 0.8870910747806697, "sharpe_excess": 0.8668995880601441, "max_drawdown": -0.18134775572327444, "total_return": 1.4860778811340616, "turnover": 0.7991665043461049, "n_trades": 891, "log_variance_mae": 0.6494494541868289, "log_variance_rmse": 0.8205502987806811}
IS correlation_sessions=45: {"cagr": 0.11666365549233881, "ann_vol": 0.13493694366782183, "sharpe": 0.8855295303536573, "sharpe_excess": 0.8653419009737725, "max_drawdown": -0.1812922429915238, "total_return": 1.4819277819241004, "turnover": 0.8074401000811908, "n_trades": 891, "log_variance_mae": 0.6457510152366226, "log_variance_rmse": 0.8173104997857854}
IS correlation_sessions=75: {"cagr": 0.11699667981785189, "ann_vol": 0.13491655446591783, "sharpe": 0.887853891338965, "sharpe_excess": 0.8676581091244896, "max_drawdown": -0.18178612017688023, "total_return": 1.4880321161316816, "turnover": 0.7805912077712992, "n_trades": 891, "log_variance_mae": 0.6489474178358449, "log_variance_rmse": 0.8190360911435288}
IS neighbors=2: {"cagr": 0.11638091240550419, "ann_vol": 0.13488759517695534, "sharpe": 0.8839265765130397, "sharpe_excess": 0.8637336551360069, "max_drawdown": -0.1819040896170886, "total_return": 1.4767554352944652, "turnover": 0.8740337527775649, "n_trades": 891, "log_variance_mae": 0.6460757761311832, "log_variance_rmse": 0.8163605621865466}
IS neighbors=4: {"cagr": 0.11702219309054862, "ann_vol": 0.13497342655694253, "sharpe": 0.8877060809732301, "sharpe_excess": 0.8675176289096924, "max_drawdown": -0.18129514825288495, "total_return": 1.4885003178241982, "turnover": 0.7691562543182194, "n_trades": 891, "log_variance_mae": 0.6491276729011175, "log_variance_rmse": 0.8206131230718124}
IS own_only: {"cagr": 0.11640657815485267, "ann_vol": 0.13487444081551986, "sharpe": 0.8841690921162446, "sharpe_excess": 0.8639730692378731, "max_drawdown": -0.1806392986453048, "total_return": 1.477224559253676, "turnover": 1.3372681776253157, "n_trades": 891, "log_variance_mae": 0.6557806301089265, "log_variance_rmse": 0.8302295213914742}
IS friction_x2: {"cagr": 0.11599800989887421, "ann_vol": 0.13493106308916833, "sharpe": 0.8811415075397928, "sharpe_excess": 0.8609571498748588, "max_drawdown": -0.18146759281401037, "total_return": 1.4697659256487485, "turnover": 0.7990028512497946, "n_trades": 891, "log_variance_mae": 0.6494494541868289, "log_variance_rmse": 0.8205502987806811}
OFFICIAL IS: {"cagr": 0.11689014396625885, "ann_vol": 0.13492655740161508, "sharpe": 0.8870910747806697, "sharpe_excess": 0.8668995880601441, "max_drawdown": -0.18134775572327444, "total_return": 1.4860778811340616, "turnover": 0.7991665043461049, "n_trades": 891}
BENCHMARK SPY IS: {"cagr": 0.12115581873073045, "ann_vol": 0.14424549220714017, "sharpe": 0.8652695849118148, "sharpe_excess": 0.8464187775970994, "max_drawdown": -0.19351847234803543, "total_return": 1.5653878529033451, "turnover": 0.12126601721977433, "n_trades": 1}
OFFICIAL OOS: {"cagr": 0.1418803267374953, "ann_vol": 0.1875502180178446, "sharpe": 0.8018273237545063, "sharpe_excess": 0.6808088672804692, "max_drawdown": -0.35936206349232325, "total_return": 1.214451829099381, "turnover": 0.7819856062446877, "n_trades": 648}
BENCHMARK SPY OOS: {"cagr": 0.17117016009039632, "ann_vol": 0.19829767681316135, "sharpe": 0.8966522579780062, "sharpe_excess": 0.7822463369554259, "max_drawdown": -0.3372273754869105, "total_return": 1.5773618058306398, "turnover": 0.0, "n_trades": 0}
OFFICIAL FULL: {"cagr": 0.12734569835970877, "ann_vol": 0.15919796330249783, "sharpe": 0.8330223686721864, "sharpe_excess": 0.7631858486122478, "max_drawdown": -0.35936206349232325, "total_return": 4.505299711160865, "turnover": 0.7919319376609015, "n_trades": 1539}
BENCHMARK SPY FULL: {"cagr": 0.1419502213195838, "ann_vol": 0.1691067874155052, "sharpe": 0.8700157003219122, "sharpe_excess": 0.8043083797125806, "max_drawdown": -0.3372273754869103, "total_return": 5.611932669214994, "turnover": 0.070203081915296, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1125_network_log_arch_models_for_forecasting", "data_range": {"data_start": "2009-01-02", "start": "2010-10-01", "is_end": "2018-12-31", "oos_start": "2019-01-02", "end": "2024-12-31"}, "is": {"cagr": 0.11689014396625885, "ann_vol": 0.13492655740161508, "sharpe": 0.8870910747806697, "sharpe_excess": 0.8668995880601441, "max_drawdown": -0.18134775572327444, "total_return": 1.4860778811340616, "turnover": 0.7991665043461049, "n_trades": 891}, "oos": {"cagr": 0.1418803267374953, "ann_vol": 0.1875502180178446, "sharpe": 0.8018273237545063, "sharpe_excess": 0.6808088672804692, "max_drawdown": -0.35936206349232325, "total_return": 1.214451829099381, "turnover": 0.7819856062446877, "n_trades": 648}, "full": {"cagr": 0.12734569835970877, "ann_vol": 0.15919796330249783, "sharpe": 0.8330223686721864, "sharpe_excess": 0.7631858486122478, "max_drawdown": -0.35936206349232325, "total_return": 4.505299711160865, "turnover": 0.7919319376609015, "n_trades": 1539}, "benchmark": {"cagr": 0.1419502213195838, "ann_vol": 0.1691067874155052, "sharpe": 0.8700157003219122, "sharpe_excess": 0.8043083797125806, "max_drawdown": -0.3372273754869103, "total_return": 5.611932669214994, "turnover": 0.070203081915296, "n_trades": 1}}
```
