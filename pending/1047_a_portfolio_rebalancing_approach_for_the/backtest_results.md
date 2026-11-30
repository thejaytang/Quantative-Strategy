# backtest_results — 1047_a_portfolio_rebalancing_approach_for_the

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C481；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1047_a_portfolio_rebalancing_approach_for_the && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:40:52 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1047_a_portfolio_rebalancing_approach_for_the/logs/run_20261129_104052.log
- 日志 sha256：73056c9c6f8efe49a03890c6096a112c54a80f6996444af384c48e38c313348f
- 全样本 n_trades：77
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:37:51+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close, cash distributions modeled separately; BIL dividend-and-split adjusted close
ROBUSTNESS: IS only
  6_months: {"cagr": 0.13487366596727313, "ann_vol": 0.23079541728457176, "sharpe": 0.6646413241595486, "sharpe_excess": 0.634564302723818, "max_drawdown": -0.3859503156837394, "total_return": 0.5563177454136474, "turnover": 1.3210369217134872, "n_trades": 77}
  18_months: {"cagr": 0.1361839834287808, "ann_vol": 0.22878730272946332, "sharpe": 0.6734439957622579, "sharpe_excess": 0.6431121512842373, "max_drawdown": -0.3791357054009492, "total_return": 0.5626088709773955, "turnover": 1.216952709676241, "n_trades": 33}
  higher_cost: {"cagr": 0.13376761266769477, "ann_vol": 0.22992725391358373, "sharpe": 0.6620495623373428, "sharpe_excess": 0.6318519356030667, "max_drawdown": -0.385967836010233, "total_return": 0.551021429675129, "turnover": 1.2531552293570256, "n_trades": 44}
  same_basket_buy_and_hold: {"cagr": 0.12389906758731595, "ann_vol": 0.2257348663731765, "sharpe": 0.6313003982848497, "sharpe_excess": 0.6005485836434855, "max_drawdown": -0.3791357054009492, "total_return": 0.5043340626387443, "turnover": 0.9985017481269353, "n_trades": 11}
IS: {"cagr": 0.13437830230401016, "ann_vol": 0.2299097900771106, "sharpe": 0.6644257529430786, "sharpe_excess": 0.6342276714556169, "max_drawdown": -0.3859679635870308, "total_return": 0.5539441118729698, "turnover": 1.2547233236306168, "n_trades": 44}
OOS: {"cagr": 0.108296230690758, "ann_vol": 0.1518973405188086, "sharpe": 0.7528105354148579, "sharpe_excess": 0.4649016714596883, "max_drawdown": -0.17075573365063512, "total_return": 0.4314094477910908, "turnover": 0.3059032219378114, "n_trades": 33}
FULL: {"cagr": 0.1212762501105571, "ann_vol": 0.1948396026925053, "sharpe": 0.6855678862615036, "sharpe_excess": 0.5556169856500335, "max_drawdown": -0.3859679635870308, "total_return": 1.2243302830743015, "turnover": 1.5606265455684283, "n_trades": 77}
BENCHMARK: {"ticker": "SPY", "is": {"cagr": 0.14344577115382018, "ann_vol": 0.21842705483478564, "sharpe": 0.7237385114497562, "sharpe_excess": 0.6920375404687596, "max_drawdown": -0.33138833582848204, "total_return": 0.5978039488137654, "turnover": 0.9985017481269356, "n_trades": 1}, "oos": {"cagr": 0.18885304276902715, "ann_vol": 0.15715587811594453, "sharpe": 1.1792646854706692, "sharpe_excess": 0.9005721045541761, "max_drawdown": -0.17655165126998362, "total_return": 0.8283284818667738, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.16590258103783673, "ann_vol": 0.1902561729653212, "sharpe": 0.9024187859783644, "sharpe_excess": 0.7693777888076746, "max_drawdown": -0.33138833582848204, "total_return": 1.9213104680553958, "turnover": 0.9985017481269356, "n_trades": 1}}
LOOKAHEAD_CHECK: close signal to later open; size at fill open; distribution cash delayed; split-normalized units; official IS matches the IS-only run; robustness is IS-only
PARAM_COMBOS_TRIED: 5
STATUS: 已回测 · 待审查
RESULTS_JSON: {"strategy": "1047_ a_portfolio_rebalancing_approach_for_the", "data_range": {"start": "2019-01-02", "end": "2025-12-31", "is_end": "2022-06-30", "oos_start": "2022-07-01"}, "is": {"cagr": 0.13437830230401016, "ann_vol": 0.2299097900771106, "sharpe": 0.6644257529430786, "sharpe_excess": 0.6342276714556169, "max_drawdown": -0.3859679635870308, "total_return": 0.5539441118729698, "turnover": 1.2547233236306168, "n_trades": 44}, "oos": {"cagr": 0.108296230690758, "ann_vol": 0.1518973405188086, "sharpe": 0.7528105354148579, "sharpe_excess": 0.4649016714596883, "max_drawdown": -0.17075573365063512, "total_return": 0.4314094477910908, "turnover": 0.3059032219378114, "n_trades": 33}, "full": {"cagr": 0.1212762501105571, "ann_vol": 0.1948396026925053, "sharpe": 0.6855678862615036, "sharpe_excess": 0.5556169856500335, "max_drawdown": -0.3859679635870308, "total_return": 1.2243302830743015, "turnover": 1.5606265455684283, "n_trades": 77}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.14344577115382018, "ann_vol": 0.21842705483478564, "sharpe": 0.7237385114497562, "sharpe_excess": 0.6920375404687596, "max_drawdown": -0.33138833582848204, "total_return": 0.5978039488137654, "turnover": 0.9985017481269356, "n_trades": 1}, "oos": {"cagr": 0.18885304276902715, "ann_vol": 0.15715587811594453, "sharpe": 1.1792646854706692, "sharpe_excess": 0.9005721045541761, "max_drawdown": -0.17655165126998362, "total_return": 0.8283284818667738, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.16590258103783673, "ann_vol": 0.1902561729653212, "sharpe": 0.9024187859783644, "sharpe_excess": 0.7693777888076746, "max_drawdown": -0.33138833582848204, "total_return": 1.9213104680553958, "turnover": 0.9985017481269356, "n_trades": 1}}}
```
