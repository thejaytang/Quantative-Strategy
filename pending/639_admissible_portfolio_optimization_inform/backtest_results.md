# backtest_results — 639_admissible_portfolio_optimization_inform

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C221；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/639_admissible_portfolio_optimization_inform && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:57:58 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/639_admissible_portfolio_optimization_inform/logs/run_20261127_185758.log
- 日志 sha256：e7eaeb1782ac29a350c674cda7d747f519013ebcefe3cd16edb0da8f06909aef
- 全样本 n_trades：553
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:54:26+00:00
DATA_SNAPSHOTS: {"yfinance": "2026-11-27T17:54:24+00:00", "FRED": "2026-11-27T17:54:26+00:00"}
PRICE_ADJUSTMENT: yfinance auto_adjust split/distribution-adjusted total-return Open and Close
ROBUSTNESS: IS only
ROBUSTNESS default: {"cagr": 0.12585518576908838, "ann_vol": 0.1866993337908546, "sharpe": 0.7286038446198474, "sharpe_excess": 0.6647430379997059, "max_drawdown": -0.29791912544678767, "total_return": 0.6059271279829981, "turnover": 8.323516694091964, "n_trades": 239}
ROBUSTNESS estimation_sessions_100: {"cagr": 0.14754441069305546, "ann_vol": 0.18370578928111095, "sharpe": 0.8413639323325726, "sharpe_excess": 0.7765783060200436, "max_drawdown": -0.3001230970510326, "total_return": 0.7331686605907668, "turnover": 9.334236095421575, "n_trades": 238}
ROBUSTNESS estimation_sessions_140: {"cagr": 0.15769223664751886, "ann_vol": 0.18464486154528695, "sharpe": 0.8857379328840607, "sharpe_excess": 0.8211608577513732, "max_drawdown": -0.29798496719492185, "total_return": 0.7952301369098209, "turnover": 6.784632884456358, "n_trades": 226}
ROBUSTNESS diagonal_residual: {"cagr": 0.12471052220931544, "ann_vol": 0.18646618653966093, "sharpe": 0.723822839317331, "sharpe_excess": 0.6598715385577585, "max_drawdown": -0.2976802860955762, "total_return": 0.5994125155429382, "turnover": 8.265308068386629, "n_trades": 237}
ROBUSTNESS higher_cost_and_slippage: {"cagr": 0.11651629028904376, "ann_vol": 0.18670230803289017, "sharpe": 0.6839647474784776, "sharpe_excess": 0.6200928188384731, "max_drawdown": -0.2984205261441224, "total_return": 0.5533535525662276, "turnover": 8.32063742668362, "n_trades": 239}
IS STRATEGY: {"cagr": 0.12585518576908838, "ann_vol": 0.1866993337908546, "sharpe": 0.7286038446198474, "sharpe_excess": 0.6647430379997059, "max_drawdown": -0.29791912544678767, "total_return": 0.6059271279829981, "turnover": 8.323516694091964, "n_trades": 239}
IS BENCHMARK (equal_weight_sectors): {"cagr": 0.1180581188380776, "ann_vol": 0.20362255567099838, "sharpe": 0.650651582933967, "sharpe_excess": 0.5920095480855015, "max_drawdown": -0.36662961200227373, "total_return": 0.5619430660149356, "turnover": 0.5374923538908939, "n_trades": 432}
OOS STRATEGY: {"cagr": 0.10860369366238154, "ann_vol": 0.14957075296436909, "sharpe": 0.7642787547686156, "sharpe_excess": 0.5592759320962642, "max_drawdown": -0.17484517851399606, "total_return": 0.6710643999012498, "turnover": 6.879734039219011, "n_trades": 314}
OOS BENCHMARK (equal_weight_sectors): {"cagr": 0.1294449543825258, "ann_vol": 0.14858565787066222, "sharpe": 0.8936702154748404, "sharpe_excess": 0.6871611345866512, "max_drawdown": -0.17012143545312652, "total_return": 0.8334811019878858, "turnover": 0.32320556775592074, "n_trades": 540}
FULL STRATEGY: {"cagr": 0.11625084540956054, "ann_vol": 0.16708412624107996, "sharpe": 0.7420295025252281, "sharpe_excess": 0.6084373716536976, "max_drawdown": -0.29791912544678767, "total_return": 1.6836076524080212, "turnover": 7.522479014222134, "n_trades": 553}
FULL BENCHMARK (equal_weight_sectors): {"cagr": 0.12436149659939333, "ann_vol": 0.1751935193286314, "sharpe": 0.7571818976306975, "sharpe_excess": 0.6297103255185854, "max_drawdown": -0.36662961200227373, "total_return": 1.863793093919424, "turnover": 0.4186020282501374, "n_trades": 972}
SCREENING_DIAGNOSTICS: {"median_max_correlation_before": 0.8684870553609043, "median_max_correlation_after": 0.5651854692376972, "fraction_below_declared_tolerance": 0.0, "median_selected_drivers": 3.0, "median_full_to_diagonal_variance": 0.9844682743048137}
LOOK_AHEAD_CHECK: {"signal_lag": "1 session(s) from signal close to fill open, with sizing at the open", "publication_lag": "embargoed monthly FRED anchors matched to prior-day vintages by checksum", "splits_and_distributions": "adjusted price ratios and fractional positions in adjusted units", "is_oos": "disjoint trailing screening and estimation blocks, identical IS prefix, IS-only variants"}
PARAM_COMBOS_TRIED: 5
STATUS: 已回测 · 待审
RESULTS_JSON: {"strategy": "639_admissible_portfolio_optimization_inform", "data_range": {"start": "2017-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.12585518576908838, "ann_vol": 0.1866993337908546, "sharpe": 0.7286038446198474, "sharpe_excess": 0.6647430379997059, "max_drawdown": -0.29791912544678767, "total_return": 0.6059271279829981, "turnover": 8.323516694091964, "n_trades": 239}, "oos": {"cagr": 0.10860369366238154, "ann_vol": 0.14957075296436909, "sharpe": 0.7642787547686156, "sharpe_excess": 0.5592759320962642, "max_drawdown": -0.17484517851399606, "total_return": 0.6710643999012498, "turnover": 6.879734039219011, "n_trades": 314}, "full": {"cagr": 0.11625084540956054, "ann_vol": 0.16708412624107996, "sharpe": 0.7420295025252281, "sharpe_excess": 0.6084373716536976, "max_drawdown": -0.29791912544678767, "total_return": 1.6836076524080212, "turnover": 7.522479014222134, "n_trades": 553}, "benchmark": {"cagr": 0.12436149659939333, "ann_vol": 0.1751935193286314, "sharpe": 0.7571818976306975, "sharpe_excess": 0.6297103255185854, "max_drawdown": -0.36662961200227373, "total_return": 1.863793093919424, "turnover": 0.4186020282501374, "n_trades": 972}}
```
