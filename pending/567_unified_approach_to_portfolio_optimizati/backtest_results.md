# backtest_results — 567_unified_approach_to_portfolio_optimizati

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C173；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/567_unified_approach_to_portfolio_optimizati && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 11:08:51 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/567_unified_approach_to_portfolio_optimizati/logs/run_20261127_110851.log
- 日志 sha256：f5a5b17d3a2cb825becd75e5800c00b363bcac7189c98602586deed310cf2175
- 全样本 n_trades：481
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T10:06:07+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return close (splits and distributions)
ROBUSTNESS (IS ONLY)
IS lookback_sessions=441: {"cagr": 0.08886566344909075, "ann_vol": 0.18567254256383572, "sharpe": 0.5514729525703335, "sharpe_excess": 0.5485266845626872, "max_drawdown": -0.37889234042782904, "total_return": 0.9740322919424356, "turnover": 25.425768315716915, "n_trades": 242}; baseline_fallbacks=0
IS lookback_sessions=567: {"cagr": 0.04315833935501301, "ann_vol": 0.18699785077982956, "sharpe": 0.3195024533569757, "sharpe_excess": 0.31673143365620116, "max_drawdown": -0.3708748570784346, "total_return": 0.4014687531033341, "turnover": 19.814548102319996, "n_trades": 206}; baseline_fallbacks=0
IS tail_uplift=0.15: {"cagr": 0.05990332998208636, "ann_vol": 0.1840362542552449, "sharpe": 0.40820287812487527, "sharpe_excess": 0.40532921208269385, "max_drawdown": -0.380201418386808, "total_return": 0.5915828989447527, "turnover": 14.611915142987847, "n_trades": 254}; baseline_fallbacks=0
IS tail_uplift=0.35: {"cagr": 0.07210061679185387, "ann_vol": 0.19141804424977565, "sharpe": 0.4594847634876983, "sharpe_excess": 0.456689638278179, "max_drawdown": -0.3930676152990241, "total_return": 0.7439114131701763, "turnover": 21.087460395562854, "n_trades": 199}; baseline_fallbacks=0
IS cost_bps=20.0, slippage_bps=10.0: {"cagr": 0.039474782902099825, "ann_vol": 0.1866202674518992, "sharpe": 0.3008187143550808, "sharpe_excess": 0.298027479413212, "max_drawdown": -0.38668861506786656, "total_return": 0.36242153044279357, "turnover": 26.119716791601128, "n_trades": 216}; baseline_fallbacks=0
OFFICIAL_BASELINE_FALLBACKS: 0
PARAM_COMBOS_TRIED: 6
STRATEGY IS: {"cagr": 0.04630557903537946, "ann_vol": 0.18656233265138775, "sharpe": 0.3359614223802758, "sharpe_excess": 0.3331440907183899, "max_drawdown": -0.3829504565419356, "total_return": 0.43560280447618394, "turnover": 26.147942459794564, "n_trades": 216}
BENCHMARK XLE IS: {"cagr": 0.04899940748883869, "ann_vol": 0.21836532829950162, "sharpe": 0.3284305331215155, "sharpe_excess": 0.3260396031621172, "max_drawdown": -0.46745749765490885, "total_return": 0.46539470786606385, "turnover": 0.9990009990009991, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.0548610776659777, "ann_vol": 0.3023837382990516, "sharpe": 0.32820075276416627, "sharpe_excess": 0.24784460412784545, "max_drawdown": -0.591837094037091, "total_return": 0.5314468200979909, "turnover": 18.71177358679978, "n_trades": 265}
BENCHMARK XLE OOS: {"cagr": 0.07292210746755612, "ann_vol": 0.3178334792286292, "sharpe": 0.38179137452164746, "sharpe_excess": 0.3053175470997722, "max_drawdown": -0.668130259813161, "total_return": 0.7536343349929007, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.05057249316715828, "ann_vol": 0.2511817562142619, "sharpe": 0.3222808579770268, "sharpe_excess": 0.2729181040560406, "max_drawdown": -0.6525964279503857, "total_return": 1.1985493498388151, "turnover": 44.85971604659434, "n_trades": 481}
BENCHMARK XLE FULL: {"cagr": 0.06088738390125448, "ann_vol": 0.27261965026930757, "sharpe": 0.3540450143240649, "sharpe_excess": 0.30854527048717745, "max_drawdown": -0.7126275983399828, "total_return": 1.5697664740308164, "turnover": 0.9990009990009991, "n_trades": 1}
RESULTS_JSON: {"strategy": "567_ unified_approach_to_portfolio_optimizati", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.04630557903537946, "ann_vol": 0.18656233265138775, "sharpe": 0.3359614223802758, "sharpe_excess": 0.3331440907183899, "max_drawdown": -0.3829504565419356, "total_return": 0.43560280447618394, "turnover": 26.147942459794564, "n_trades": 216}, "oos": {"cagr": 0.0548610776659777, "ann_vol": 0.3023837382990516, "sharpe": 0.32820075276416627, "sharpe_excess": 0.24784460412784545, "max_drawdown": -0.591837094037091, "total_return": 0.5314468200979909, "turnover": 18.71177358679978, "n_trades": 265}, "full": {"cagr": 0.05057249316715828, "ann_vol": 0.2511817562142619, "sharpe": 0.3222808579770268, "sharpe_excess": 0.2729181040560406, "max_drawdown": -0.6525964279503857, "total_return": 1.1985493498388151, "turnover": 44.85971604659434, "n_trades": 481}, "benchmark": {"ticker": "XLE", "is": {"cagr": 0.04899940748883869, "ann_vol": 0.21836532829950162, "sharpe": 0.3284305331215155, "sharpe_excess": 0.3260396031621172, "max_drawdown": -0.46745749765490885, "total_return": 0.46539470786606385, "turnover": 0.9990009990009991, "n_trades": 1}, "oos": {"cagr": 0.07292210746755612, "ann_vol": 0.3178334792286292, "sharpe": 0.38179137452164746, "sharpe_excess": 0.3053175470997722, "max_drawdown": -0.668130259813161, "total_return": 0.7536343349929007, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.06088738390125448, "ann_vol": 0.27261965026930757, "sharpe": 0.3540450143240649, "sharpe_excess": 0.30854527048717745, "max_drawdown": -0.7126275983399828, "total_return": 1.5697664740308164, "turnover": 0.9990009990009991, "n_trades": 1}}}
```
