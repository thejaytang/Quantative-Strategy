# backtest_results — 1042_dissecting_multifractal_detrended_cross

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C473；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1042_dissecting_multifractal_detrended_cross && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:41:55 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1042_dissecting_multifractal_detrended_cross/logs/run_20261129_104155.log
- 日志 sha256：14d46473c4434df8f08ecb02d920694a800c4187166bd528ed7f46f040192175
- 全样本 n_trades：443
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:40:00+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with forward total-return reinvestment of Yahoo distributions at the ex-date open (yfinance auto_adjust=False)
ROBUSTNESS (IS only)
  default lookback=126 {"cagr": -0.04693920251225048, "ann_vol": 0.1121528042494674, "sharpe": -0.37147947698414674, "sharpe_excess": -0.4425572868236669, "max_drawdown": -0.4314337624276109, "total_return": -0.2504398481752158, "turnover": 5.332564128018243, "n_trades": 241}
  lookback=105 {"cagr": -0.009527801653009482, "ann_vol": 0.11154175918211588, "sharpe": -0.029968823942740207, "sharpe_excess": -0.10165335665890515, "max_drawdown": -0.22819646769182456, "total_return": -0.05578643019993246, "turnover": 5.844273812326516, "n_trades": 257}
  lookback=147 {"cagr": -0.026808510366352678, "ann_vol": 0.12328365203926707, "sharpe": -0.15779062511695413, "sharpe_excess": -0.22261455748832967, "max_drawdown": -0.4417620236346035, "total_return": -0.1503566808076482, "turnover": 5.373683469268521, "n_trades": 256}
  commission_bps=20 slippage_bps=20 {"cagr": -0.062157819972401995, "ann_vol": 0.11254089796304007, "sharpe": -0.5127821559679394, "sharpe_excess": -0.5835390093317183, "max_drawdown": -0.4567565523506435, "total_return": -0.31940435594039596, "turnover": 5.333393631350194, "n_trades": 241}
PARAM_COMBOS_TRIED: 4
LOOK_AHEAD_CHECK: shifted close signals; open sizing; forward ex-date reinvestment; IS prefix matched
IS: {"cagr": -0.04693920251225048, "ann_vol": 0.1121528042494674, "sharpe": -0.37147947698414674, "sharpe_excess": -0.4425572868236669, "max_drawdown": -0.4314337624276109, "total_return": -0.2504398481752158, "turnover": 5.332564128018243, "n_trades": 241}
OOS: {"cagr": 0.07013405935044359, "ann_vol": 0.07723598702569297, "sharpe": 0.9164674917427806, "sharpe_excess": 0.5194943255009755, "max_drawdown": -0.11232729002796005, "total_return": 0.4015443411176771, "turnover": 4.781893478906265, "n_trades": 202}
FULL: {"cagr": 0.004502193211124883, "ann_vol": 0.09791343510212824, "sharpe": 0.09556700972733216, "sharpe_excess": -0.09090959206174647, "max_drawdown": -0.4314337624276109, "total_return": 0.05054178911732832, "turnover": 5.082711754686525, "n_trades": 443}
BENCHMARK: {"cagr": 0.004956789011638207, "ann_vol": 0.21199536777941788, "sharpe": 0.13007002382355123, "sharpe_excess": 0.04391000530393264, "max_drawdown": -0.6262382312664214, "total_return": 0.055772010799175264, "turnover": 0.09101527539705416, "n_trades": 6}
RESULTS_JSON: {"strategy": "1042_dissecting_multifractal_detrended_cross", "data_range": {"start": "2015-01-02", "end": "2025-12-31"}, "is": {"cagr": -0.04693920251225048, "ann_vol": 0.1121528042494674, "sharpe": -0.37147947698414674, "sharpe_excess": -0.4425572868236669, "max_drawdown": -0.4314337624276109, "total_return": -0.2504398481752158, "turnover": 5.332564128018243, "n_trades": 241}, "oos": {"cagr": 0.07013405935044359, "ann_vol": 0.07723598702569297, "sharpe": 0.9164674917427806, "sharpe_excess": 0.5194943255009755, "max_drawdown": -0.11232729002796005, "total_return": 0.4015443411176771, "turnover": 4.781893478906265, "n_trades": 202}, "full": {"cagr": 0.004502193211124883, "ann_vol": 0.09791343510212824, "sharpe": 0.09556700972733216, "sharpe_excess": -0.09090959206174647, "max_drawdown": -0.4314337624276109, "total_return": 0.05054178911732832, "turnover": 5.082711754686525, "n_trades": 443}, "benchmark": {"cagr": 0.004956789011638207, "ann_vol": 0.21199536777941788, "sharpe": 0.13007002382355123, "sharpe_excess": 0.04391000530393264, "max_drawdown": -0.6262382312664214, "total_return": 0.055772010799175264, "turnover": 0.09101527539705416, "n_trades": 6}}
```
