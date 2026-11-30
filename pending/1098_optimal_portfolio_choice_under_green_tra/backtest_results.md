# backtest_results — 1098_optimal_portfolio_choice_under_green_tra

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C558；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1098_optimal_portfolio_choice_under_green_tra && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:50:52 CET；耗时：15s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1098_optimal_portfolio_choice_under_green_tra/logs/run_20261129_145052.log
- 日志 sha256：dd5728195c09fc9a2efb1b587e363e0354450ce59d706d2986ce97bfcb59f373
- 全样本 n_trades：172
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T13:47:02+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted open/close (auto_adjust=False), ex-date distributions reinvested at open
ROBUSTNESS (IS only)
annual_intensity=0.075 {"cagr": 0.018106504422980674, "ann_vol": 0.14251111245829326, "sharpe": 0.1972847713894852, "sharpe_excess": 0.16029266268787382, "max_drawdown": -0.45967505549738275, "total_return": 0.15404300947579452, "turnover": 3.497010605553564, "n_trades": 120}
annual_intensity=0.125 {"cagr": 0.01883417863483894, "ann_vol": 0.14142099777418926, "sharpe": 0.20272564883245858, "sharpe_excess": 0.1654459397824257, "max_drawdown": -0.4459030966252022, "total_return": 0.16064503725239931, "turnover": 3.036861132013482, "n_trades": 114}
annual_intensity=0 {"cagr": 0.03620399826036724, "ann_vol": 0.14753505369958472, "sharpe": 0.31497473729547043, "sharpe_excess": 0.27922535599123194, "max_drawdown": -0.407043264518826, "total_return": 0.3283635396012401, "turnover": 2.9930029843999604, "n_trades": 102}
ambiguity=1.5 {"cagr": 0.018107402988098542, "ann_vol": 0.14220177091304476, "sharpe": 0.19738898671151683, "sharpe_excess": 0.16031540914850317, "max_drawdown": -0.45293683855244404, "total_return": 0.15405114165821443, "turnover": 3.321985333285428, "n_trades": 116}
ambiguity=2.5 {"cagr": 0.018604272989925397, "ann_vol": 0.14158176194154934, "sharpe": 0.2010800587031033, "sharpe_excess": 0.16384468989006526, "max_drawdown": -0.45085831044398095, "total_return": 0.15855559305536904, "turnover": 3.331263025651348, "n_trades": 116}
IS: {"cagr": 0.018372475474507155, "ann_vol": 0.1418691719037639, "sharpe": 0.19935470553622184, "sharpe_excess": 0.16219449806227546, "max_drawdown": -0.4518198210537927, "total_return": 0.15645228688216894, "turnover": 3.3264744584502846, "n_trades": 116}
BENCHMARK SPY IS: {"cagr": 0.1452964981349374, "ann_vol": 0.1279106031440531, "sharpe": 1.1249357568642628, "sharpe_excess": 1.0832260552670363, "max_drawdown": -0.19351847234803565, "total_return": 1.9539848067662033, "turnover": 0.1251859159883279, "n_trades": 1}
OOS: {"cagr": 0.10572487212191684, "ann_vol": 0.2829890651000013, "sharpe": 0.49763317624554165, "sharpe_excess": 0.40520909187244564, "max_drawdown": -0.46721947321808244, "total_return": 0.8246923926720793, "turnover": 2.4756067250518003, "n_trades": 56}
BENCHMARK SPY OOS: {"cagr": 0.15035271956882035, "ann_vol": 0.20744531436948352, "sharpe": 0.7793599405270939, "sharpe_excess": 0.6531625108342651, "max_drawdown": -0.3372273754869112, "total_return": 1.3121742991252474, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.05491672083856303, "ann_vol": 0.21403127951444662, "sharpe": 0.3574080399696126, "sharpe_excess": 0.29098798051778674, "max_drawdown": -0.46721947321808266, "total_return": 1.1101696903621288, "turnover": 2.961954986301161, "n_trades": 172}
BENCHMARK SPY FULL: {"cagr": 0.14745990261168762, "ann_vol": 0.1666708195957608, "sharpe": 0.9090359260731773, "sharpe_excess": 0.8235020526300574, "max_drawdown": -0.33722737548691073, "total_return": 5.83012775021132, "turnover": 0.07155513152514652, "n_trades": 1}
EXECUTION_CHECK: lag_sessions=1, min_cash=0.00000000
BACKTEST_STATUS: 已回测（待复核）
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "1098_ optimal_portfolio_choice_under_green_tra", "data_range": {"start": "2012-01-03", "end": "2025-12-31", "is_end": "2019-12-31", "oos_start": "2020-01-02"}, "is": {"cagr": 0.018372475474507155, "ann_vol": 0.1418691719037639, "sharpe": 0.19935470553622184, "sharpe_excess": 0.16219449806227546, "max_drawdown": -0.4518198210537927, "total_return": 0.15645228688216894, "turnover": 3.3264744584502846, "n_trades": 116}, "oos": {"cagr": 0.10572487212191684, "ann_vol": 0.2829890651000013, "sharpe": 0.49763317624554165, "sharpe_excess": 0.40520909187244564, "max_drawdown": -0.46721947321808244, "total_return": 0.8246923926720793, "turnover": 2.4756067250518003, "n_trades": 56}, "full": {"cagr": 0.05491672083856303, "ann_vol": 0.21403127951444662, "sharpe": 0.3574080399696126, "sharpe_excess": 0.29098798051778674, "max_drawdown": -0.46721947321808266, "total_return": 1.1101696903621288, "turnover": 2.961954986301161, "n_trades": 172}, "benchmark": {"cagr": 0.14745990261168762, "ann_vol": 0.1666708195957608, "sharpe": 0.9090359260731773, "sharpe_excess": 0.8235020526300574, "max_drawdown": -0.33722737548691073, "total_return": 5.83012775021132, "turnover": 0.07155513152514652, "n_trades": 1}}
```
