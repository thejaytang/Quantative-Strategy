# backtest_results — 928_portfolio_optimization_rules_beyond_the

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C357；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/928_portfolio_optimization_rules_beyond_the && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:26:25 CET；耗时：3s；退出码：0
- 日志路径：/workspace/investment-system/strategies/928_portfolio_optimization_rules_beyond_the/logs/run_20261128_062625.log
- 日志 sha256：1511d68ff3053917318f6d8df86615d02ea1650c4234946c63e1010f8ecbd405
- 全样本 n_trades：1131
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:16:55+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open and Close (yfinance auto_adjust=False), with explicit ex-date cash distributions
ROBUSTNESS (IS only)
  risk_aversion=3.0: {"cagr": 0.08474795508252964, "ann_vol": 0.18395616811923324, "sharpe": 0.5343084627223186, "sharpe_excess": 0.5279178875532304, "max_drawdown": -0.43308104700204797, "total_return": 0.9966187295945816, "turnover": 3.8950432804354693, "n_trades": 570}
  risk_aversion=7.0: {"cagr": 0.07747500106704752, "ann_vol": 0.1726802338852386, "sharpe": 0.5185637059171205, "sharpe_excess": 0.5117859397462722, "max_drawdown": -0.4218921828024158, "total_return": 0.8856505973169777, "turnover": 3.7065289627048434, "n_trades": 562}
  uncertainty_multiplier=0.75: {"cagr": 0.07386873348530942, "ann_vol": 0.17585885068192714, "sharpe": 0.49329244949862006, "sharpe_excess": 0.48681886661296164, "max_drawdown": -0.42286084209622765, "total_return": 0.832673840623213, "turnover": 4.4036902491647405, "n_trades": 519}
  uncertainty_multiplier=1.25: {"cagr": 0.08467869788988103, "ann_vol": 0.18021802933102687, "sharpe": 0.5412881029586151, "sharpe_excess": 0.5346746830235355, "max_drawdown": -0.4368029092974831, "total_return": 0.9955354361096114, "turnover": 3.242794844526217, "n_trades": 610}
  cost_bps=15, slippage_bps=15: {"cagr": 0.07198903685613245, "ann_vol": 0.1772025147568164, "sharpe": 0.48098977392422304, "sharpe_excess": 0.47463978941520824, "max_drawdown": -0.43569326099272365, "total_return": 0.8055849370874457, "turnover": 3.729811739040817, "n_trades": 564}
Strategy IS: {"cagr": 0.08004161806780052, "ann_vol": 0.17707910697110524, "sharpe": 0.5234735146097174, "sharpe_excess": 0.5168485218989081, "max_drawdown": -0.4314438074594177, "total_return": 0.9241732461261509, "turnover": 3.737185852802282, "n_trades": 564}
Strategy OOS: {"cagr": 0.11255399036151537, "ann_vol": 0.17670623214164816, "sharpe": 0.6922824703861615, "sharpe_excess": 0.5656539760177268, "max_drawdown": -0.3081107130873528, "total_return": 1.604875544383118, "turnover": 5.345390113071284, "n_trades": 567}
Strategy FULL: {"cagr": 0.09662029324827093, "ann_vol": 0.1768700587218578, "sharpe": 0.6101494168357652, "sharpe_excess": 0.5418724222255201, "max_drawdown": -0.4314438074594177, "total_return": 4.01223183199025, "turnover": 4.563198122722465, "n_trades": 1131}
Equal-weight benchmark IS: {"cagr": 0.08960662619619608, "ann_vol": 0.20552057983286134, "sharpe": 0.5205230432589218, "sharpe_excess": 0.5150144325334644, "max_drawdown": -0.4725174380861228, "total_return": 1.0739235966749288, "turnover": 0.39599923221369737, "n_trades": 918}
Equal-weight benchmark OOS: {"cagr": 0.12436347085346533, "ann_vol": 0.17466402919646534, "sharpe": 0.7589675835282121, "sharpe_excess": 0.6308593238349741, "max_drawdown": -0.3662859595441378, "total_return": 1.8638382310363846, "turnover": 0.3127365320760783, "n_trades": 972}
Equal-weight benchmark FULL: {"cagr": 0.10732223759792503, "ann_vol": 0.1902778030502553, "sharpe": 0.6312867291158766, "sharpe_excess": 0.5677432962467656, "max_drawdown": -0.4725174380861228, "total_return": 4.939381684406234, "turnover": 0.35323351293320365, "n_trades": 1890}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "928_ portfolio_optimization_rules_beyond_the", "data_range": ["2008-07-01", "2025-12-31"], "is": {"cagr": 0.08004161806780052, "ann_vol": 0.17707910697110524, "sharpe": 0.5234735146097174, "sharpe_excess": 0.5168485218989081, "max_drawdown": -0.4314438074594177, "total_return": 0.9241732461261509, "turnover": 3.737185852802282, "n_trades": 564}, "oos": {"cagr": 0.11255399036151537, "ann_vol": 0.17670623214164816, "sharpe": 0.6922824703861615, "sharpe_excess": 0.5656539760177268, "max_drawdown": -0.3081107130873528, "total_return": 1.604875544383118, "turnover": 5.345390113071284, "n_trades": 567}, "full": {"cagr": 0.09662029324827093, "ann_vol": 0.1768700587218578, "sharpe": 0.6101494168357652, "sharpe_excess": 0.5418724222255201, "max_drawdown": -0.4314438074594177, "total_return": 4.01223183199025, "turnover": 4.563198122722465, "n_trades": 1131}, "benchmark": {"cagr": 0.10732223759792503, "ann_vol": 0.1902778030502553, "sharpe": 0.6312867291158766, "sharpe_excess": 0.5677432962467656, "max_drawdown": -0.4725174380861228, "total_return": 4.939381684406234, "turnover": 0.35323351293320365, "n_trades": 1890}}
```
