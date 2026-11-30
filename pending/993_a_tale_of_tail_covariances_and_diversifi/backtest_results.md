# backtest_results — 993_a_tale_of_tail_covariances_and_diversifi

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C407；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/993_a_tale_of_tail_covariances_and_diversifi && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 20:05:19 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/993_a_tale_of_tail_covariances_and_diversifi/logs/run_20261128_200519.log
- 日志 sha256：79292d167d6978b8433d715395f5d49c5b8933a436eeffbc40a7a61e4f65bb7b
- 全样本 n_trades：725
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T18:11:22.737208+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC (auto_adjust=False); ex-date distributions in total-return ratios
ROBUSTNESS (IS only)
lookback_189: {"cagr": 0.023650379780222996, "ann_vol": 0.05881474966329822, "sharpe": 0.426845458587608, "sharpe_excess": 0.3502197746140389, "max_drawdown": -0.10233217385632376, "total_return": 0.0979089445467698, "turnover": 2.4318295145106363, "n_trades": 278, "bottom_5pct_mean": -0.00852075032503047, "top_5pct_mean": 0.008000835336168879}
lookback_315: {"cagr": 0.020658076325733354, "ann_vol": 0.05979890560231903, "sharpe": 0.3718350088322824, "sharpe_excess": 0.2964242459444887, "max_drawdown": -0.11323421646603538, "total_return": 0.08514023477534449, "turnover": 1.8935572695574827, "n_trades": 271, "bottom_5pct_mean": -0.008703124318003342, "top_5pct_mean": 0.00806041779275377}
minimum_variance: {"cagr": 0.02846745031234099, "ann_vol": 0.055611304059481934, "sharpe": 0.5325783829389668, "sharpe_excess": 0.45117213042290305, "max_drawdown": -0.08936700361720185, "total_return": 0.11870049517756098, "turnover": 1.2978680823585163, "n_trades": 329, "bottom_5pct_mean": -0.008104539375066349, "top_5pct_mean": 0.0073047547874989195}
double_friction: {"cagr": 0.011608879629170232, "ann_vol": 0.06029346608347956, "sharpe": 0.22156622393319203, "sharpe_excess": 0.14672165785981006, "max_drawdown": -0.11391842264469643, "total_return": 0.04720242644092032, "turnover": 2.18222210839277, "n_trades": 267, "bottom_5pct_mean": -0.008782240968151753, "top_5pct_mean": 0.008152326282897034}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.013819640598035088, "ann_vol": 0.0602295588370124, "sharpe": 0.25798357842742553, "sharpe_excess": 0.18309172066141202, "max_drawdown": -0.1124564184827741, "total_return": 0.05637751440225203, "turnover": 2.1827972949889123, "n_trades": 267}
OOS: {"cagr": 0.04798753365219399, "ann_vol": 0.08601177189445243, "sharpe": 0.5880321772563358, "sharpe_excess": 0.2954115029775535, "max_drawdown": -0.19434933675852706, "total_return": 0.4036496827151925, "turnover": 1.4725461241834261, "n_trades": 458}
FULL: {"cagr": 0.03569955594741514, "ann_vol": 0.07781872316053405, "sharpe": 0.48972260130617784, "sharpe_excess": 0.2607804972790655, "max_drawdown": -0.19434933675852617, "total_return": 0.4827839629182078, "turnover": 1.7252750743605016, "n_trades": 725}
BENCHMARK: {"name": "monthly_equal_weight", "cagr": 0.06725766912491249, "ann_vol": 0.10830317245871543, "sharpe": 0.6554231429050711, "sharpe_excess": 0.4907828055206419, "max_drawdown": -0.22989308804372743, "total_return": 1.0771532971230422, "turnover": 0.4057962339205285, "n_trades": 1215}
TAIL IS: {"bottom_5pct_mean": -0.008768185432467011, "top_5pct_mean": 0.008157496662770436}
TAIL OOS: {"bottom_5pct_mean": -0.012486184921676625, "top_5pct_mean": 0.011745904590623942}
TAIL FULL: {"bottom_5pct_mean": -0.011399712220000762, "top_5pct_mean": 0.010753066458736154}
TAIL BENCHMARK: {"bottom_5pct_mean": -0.01591420130135787, "top_5pct_mean": 0.014554604795672941}
RESULTS_JSON: {"strategy": "993_a_tale_of_tail_covariances_and_diversifi", "data_range": {"start": "2014-10-01", "end": "2025-12-31"}, "is": {"cagr": 0.013819640598035088, "ann_vol": 0.0602295588370124, "sharpe": 0.25798357842742553, "sharpe_excess": 0.18309172066141202, "max_drawdown": -0.1124564184827741, "total_return": 0.05637751440225203, "turnover": 2.1827972949889123, "n_trades": 267}, "oos": {"cagr": 0.04798753365219399, "ann_vol": 0.08601177189445243, "sharpe": 0.5880321772563358, "sharpe_excess": 0.2954115029775535, "max_drawdown": -0.19434933675852706, "total_return": 0.4036496827151925, "turnover": 1.4725461241834261, "n_trades": 458}, "full": {"cagr": 0.03569955594741514, "ann_vol": 0.07781872316053405, "sharpe": 0.48972260130617784, "sharpe_excess": 0.2607804972790655, "max_drawdown": -0.19434933675852617, "total_return": 0.4827839629182078, "turnover": 1.7252750743605016, "n_trades": 725}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.06725766912491249, "ann_vol": 0.10830317245871543, "sharpe": 0.6554231429050711, "sharpe_excess": 0.4907828055206419, "max_drawdown": -0.22989308804372743, "total_return": 1.0771532971230422, "turnover": 0.4057962339205285, "n_trades": 1215}}
```
