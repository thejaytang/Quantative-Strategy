# backtest_results — 783_the_mean_variance_portfolio_selection_ba

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C319；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/783_the_mean_variance_portfolio_selection_ba && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:50:42 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/783_the_mean_variance_portfolio_selection_ba/logs/run_20261127_195042.log
- 日志 sha256：c468f511356c379ba7cf7e127739e6a9a6438476cf6d915bc408be4074a2715b
- 全样本 n_trades：315
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:46:46+00:00
DATA_FETCHED_AT_BY_TICKER: {"SPY": "2026-11-27T18:46:45+00:00", "SHY": "2026-11-27T18:46:46+00:00", "BIL": "2026-11-27T18:46:46+00:00"}
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-restated Open/Close; ex-date cash distributions incorporated explicitly
LOOK_AHEAD_AUDIT: lag, opening sizes, ex-date events, split basis and IS prefix checked
ROBUSTNESS (IS ONLY)
  default {"cagr": 0.11272315299530344, "ann_vol": 0.1653356051444605, "sharpe": 0.7291734810164548, "sharpe_excess": 0.6476833346417025, "max_drawdown": -0.3368918857462416, "total_return": 2.119318303167716, "turnover": 1.5476211712753112, "n_trades": 299}
  mle_window=210 {"cagr": 0.12208223770895477, "ann_vol": 0.16818520432593284, "sharpe": 0.7694700583227119, "sharpe_excess": 0.6893271368691982, "max_drawdown": -0.3368918857462416, "total_return": 2.4103788441938625, "turnover": 0.980296969139965, "n_trades": 201}
  mle_window=294 {"cagr": 0.10054577945891774, "ann_vol": 0.16397753890559127, "sharpe": 0.6667157183996161, "sharpe_excess": 0.584572528552624, "max_drawdown": -0.33677559149431, "total_return": 1.7743383286015684, "turnover": 1.446029717708138, "n_trades": 335}
  risk_aversion=1.2 {"cagr": 0.11644823483360867, "ann_vol": 0.1662729171323934, "sharpe": 0.7461079448340666, "sharpe_excess": 0.6650806679656871, "max_drawdown": -0.3368918857462415, "total_return": 2.2323543568863906, "turnover": 1.318341746728454, "n_trades": 269}
  risk_aversion=1.6 {"cagr": 0.10925239300562373, "ann_vol": 0.16439331741751964, "sharpe": 0.7133960925361299, "sharpe_excess": 0.6314369018292232, "max_drawdown": -0.3368918857462415, "total_return": 2.017235609834524, "turnover": 1.674831234893557, "n_trades": 318}
  friction_x2 {"cagr": 0.11195782856704861, "ann_vol": 0.16535063913359463, "sharpe": 0.724959317682411, "sharpe_excess": 0.6434775513913802, "max_drawdown": -0.3368918857462414, "total_return": 2.0965432598612455, "turnover": 1.542418590012401, "n_trades": 297}
  paper_A_plus_N_volatility=0.1 {"cagr": 0.1299574872213196, "ann_vol": 0.17203477839906442, "sharpe": 0.7967465201106356, "sharpe_excess": 0.7184677429118936, "max_drawdown": -0.3368918857462413, "total_return": 2.6741215706720505, "turnover": 0.11090697572148678, "n_trades": 43}
