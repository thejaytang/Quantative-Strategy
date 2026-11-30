# backtest_results — 1080_multivariate_garch_and_portfolio_varianc

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C533；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1080_multivariate_garch_and_portfolio_varianc && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:24:51 CET；耗时：20s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1080_multivariate_garch_and_portfolio_varianc/logs/run_20261129_142451.log
- 日志 sha256：fcebca46061675d0d139cf63279c9c266e7c18dfdc5d7989a2e2e0470c1e5a38
- 全样本 n_trades：595
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:21:38+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close; ex-date cash distributions; daily total returns
ROBUSTNESS (IS only)
Official IS lookback=1500: cagr=0.073242 ann_vol=0.054973 sharpe=1.313518 sharpe_excess=1.133203 max_drawdown=-0.113679 total_return=0.423533 turnover=2.674728 n_trades=334
Lookback=1250: cagr=0.073458 ann_vol=0.054870 sharpe=1.319521 sharpe_excess=1.138941 max_drawdown=-0.112483 total_return=0.424958 turnover=2.658565 n_trades=334
Lookback=1750: cagr=0.072523 ann_vol=0.055047 sharpe=1.299643 sharpe_excess=1.119491 max_drawdown=-0.115487 total_return=0.418772 turnover=2.654761 n_trades=333
Scalar BEKK without reconciliation: cagr=0.074408 ann_vol=0.055127 sharpe=1.329692 sharpe_excess=1.149874 max_drawdown=-0.114717 total_return=0.431272 turnover=2.686631 n_trades=335
Combined fees x2: cagr=0.071809 ann_vol=0.054988 sharpe=1.288853 sharpe_excess=1.108610 max_drawdown=-0.113679 total_return=0.414061 turnover=2.674312 n_trades=334
PARAM_COMBOS_TRIED: 5
COVARIANCE_FLOOR_REPAIRS: 0/108
STRATEGY IS: cagr=0.073242 ann_vol=0.054973 sharpe=1.313518 sharpe_excess=1.133203 max_drawdown=-0.113679 total_return=0.423533 turnover=2.674728 n_trades=334
BENCHMARK IS (monthly equal weight): cagr=0.090634 ann_vol=0.078009 sharpe=1.151507 sharpe_excess=1.024422 max_drawdown=-0.166583 total_return=0.542573 turnover=0.512809 n_trades=360
STRATEGY OOS: cagr=0.013317 ann_vol=0.079394 sharpe=0.206276 sharpe_excess=-0.147114 max_drawdown=-0.180426 total_return=0.054177 turnover=3.395171 n_trades=261
BENCHMARK OOS (monthly equal weight): cagr=0.039402 ann_vol=0.094327 sharpe=0.456836 sharpe_excess=0.159547 max_drawdown=-0.175367 total_return=0.166635 turnover=0.302027 n_trades=288
STRATEGY FULL: cagr=0.046216 ann_vol=0.066930 sharpe=0.708568 sharpe_excess=0.440597 max_drawdown=-0.180426 total_return=0.500655 turnover=2.994536 n_trades=595
BENCHMARK FULL (monthly equal weight): cagr=0.067588 ann_vol=0.085630 sharpe=0.806746 sharpe_excess=0.597122 max_drawdown=-0.175367 total_return=0.799620 turnover=0.419242 n_trades=648
RUNTIME_SECONDS: 18.30
RESULTS_JSON: {"strategy": "1080_ multivariate_garch_and_portfolio_varianc", "data_range": {"start": "2016-01-04", "end": "2024-12-31"}, "is": {"cagr": 0.07324245321328715, "ann_vol": 0.054972619160880726, "sharpe": 1.313517765293554, "sharpe_excess": 1.1332027025247973, "max_drawdown": -0.11367853398909045, "total_return": 0.4235325423623637, "turnover": 2.6747281724900693, "n_trades": 334}, "oos": {"cagr": 0.013317318577359183, "ann_vol": 0.07939444086990279, "sharpe": 0.20627564583462007, "sharpe_excess": -0.14711412524929182, "max_drawdown": -0.18042619220492695, "total_return": 0.054176820287551664, "turnover": 3.3951711451550857, "n_trades": 261}, "full": {"cagr": 0.046216025432406216, "ann_vol": 0.06692958674130241, "sharpe": 0.7085678464505192, "sharpe_excess": 0.4405971052690695, "max_drawdown": -0.18042619220492562, "total_return": 0.5006550090834241, "turnover": 2.994536117511421, "n_trades": 595}, "benchmark": {"cagr": 0.0675876233559578, "ann_vol": 0.08562973659943653, "sharpe": 0.8067459301082036, "sharpe_excess": 0.5971224686357454, "max_drawdown": -0.1753665848712732, "total_return": 0.7996204650500414, "turnover": 0.4192418726445798, "n_trades": 648, "name": "monthly equal weight", "is": {"cagr": 0.09063406160681375, "ann_vol": 0.07800885098871932, "sharpe": 1.1515072858364352, "sharpe_excess": 1.0244219105230423, "max_drawdown": -0.1665828768302563, "total_return": 0.5425731402626948, "turnover": 0.5128085492041632, "n_trades": 360}, "oos": {"cagr": 0.03940246195473618, "ann_vol": 0.09432653487846343, "sharpe": 0.4568361866587692, "sharpe_excess": 0.15954684505085456, "max_drawdown": -0.17536658487127366, "total_return": 0.1666354210884049, "turnover": 0.302027498725659, "n_trades": 288}, "full": {"cagr": 0.0675876233559578, "ann_vol": 0.08562973659943653, "sharpe": 0.8067459301082036, "sharpe_excess": 0.5971224686357454, "max_drawdown": -0.1753665848712732, "total_return": 0.7996204650500414, "turnover": 0.4192418726445798, "n_trades": 648}}}
```
