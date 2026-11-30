# backtest_results — 626_convergence_rates_of_turnpike_theorems_f

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C214；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/626_convergence_rates_of_turnpike_theorems_f && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:45:58 CET；耗时：2s；退出码：0
- 日志路径：/workspace/investment-system/strategies/626_convergence_rates_of_turnpike_theorems_f/logs/run_20261127_184558.log
- 日志 sha256：ad211422591210c04bd3a5400ceb4dfdb66659af393a5b4d0d53b9baf60b31d6
- 全样本 n_trades：495
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:41:31.766486+00:00
SOURCE_FETCHED_AT: yfinance=2026-11-27T17:41:25.823254+00:00 FRED=2026-11-27T17:41:31.766486+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return, adjusted Open and Close
ROBUSTNESS: IS only. Official specification fixed in config.yaml
ROBUSTNESS_IS official: {"cagr": 0.05385756617233306, "ann_vol": 0.07916920610715099, "sharpe": 0.702282212341871, "sharpe_excess": 0.6496364780086004, "max_drawdown": -0.1156261417572767, "total_return": 0.6883308694242145, "turnover": 6.691737578150402, "n_trades": 326}
ROBUSTNESS_IS lookback_sessions=210: {"cagr": 0.05763871854068303, "ann_vol": 0.07667949487730386, "sharpe": 0.7692733543214259, "sharpe_excess": 0.7147793824928202, "max_drawdown": -0.12913662210449628, "total_return": 0.7497947368975859, "turnover": 6.812333752112863, "n_trades": 327}
ROBUSTNESS_IS lookback_sessions=294: {"cagr": 0.0629997852203128, "ann_vol": 0.07905361049469169, "sharpe": 0.8124821177474727, "sharpe_excess": 0.7597665695750776, "max_drawdown": -0.12291125685052828, "total_return": 0.8403931417970079, "turnover": 6.102643189644313, "n_trades": 317}
ROBUSTNESS_IS hedge_horizon_sessions=42: {"cagr": 0.05409575359620744, "ann_vol": 0.07914676166559949, "sharpe": 0.7053134892917023, "sharpe_excess": 0.652668557517699, "max_drawdown": -0.11218922102256512, "total_return": 0.6921445607181609, "turnover": 6.965023134031367, "n_trades": 327}
ROBUSTNESS_IS hedge_horizon_sessions=84: {"cagr": 0.05412470502336442, "ann_vol": 0.07919484501379295, "sharpe": 0.7052823441761356, "sharpe_excess": 0.6526621087137146, "max_drawdown": -0.12023144894314897, "total_return": 0.6926086387966961, "turnover": 6.563004591271503, "n_trades": 325}
ROBUSTNESS_IS hedge_horizon_sessions=0: {"cagr": 0.05640816112947622, "ann_vol": 0.07876553767406647, "sharpe": 0.736169456296571, "sharpe_excess": 0.683411410275653, "max_drawdown": -0.10757766273099378, "total_return": 0.7295741851251043, "turnover": 6.704614152063808, "n_trades": 324}
ROBUSTNESS_IS cost_and_slippage_multiple=2: {"cagr": 0.05033600880420819, "ann_vol": 0.07919762939319584, "sharpe": 0.6597871635176881, "sharpe_excess": 0.6071641599485125, "max_drawdown": -0.11669722962773021, "total_return": 0.6328414007842422, "turnover": 6.690663330977566, "n_trades": 326}
PARAM_COMBOS_TRIED: 7
LOOKAHEAD_SELF_CHECK: month-end signals, fills +1 session(s) at open with open-only sizing
LOOKAHEAD_SELF_CHECK: FRED observations lagged 7 calendar days (current-vintage CSV)
LOOKAHEAD_SELF_CHECK: same-symbol adjusted ratios and opening notionals. Exact truncated-IS match.
STATUS: 已回测，待审查
IS: {"cagr": 0.05385756617233306, "ann_vol": 0.07916920610715099, "sharpe": 0.702282212341871, "sharpe_excess": 0.6496364780086004, "max_drawdown": -0.1156261417572767, "total_return": 0.6883308694242145, "turnover": 6.691737578150402, "n_trades": 326}
BENCHMARK_IS: {"cagr": 0.10038813944974079, "ann_vol": 0.07890236609846428, "sharpe": 1.2521176941407373, "sharpe_excess": 1.1975914098741625, "max_drawdown": -0.10516370667194785, "total_return": 1.5989597173345604, "turnover": 0.3090176955715371, "n_trades": 240}
OOS: {"cagr": 0.02060750035411929, "ann_vol": 0.09644846216467545, "sharpe": 0.2599312309921907, "sharpe_excess": -0.01121632756021183, "max_drawdown": -0.25821263707345454, "total_return": 0.12982692031126275, "turnover": 5.603934239968221, "n_trades": 169}
BENCHMARK_OOS: {"cagr": 0.09233638114195086, "ann_vol": 0.12386973421727582, "sharpe": 0.7750945910045232, "sharpe_excess": 0.5638037449938667, "max_drawdown": -0.2120087308792621, "total_return": 0.6964050584956789, "turnover": 0.22380407047058887, "n_trades": 144}
FULL: {"cagr": 0.04127200425614452, "ann_vol": 0.08604533574465618, "sharpe": 0.5131978097040121, "sharpe_excess": 0.3689324039831874, "max_drawdown": -0.25821263707345454, "total_return": 0.9075216666679924, "turnover": 6.284081655193463, "n_trades": 495}
BENCHMARK_FULL: {"cagr": 0.09736380110093656, "ann_vol": 0.09818175953837145, "sharpe": 0.9956190761531634, "sharpe_excess": 0.8685662994415306, "max_drawdown": -0.21200873087926253, "total_return": 3.4088884113128417, "turnover": 0.2770837625068676, "n_trades": 384}
RESULTS_JSON: {"strategy": "626_ convergence_rates_of_turnpike_theorems_f", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.05385756617233306, "ann_vol": 0.07916920610715099, "sharpe": 0.702282212341871, "sharpe_excess": 0.6496364780086004, "max_drawdown": -0.1156261417572767, "total_return": 0.6883308694242145, "turnover": 6.691737578150402, "n_trades": 326}, "oos": {"cagr": 0.02060750035411929, "ann_vol": 0.09644846216467545, "sharpe": 0.2599312309921907, "sharpe_excess": -0.01121632756021183, "max_drawdown": -0.25821263707345454, "total_return": 0.12982692031126275, "turnover": 5.603934239968221, "n_trades": 169}, "full": {"cagr": 0.04127200425614452, "ann_vol": 0.08604533574465618, "sharpe": 0.5131978097040121, "sharpe_excess": 0.3689324039831874, "max_drawdown": -0.25821263707345454, "total_return": 0.9075216666679924, "turnover": 6.284081655193463, "n_trades": 495}, "benchmark": {"name": "Monthly 60% SPY/40% IEF", "cagr": 0.09736380110093656, "ann_vol": 0.09818175953837145, "sharpe": 0.9956190761531634, "sharpe_excess": 0.8685662994415306, "max_drawdown": -0.21200873087926253, "total_return": 3.4088884113128417, "turnover": 0.2770837625068676, "n_trades": 384}}
```