PARAM_COMBOS_COMPLETED: 7
PARAM_COMBOS_TRIED: 8
IS: {"cagr": 0.11272315299530344, "ann_vol": 0.1653356051444605, "sharpe": 0.7291734810164548, "sharpe_excess": 0.6476833346417025, "max_drawdown": -0.3368918857462416, "total_return": 2.119318303167716, "turnover": 1.5476211712753112, "n_trades": 299}
OOS: {"cagr": 0.16057262546391216, "ann_vol": 0.1617579622349384, "sharpe": 1.0010177491622896, "sharpe_excess": 0.7525190331221484, "max_drawdown": -0.1872220042430739, "total_return": 0.37833078759648164, "turnover": 0.39557379383206226, "n_trades": 16}
FULL: {"cagr": 0.12063435829513569, "ann_vol": 0.16471712120857745, "sharpe": 0.7741672943991253, "sharpe_excess": 0.6651009388790806, "max_drawdown": -0.3368918857462416, "total_return": 3.299452453569274, "turnover": 1.3537687616218608, "n_trades": 315}
BENCHMARK SPY IS: {"cagr": 0.12991729354841342, "ann_vol": 0.17206706813386938, "sharpe": 0.7964230003931568, "sharpe_excess": 0.7181590841235499, "max_drawdown": -0.3368918857462413, "total_return": 2.6727298357016833, "turnover": 0.1108715748456138, "n_trades": 43}
BENCHMARK SPY OOS: {"cagr": 0.1590447408218738, "ann_vol": 0.16212245359393584, "sharpe": 0.9910023276414617, "sharpe_excess": 0.7430679317617344, "max_drawdown": -0.18722200424307522, "total_return": 0.3744238113498779, "turnover": 0.010359587331993176, "n_trades": 8}
BENCHMARK SPY FULL: {"cagr": 0.1347667727800319, "ann_vol": 0.17041081705547553, "sharpe": 0.8274920126297411, "sharpe_excess": 0.7220895228781347, "max_drawdown": -0.3368918857462413, "total_return": 4.0478873388435135, "turnover": 0.09395864976972412, "n_trades": 51}
RESULTS_JSON: {"strategy": "783_the_mean_variance_portfolio_selection_ba", "data_range": {"start": "2014-01-02", "is_end": "2024-08-30", "oos_start": "2024-09-03", "end": "2026-10-30"}, "is": {"cagr": 0.11272315299530344, "ann_vol": 0.1653356051444605, "sharpe": 0.7291734810164548, "sharpe_excess": 0.6476833346417025, "max_drawdown": -0.3368918857462416, "total_return": 2.119318303167716, "turnover": 1.5476211712753112, "n_trades": 299}, "oos": {"cagr": 0.16057262546391216, "ann_vol": 0.1617579622349384, "sharpe": 1.0010177491622896, "sharpe_excess": 0.7525190331221484, "max_drawdown": -0.1872220042430739, "total_return": 0.37833078759648164, "turnover": 0.39557379383206226, "n_trades": 16}, "full": {"cagr": 0.12063435829513569, "ann_vol": 0.16471712120857745, "sharpe": 0.7741672943991253, "sharpe_excess": 0.6651009388790806, "max_drawdown": -0.3368918857462416, "total_return": 3.299452453569274, "turnover": 1.3537687616218608, "n_trades": 315}, "benchmark": {"name": "SPY buy and hold, with modeled cash reinvestment", "cagr": 0.1347667727800319, "ann_vol": 0.17041081705547553, "sharpe": 0.8274920126297411, "sharpe_excess": 0.7220895228781347, "max_drawdown": -0.3368918857462413, "total_return": 4.0478873388435135, "turnover": 0.09395864976972412, "n_trades": 51, "is": {"cagr": 0.12991729354841342, "ann_vol": 0.17206706813386938, "sharpe": 0.7964230003931568, "sharpe_excess": 0.7181590841235499, "max_drawdown": -0.3368918857462413, "total_return": 2.6727298357016833, "turnover": 0.1108715748456138, "n_trades": 43}, "oos": {"cagr": 0.1590447408218738, "ann_vol": 0.16212245359393584, "sharpe": 0.9910023276414617, "sharpe_excess": 0.7430679317617344, "max_drawdown": -0.18722200424307522, "total_return": 0.3744238113498779, "turnover": 0.010359587331993176, "n_trades": 8}, "full": {"cagr": 0.1347667727800319, "ann_vol": 0.17041081705547553, "sharpe": 0.8274920126297411, "sharpe_excess": 0.7220895228781347, "max_drawdown": -0.3368918857462413, "total_return": 4.0478873388435135, "turnover": 0.09395864976972412, "n_trades": 51}}}
```
