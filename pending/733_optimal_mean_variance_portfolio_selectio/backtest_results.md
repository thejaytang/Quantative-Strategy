# backtest_results — 733_optimal_mean_variance_portfolio_selectio

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C290；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/733_optimal_mean_variance_portfolio_selectio && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:31:53 CET；耗时：44s；退出码：0
- 日志路径：/workspace/investment-system/strategies/733_optimal_mean_variance_portfolio_selectio/logs/run_20261127_193153.log
- 日志 sha256：5c725e9bed78edb0d8c0e7b5a458e453b3dadae8e0987cbfb48c29fad7fd6456
- 全样本 n_trades：513
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:25:39+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and distribution-adjusted Open/Close ratios
ROBUSTNESS: in-sample only, one input change per run
  lookback_210: {"cagr": 0.037280738207004616, "ann_vol": 0.08597989317605471, "sharpe": 0.4687589443723933, "sharpe_excess": 0.4593407779650731, "max_drawdown": -0.20529661238999097, "total_return": 0.4068229027475654, "turnover": 6.087224196844822, "n_trades": 287}
  lookback_294: {"cagr": 0.05700504467004697, "ann_vol": 0.08106680735358486, "sharpe": 0.7244674372408555, "sharpe_excess": 0.7163287685230393, "max_drawdown": -0.1424140637750344, "total_return": 0.6769809885518787, "turnover": 4.556118848050715, "n_trades": 300}
  risk_aversion_4: {"cagr": 0.05079519770816421, "ann_vol": 0.08517916449165425, "sharpe": 0.6243313384257689, "sharpe_excess": 0.6160003128369845, "max_drawdown": -0.15688184101278824, "total_return": 0.5873205128495089, "turnover": 5.6633633299547785, "n_trades": 298}
  risk_aversion_6: {"cagr": 0.05523473915753274, "ann_vol": 0.07611578849875601, "sharpe": 0.744470666748447, "sharpe_excess": 0.7352608107173249, "max_drawdown": -0.15158596961119553, "total_return": 0.6509709717874359, "turnover": 5.294035239381489, "n_trades": 302}
  no_transition_shocks: {"cagr": 0.0531180969849141, "ann_vol": 0.0815759121880966, "sharpe": 0.6752979904923001, "sharpe_excess": 0.6674321296621277, "max_drawdown": -0.17335503380750672, "total_return": 0.6203455905194184, "turnover": 5.686273457193428, "n_trades": 304}
  friction_2x: {"cagr": 0.048289751026327155, "ann_vol": 0.08034502827776444, "sharpe": 0.6271985909227831, "sharpe_excess": 0.6181086318443237, "max_drawdown": -0.1631639536739098, "total_return": 0.5523749317799804, "turnover": 5.465911973045561, "n_trades": 306}
PARAM_COMBOS_TRIED: 7
MODEL_FALLBACKS: 0/208 official rebalances
LOOKAHEAD_CHECK signal lag: 1 session(s); target information ends at signal close, fills use next eligible open
LOOKAHEAD_CHECK publication: ETF close bars only for forecasts; no macro series or publication vintages
LOOKAHEAD_CHECK adjustment: adjusted ratios, ex-date actions; fill-day close enters only after execution
LOOKAHEAD_CHECK IS/OOS: robustness data truncated before split; fixed defaults and trailing-only fits
BENCHMARK: 60% SPY / 40% IEF, monthly, same fill and cost convention
IS: {"cagr": 0.0540406705897416, "ann_vol": 0.08032634602441358, "sharpe": 0.6954465077506722, "sharpe_excess": 0.6867371084663151, "max_drawdown": -0.15349975730937715, "total_return": 0.6336312512956601, "turnover": 5.4680392696112206, "n_trades": 306}
BENCHMARK_IS: {"cagr": 0.08322271711851914, "ann_vol": 0.10985130458333066, "sharpe": 0.782695183558012, "sharpe_excess": 0.7661644099406382, "max_drawdown": -0.286038482703997, "total_return": 1.1074480753483429, "turnover": 0.3357046565507054, "n_trades": 224}
OOS: {"cagr": 0.06678078889145467, "ann_vol": 0.09110391151457027, "sharpe": 0.7552192761175028, "sharpe_excess": 0.48867680219910037, "max_drawdown": -0.12561234821748923, "total_return": 0.6751142821417477, "turnover": 4.995614604128822, "n_trades": 207}
BENCHMARK_OOS: {"cagr": 0.09254405669152943, "ann_vol": 0.11488126404864171, "sharpe": 0.8280601306884849, "sharpe_excess": 0.616512021560387, "max_drawdown": -0.21210128133612483, "total_return": 1.0265111291812077, "turnover": 0.23166483720595538, "n_trades": 192}
FULL: {"cagr": 0.059896542016428356, "ann_vol": 0.08545623485331623, "sharpe": 0.7235292112579189, "sharpe_excess": 0.5877709696409673, "max_drawdown": -0.15349975730937715, "total_return": 1.7365190407984659, "turnover": 5.2501887760810435, "n_trades": 513}
BENCHMARK_FULL: {"cagr": 0.08751117008295362, "ann_vol": 0.1121862145212825, "sharpe": 0.8040093337806378, "sharpe_excess": 0.6958264152206677, "max_drawdown": -0.286038482703997, "total_return": 3.270766978864967, "turnover": 0.2877284867038142, "n_trades": 416}
RESULTS_JSON: {"strategy": "733_ optimal_mean_variance_portfolio_selectio", "data_range": {"start": "2008-09-02", "end": "2025-12-31"}, "is": {"cagr": 0.0540406705897416, "ann_vol": 0.08032634602441358, "sharpe": 0.6954465077506722, "sharpe_excess": 0.6867371084663151, "max_drawdown": -0.15349975730937715, "total_return": 0.6336312512956601, "turnover": 5.4680392696112206, "n_trades": 306}, "oos": {"cagr": 0.06678078889145467, "ann_vol": 0.09110391151457027, "sharpe": 0.7552192761175028, "sharpe_excess": 0.48867680219910037, "max_drawdown": -0.12561234821748923, "total_return": 0.6751142821417477, "turnover": 4.995614604128822, "n_trades": 207}, "full": {"cagr": 0.059896542016428356, "ann_vol": 0.08545623485331623, "sharpe": 0.7235292112579189, "sharpe_excess": 0.5877709696409673, "max_drawdown": -0.15349975730937715, "total_return": 1.7365190407984659, "turnover": 5.2501887760810435, "n_trades": 513}, "benchmark": {"name": "60% SPY / 40% IEF", "cagr": 0.08751117008295362, "ann_vol": 0.1121862145212825, "sharpe": 0.8040093337806378, "sharpe_excess": 0.6958264152206677, "max_drawdown": -0.286038482703997, "total_return": 3.270766978864967, "turnover": 0.2877284867038142, "n_trades": 416}}
```
