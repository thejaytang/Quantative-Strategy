# backtest_results — 1030_sample_average_approximation_for_portfol

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C457；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1030_sample_average_approximation_for_portfol && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 07:14:44 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1030_sample_average_approximation_for_portfol/logs/run_20261129_071444.log
- 日志 sha256：b527ff9a4c596703ae1509f9ddea5da71d6832eed0262424e37c51dfebf7c8dd
- 全样本 n_trades：664
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T04:43:08+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized OHLC, ex-date distributions added explicitly
ROBUSTNESS (IS only)
  tighter_cvar {"cagr": 0.07738989615082725, "ann_vol": 0.10438403068337061, "sharpe": 0.766481577117283, "sharpe_excess": 0.74594929857419, "max_drawdown": -0.13189183285908057, "total_return": 1.145047021365957, "turnover": 3.997526582415227, "n_trades": 432, "mean_close_cash_weight": 0.08425175333294384, "risk_cap_binding_rebalances": 92, "scheduled_rebalances": 123}
  looser_cvar {"cagr": 0.07601907351082038, "ann_vol": 0.12756280070183326, "sharpe": 0.6383336041123031, "sharpe_excess": 0.6214190765931816, "max_drawdown": -0.1711950914905035, "total_return": 1.1172682269720164, "turnover": 3.819721325530305, "n_trades": 410, "mean_close_cash_weight": 0.03793251968113019, "risk_cap_binding_rebalances": 34, "scheduled_rebalances": 123}
  longer_window {"cagr": 0.08475993361174838, "ann_vol": 0.11777892577722032, "sharpe": 0.7498327987533892, "sharpe_excess": 0.731389769307334, "max_drawdown": -0.1676667991300803, "total_return": 1.3001127683973834, "turnover": 2.8438962317121, "n_trades": 419, "mean_close_cash_weight": 0.03707578666601836, "risk_cap_binding_rebalances": 75, "scheduled_rebalances": 123}
  double_friction {"cagr": 0.07579134746226135, "ann_vol": 0.11845043250202825, "sharpe": 0.6761783959871112, "sharpe_excess": 0.6580756806650283, "max_drawdown": -0.16436442928610506, "total_return": 1.112685085377699, "turnover": 3.9583576345256204, "n_trades": 423, "mean_close_cash_weight": 0.05088163806128779, "risk_cap_binding_rebalances": 70, "scheduled_rebalances": 123}
Data range: 2008-10-01 to 2025-12-31
IS: {"cagr": 0.07792258860900358, "ann_vol": 0.11843769676736914, "sharpe": 0.6929527715512672, "sharpe_excess": 0.6748339713830438, "max_drawdown": -0.159194141187745, "total_return": 1.1559300978872167, "turnover": 3.9588054603057974, "n_trades": 423}
OOS: {"cagr": 0.10471904301659185, "ann_vol": 0.11977669871996804, "sharpe": 0.891495112727529, "sharpe_excess": 0.6807735317135166, "max_drawdown": -0.23191044377894288, "total_return": 1.0048244288821224, "turnover": 3.57988224672108, "n_trades": 241}
FULL: {"cagr": 0.0887101023454977, "ann_vol": 0.11897120372665713, "sharpe": 0.7740680883002851, "sharpe_excess": 0.6773270979995487, "max_drawdown": -0.23191044377894343, "total_return": 3.322261327206534, "turnover": 3.8051407469626866, "n_trades": 664}
BENCHMARK: {"name": "Same ETFs, monthly equal weight", "is": {"cagr": 0.09525695990618832, "ann_vol": 0.12074671660110242, "sharpe": 0.8140380424187049, "sharpe_excess": 0.7937313080187081, "max_drawdown": -0.24168112972396683, "total_return": 1.538451047940622, "turnover": 0.4374202524562751, "n_trades": 615}, "oos": {"cagr": 0.13973583212880736, "ann_vol": 0.13892114975500872, "sharpe": 1.0112840138668413, "sharpe_excess": 0.8291637070502424, "max_drawdown": -0.26044784083637385, "total_return": 1.493031476433003, "turnover": 0.34797083786911065, "n_trades": 420}, "full": {"cagr": 0.11308132600575949, "ann_vol": 0.12841842030011183, "sharpe": 0.8986583940203949, "sharpe_excess": 0.8075148262528704, "max_drawdown": -0.26044784083637473, "total_return": 5.328438363900321, "turnover": 0.4011458354808351, "n_trades": 1035}}
OFFICIAL_DIAGNOSTICS: {"mean_close_cash_weight": 0.1136124995781193, "risk_cap_binding_rebalances": 111, "scheduled_rebalances": 207}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "1030_ sample_average_approximation_for_portfol", "data_range": "2008-10-01 to 2025-12-31", "is": {"cagr": 0.07792258860900358, "ann_vol": 0.11843769676736914, "sharpe": 0.6929527715512672, "sharpe_excess": 0.6748339713830438, "max_drawdown": -0.159194141187745, "total_return": 1.1559300978872167, "turnover": 3.9588054603057974, "n_trades": 423}, "oos": {"cagr": 0.10471904301659185, "ann_vol": 0.11977669871996804, "sharpe": 0.891495112727529, "sharpe_excess": 0.6807735317135166, "max_drawdown": -0.23191044377894288, "total_return": 1.0048244288821224, "turnover": 3.57988224672108, "n_trades": 241}, "full": {"cagr": 0.0887101023454977, "ann_vol": 0.11897120372665713, "sharpe": 0.7740680883002851, "sharpe_excess": 0.6773270979995487, "max_drawdown": -0.23191044377894343, "total_return": 3.322261327206534, "turnover": 3.8051407469626866, "n_trades": 664}, "benchmark": {"name": "Same ETFs, monthly equal weight", "is": {"cagr": 0.09525695990618832, "ann_vol": 0.12074671660110242, "sharpe": 0.8140380424187049, "sharpe_excess": 0.7937313080187081, "max_drawdown": -0.24168112972396683, "total_return": 1.538451047940622, "turnover": 0.4374202524562751, "n_trades": 615}, "oos": {"cagr": 0.13973583212880736, "ann_vol": 0.13892114975500872, "sharpe": 1.0112840138668413, "sharpe_excess": 0.8291637070502424, "max_drawdown": -0.26044784083637385, "total_return": 1.493031476433003, "turnover": 0.34797083786911065, "n_trades": 420}, "full": {"cagr": 0.11308132600575949, "ann_vol": 0.12841842030011183, "sharpe": 0.8986583940203949, "sharpe_excess": 0.8075148262528704, "max_drawdown": -0.26044784083637473, "total_return": 5.328438363900321, "turnover": 0.4011458354808351, "n_trades": 1035}}}
```
