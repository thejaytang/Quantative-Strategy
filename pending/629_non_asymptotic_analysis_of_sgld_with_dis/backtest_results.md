# backtest_results — 629_non_asymptotic_analysis_of_sgld_with_dis

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C218；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/629_non_asymptotic_analysis_of_sgld_with_dis && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:46:00 CET；耗时：29s；退出码：0
- 日志路径：/workspace/investment-system/strategies/629_non_asymptotic_analysis_of_sgld_with_dis/logs/run_20261127_184600.log
- 日志 sha256：0c6bd600f2a7fa4f220aee54d883c9974db3b66c43dab02be2f3a779cd4bf359
- 全样本 n_trades：1920
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:42:28+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted Open/Close; ex-date distributions reinvested
ROBUSTNESS IS ONLY
ROBUSTNESS lookback=231: {"cagr": 0.045768777834817254, "ann_vol": 0.04724677169820093, "sharpe": 0.9709127895194607, "sharpe_excess": 0.8822430404753804, "max_drawdown": -0.0832697087871227, "total_return": 0.5633211824589592, "turnover": 1.364692804617269, "n_trades": 1200}
ROBUSTNESS lookback=273: {"cagr": 0.04506189368637359, "ann_vol": 0.04701253743872438, "sharpe": 0.9611294598121637, "sharpe_excess": 0.8717849760851618, "max_drawdown": -0.09409761516021531, "total_return": 0.5528027127585011, "turnover": 1.239289710487409, "n_trades": 1200}
ROBUSTNESS confidence=0.94: {"cagr": 0.045727921413032835, "ann_vol": 0.04741918566191978, "sharpe": 0.9667297590915921, "sharpe_excess": 0.8782563719667187, "max_drawdown": -0.08899480285957984, "total_return": 0.5627114957199657, "turnover": 1.2216417883314674, "n_trades": 1200}
ROBUSTNESS confidence=0.96: {"cagr": 0.04489401711675556, "ann_vol": 0.04660387572118386, "sharpe": 0.9656994644482365, "sharpe_excess": 0.8755311564540615, "max_drawdown": -0.09585470685363617, "total_return": 0.5503140784332139, "turnover": 1.4072788337809377, "n_trades": 1200}
ROBUSTNESS friction=10bps: {"cagr": 0.044952966442785014, "ann_vol": 0.047036229362198256, "sharpe": 0.9584529298043574, "sharpe_excess": 0.8691739084888482, "max_drawdown": -0.09157927322374426, "total_return": 0.5511875453350457, "turnover": 1.299609751495768, "n_trades": 1200}
PARAM_COMBOS_TRIED: 6
EXECUTION: 1-session signal lag; first fill 2010-01-04 open; 2bps cost + 3bps slippage
BENCHMARK: monthly equal weight, identical universe, fill dates and friction
RISK_FREE: BIL total return over the same daily measurement interval
IS: {"cagr": 0.04563228159778521, "ann_vol": 0.04703075263487557, "sharpe": 0.9723796508030207, "sharpe_excess": 0.8830750425581356, "max_drawdown": -0.09055134535789788, "total_return": 0.5612851312526534, "turnover": 1.2996836207016111, "n_trades": 1200}
BENCHMARK_IS: {"cagr": 0.05783520753495619, "ann_vol": 0.07437011683280416, "sharpe": 0.7932767507601091, "sharpe_excess": 0.736005261635088, "max_drawdown": -0.12594836388636033, "total_return": 0.7530430699717834, "turnover": 0.3888660488255888, "n_trades": 1200}
OOS: {"cagr": 0.008475886913922093, "ann_vol": 0.07089264157080037, "sharpe": 0.15452163198033314, "sharpe_excess": -0.2143504360807379, "max_drawdown": -0.18355819673717277, "total_return": 0.05180426668333382, "turnover": 1.4086531543690537, "n_trades": 720}
BENCHMARK_OOS: {"cagr": 0.0632801381856638, "ann_vol": 0.1034979077842937, "sharpe": 0.6448170516493645, "sharpe_excess": 0.39204525529237244, "max_drawdown": -0.19912741722138194, "total_return": 0.443654368062264, "turnover": 0.29054547573304795, "n_trades": 720}
FULL: {"cagr": 0.03155013098413706, "ann_vol": 0.05715359335058915, "sharpe": 0.5721232877921661, "sharpe_excess": 0.35477438273820266, "max_drawdown": -0.18355819673717233, "total_return": 0.6421663625607941, "turnover": 1.3405201159229092, "n_trades": 1920}
BENCHMARK_FULL: {"cagr": 0.05987242907263779, "ann_vol": 0.08643113425149468, "sharpe": 0.7161433851174192, "sharpe_excess": 0.5720709289917763, "max_drawdown": -0.19912741722137983, "total_return": 1.5307882853660648, "turnover": 0.35202026745790704, "n_trades": 1920}
RESULTS_JSON: {"strategy": "629_ non_asymptotic_analysis_of_sgld_with_dis", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.04563228159778521, "ann_vol": 0.04703075263487557, "sharpe": 0.9723796508030207, "sharpe_excess": 0.8830750425581356, "max_drawdown": -0.09055134535789788, "total_return": 0.5612851312526534, "turnover": 1.2996836207016111, "n_trades": 1200}, "oos": {"cagr": 0.008475886913922093, "ann_vol": 0.07089264157080037, "sharpe": 0.15452163198033314, "sharpe_excess": -0.2143504360807379, "max_drawdown": -0.18355819673717277, "total_return": 0.05180426668333382, "turnover": 1.4086531543690537, "n_trades": 720}, "full": {"cagr": 0.03155013098413706, "ann_vol": 0.05715359335058915, "sharpe": 0.5721232877921661, "sharpe_excess": 0.35477438273820266, "max_drawdown": -0.18355819673717233, "total_return": 0.6421663625607941, "turnover": 1.3405201159229092, "n_trades": 1920}, "benchmark": {"cagr": 0.05987242907263779, "ann_vol": 0.08643113425149468, "sharpe": 0.7161433851174192, "sharpe_excess": 0.5720709289917763, "max_drawdown": -0.19912741722137983, "total_return": 1.5307882853660648, "turnover": 0.35202026745790704, "n_trades": 1920}}
```
