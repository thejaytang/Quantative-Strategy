# backtest_results — 1018_eigenvector_overlaps_of_random_covarianc

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C440；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1018_eigenvector_overlaps_of_random_covarianc && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 01:24:55 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1018_eigenvector_overlaps_of_random_covarianc/logs/run_20261129_012455.log
- 日志 sha256：075f3a46c71387820bcf7bf10f651bd1b0a345e235448bf5f0e34fed5b29230f
- 全样本 n_trades：3120
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T00:21:43+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close and explicit ex-date cash distributions; auto_adjust=False
ROBUSTNESS (IS only)
IS default: {"cagr": 0.13372756420619392, "ann_vol": 0.10692733681682332, "sharpe": 1.2276243260913988, "sharpe_excess": 1.170677673350454, "max_drawdown": -0.12909766119110166, "total_return": 1.4050733790916898, "turnover": 3.2433295872312993, "n_trades": 1695}
IS lookback=210: {"cagr": 0.13499966931026464, "ann_vol": 0.10601638072074049, "sharpe": 1.247845684685482, "sharpe_excess": 1.1903464403389024, "max_drawdown": -0.12601877862903454, "total_return": 1.4240058905773907, "turnover": 3.5090332491068272, "n_trades": 1680}
IS lookback=294: {"cagr": 0.12937900253686152, "ann_vol": 0.10675528183690125, "sharpe": 1.193423162161994, "sharpe_excess": 1.1364065900183329, "max_drawdown": -0.13084643502966997, "total_return": 1.341308277866494, "turnover": 3.061922804541499, "n_trades": 1696}
IS plain MP clipping: {"cagr": 0.1303791931987046, "ann_vol": 0.10699461610602733, "sharpe": 1.1992644644377244, "sharpe_excess": 1.1422832362439561, "max_drawdown": -0.13095885075717217, "total_return": 1.3558447674470506, "turnover": 3.444376653118866, "n_trades": 1792}
IS friction x2: {"cagr": 0.1300563880868948, "ann_vol": 0.1069521381506284, "sharpe": 1.197024756354903, "sharpe_excess": 1.1401015705310904, "max_drawdown": -0.13040850085222178, "total_return": 1.3511447797150917, "turnover": 3.242652760481009, "n_trades": 1695}
IS_PREFIX_CHECK: daily results match the IS-only run
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.13372756420619392, "ann_vol": 0.10692733681682332, "sharpe": 1.2276243260913988, "sharpe_excess": 1.170677673350454, "max_drawdown": -0.12909766119110166, "total_return": 1.4050733790916898, "turnover": 3.2433295872312993, "n_trades": 1695}
BENCHMARK IS: {"cagr": 0.15939458772535198, "ann_vol": 0.12697047068834935, "sharpe": 1.2287462631551451, "sharpe_excess": 1.1806148349838577, "max_drawdown": -0.1800898034772448, "total_return": 1.8126073589158809, "turnover": 1.0425327768212342, "n_trades": 4281}
OOS: {"cagr": 0.06199704716046073, "ann_vol": 0.16095638719599142, "sharpe": 0.4544638268414833, "sharpe_excess": 0.29196245907747953, "max_drawdown": -0.3057649237234522, "total_return": 0.4332607226737386, "turnover": 2.7270475428839873, "n_trades": 1425}
BENCHMARK OOS: {"cagr": 0.13951669462415706, "ann_vol": 0.1953131801082593, "sharpe": 0.7667973209680184, "sharpe_excess": 0.632797561364012, "max_drawdown": -0.3181035851427463, "total_return": 1.1848610628106448, "turnover": 1.2545626711680953, "n_trades": 3698}
FULL: {"cagr": 0.10006522792773609, "ann_vol": 0.13455680816401397, "sharpe": 0.7763627979190248, "sharpe_excess": 0.6622606240216948, "max_drawdown": -0.3057649237234522, "total_return": 2.4470972094003427, "turnover": 3.005239886046056, "n_trades": 3120}
BENCHMARK FULL: {"cagr": 0.15018493677953337, "ann_vol": 0.16208149753588647, "sharpe": 0.9447885952117095, "sharpe_excess": 0.8500020555191701, "max_drawdown": -0.3181035851427464, "total_return": 5.145156303470018, "turnover": 1.1403129238166674, "n_trades": 7979}
RESULTS_JSON: {"strategy": "1018_eigenvector_overlaps_of_random_covarianc", "data_range": ["2013-01-02", "2025-12-31"], "is": {"cagr": 0.13372756420619392, "ann_vol": 0.10692733681682332, "sharpe": 1.2276243260913988, "sharpe_excess": 1.170677673350454, "max_drawdown": -0.12909766119110166, "total_return": 1.4050733790916898, "turnover": 3.2433295872312993, "n_trades": 1695}, "oos": {"cagr": 0.06199704716046073, "ann_vol": 0.16095638719599142, "sharpe": 0.4544638268414833, "sharpe_excess": 0.29196245907747953, "max_drawdown": -0.3057649237234522, "total_return": 0.4332607226737386, "turnover": 2.7270475428839873, "n_trades": 1425}, "full": {"cagr": 0.10006522792773609, "ann_vol": 0.13455680816401397, "sharpe": 0.7763627979190248, "sharpe_excess": 0.6622606240216948, "max_drawdown": -0.3057649237234522, "total_return": 2.4470972094003427, "turnover": 3.005239886046056, "n_trades": 3120}, "benchmark": {"name": "monthly_equal_weight_liquid_universe", "is": {"cagr": 0.15939458772535198, "ann_vol": 0.12697047068834935, "sharpe": 1.2287462631551451, "sharpe_excess": 1.1806148349838577, "max_drawdown": -0.1800898034772448, "total_return": 1.8126073589158809, "turnover": 1.0425327768212342, "n_trades": 4281}, "oos": {"cagr": 0.13951669462415706, "ann_vol": 0.1953131801082593, "sharpe": 0.7667973209680184, "sharpe_excess": 0.632797561364012, "max_drawdown": -0.3181035851427463, "total_return": 1.1848610628106448, "turnover": 1.2545626711680953, "n_trades": 3698}, "full": {"cagr": 0.15018493677953337, "ann_vol": 0.16208149753588647, "sharpe": 0.9447885952117095, "sharpe_excess": 0.8500020555191701, "max_drawdown": -0.3181035851427464, "total_return": 5.145156303470018, "turnover": 1.1403129238166674, "n_trades": 7979}}}
```
