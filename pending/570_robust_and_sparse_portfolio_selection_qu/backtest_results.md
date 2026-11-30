# backtest_results — 570_robust_and_sparse_portfolio_selection_qu

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C177；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/570_robust_and_sparse_portfolio_selection_qu && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 11:28:18 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/570_robust_and_sparse_portfolio_selection_qu/logs/run_20261127_112818.log
- 日志 sha256：36921f3cf5902ce72cf5f00989a2575e9598937bef41068e14729c3a522e8479
- 全样本 n_trades：1200
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T10:24:06+00:00
PRICE_ADJUSTMENT: yfinance Adj Close total return (splits and distributions)
ROBUSTNESS (IS only, excess reference BIL)
DEFAULT_IS [2014-01-02 to 2020-12-31]: {"cagr": 0.1517912270117281, "ann_vol": 0.22873262288704016, "sharpe": 0.7324657077059187, "sharpe_excess": 0.7025780579299963, "max_drawdown": -0.2976815283197958, "total_return": 1.6861438741284038, "turnover": 7.85136892531232, "n_trades": 696}
uncertainty=0.75 [2014-01-02 to 2020-12-31]: {"cagr": 0.15963684719419646, "ann_vol": 0.23418971996996854, "sharpe": 0.7497941932053646, "sharpe_excess": 0.7205955219631955, "max_drawdown": -0.2778020120690714, "total_return": 1.816719195585752, "turnover": 7.667617309707404, "n_trades": 661}
uncertainty=1.25 [2014-01-02 to 2020-12-31]: {"cagr": 0.15109067130943687, "ann_vol": 0.22040131280799619, "sharpe": 0.7488418460925804, "sharpe_excess": 0.7178125427181974, "max_drawdown": -0.29528496159885675, "total_return": 1.6747410555827167, "turnover": 7.876922074237391, "n_trades": 725}
fixed_penalty=0.00375 [2014-01-02 to 2020-12-31]: {"cagr": 0.15208041727613852, "ann_vol": 0.2285632309458283, "sharpe": 0.7339372757301823, "sharpe_excess": 0.7040269297584028, "max_drawdown": -0.29669699200276456, "total_return": 1.690863105205009, "turnover": 7.834819494443736, "n_trades": 705}
fixed_penalty=0.00625 [2014-01-02 to 2020-12-31]: {"cagr": 0.15191481773834048, "ann_vol": 0.22880710412242591, "sharpe": 0.732769858411444, "sharpe_excess": 0.7028916952688492, "max_drawdown": -0.298220428295204, "total_return": 1.6881598548465182, "turnover": 7.8633590511057445, "n_trades": 690}
cost_and_slippage=2.0x [2014-01-02 to 2020-12-31]: {"cagr": 0.14547546238045483, "ann_vol": 0.228700726498667, "sharpe": 0.7084971314121598, "sharpe_excess": 0.6786170970687344, "max_drawdown": -0.3038147286731153, "total_return": 1.5848324191309207, "turnover": 7.850141130354397, "n_trades": 696}
OFFICIAL (configured parameters, excess reference BIL)
IS [2014-01-02 to 2020-12-31]: {"cagr": 0.1517912270117281, "ann_vol": 0.22873262288704016, "sharpe": 0.7324657077059187, "sharpe_excess": 0.7025780579299963, "max_drawdown": -0.2976815283197958, "total_return": 1.6861438741284038, "turnover": 7.85136892531232, "n_trades": 696}
SPY IS [2014-01-02 to 2020-12-31]: {"cagr": 0.12935208828995526, "ann_vol": 0.1749201074858065, "sharpe": 0.7831406974744344, "sharpe_excess": 0.7443108355927072, "max_drawdown": -0.3371726701646921, "total_return": 1.340918178289631, "turnover": 0.14291925277731243, "n_trades": 1}
OOS [2021-01-04 to 2025-12-31]: {"cagr": 0.15708396497988875, "ann_vol": 0.19632277981996651, "sharpe": 0.8414205495926868, "sharpe_excess": 0.685405159567761, "max_drawdown": -0.20543025917201352, "total_return": 1.0680790540287037, "turnover": 7.58841340826155, "n_trades": 504}
SPY OOS [2021-01-04 to 2025-12-31]: {"cagr": 0.14396139812573594, "ann_vol": 0.17116051401185722, "sharpe": 0.8713407633471849, "sharpe_excess": 0.6922147917693482, "max_drawdown": -0.24496393992794618, "total_return": 0.9538800273007664, "turnover": 0.0, "n_trades": 0}
FULL [2014-01-02 to 2025-12-31]: {"cagr": 0.15398993253360627, "ann_vol": 0.21581326298429668, "sharpe": 0.7717880124866089, "sharpe_excess": 0.6942523958083209, "max_drawdown": -0.2976815283197958, "total_return": 4.555157882192454, "turnover": 7.7419857055911665, "n_trades": 1200}
SPY FULL [2014-01-02 to 2025-12-31]: {"cagr": 0.13540641188333669, "ann_vol": 0.17333851341066087, "sharpe": 0.8194390944341731, "sharpe_excess": 0.7229970661360913, "max_drawdown": -0.3371726701646921, "total_return": 3.573873274105421, "turnover": 0.08346825435652121, "n_trades": 1}
TARGET_POSITION_COUNT: min=5, median=6, max=9
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "570_ robust_and_sparse_portfolio_selection_qu", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.1517912270117281, "ann_vol": 0.22873262288704016, "sharpe": 0.7324657077059187, "sharpe_excess": 0.7025780579299963, "max_drawdown": -0.2976815283197958, "total_return": 1.6861438741284038, "turnover": 7.85136892531232, "n_trades": 696}, "oos": {"cagr": 0.15708396497988875, "ann_vol": 0.19632277981996651, "sharpe": 0.8414205495926868, "sharpe_excess": 0.685405159567761, "max_drawdown": -0.20543025917201352, "total_return": 1.0680790540287037, "turnover": 7.58841340826155, "n_trades": 504}, "full": {"cagr": 0.15398993253360627, "ann_vol": 0.21581326298429668, "sharpe": 0.7717880124866089, "sharpe_excess": 0.6942523958083209, "max_drawdown": -0.2976815283197958, "total_return": 4.555157882192454, "turnover": 7.7419857055911665, "n_trades": 1200}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12935208828995526, "ann_vol": 0.1749201074858065, "sharpe": 0.7831406974744344, "sharpe_excess": 0.7443108355927072, "max_drawdown": -0.3371726701646921, "total_return": 1.340918178289631, "turnover": 0.14291925277731243, "n_trades": 1}, "oos": {"cagr": 0.14396139812573594, "ann_vol": 0.17116051401185722, "sharpe": 0.8713407633471849, "sharpe_excess": 0.6922147917693482, "max_drawdown": -0.24496393992794618, "total_return": 0.9538800273007664, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13540641188333669, "ann_vol": 0.17333851341066087, "sharpe": 0.8194390944341731, "sharpe_excess": 0.7229970661360913, "max_drawdown": -0.3371726701646921, "total_return": 3.573873274105421, "turnover": 0.08346825435652121, "n_trades": 1}}}
```
