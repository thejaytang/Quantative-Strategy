# backtest_results — 1041_some_properties_of_euler_capital_allocat

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C472；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1041_some_properties_of_euler_capital_allocat && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 10:43:31 CET；耗时：9s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1041_some_properties_of_euler_capital_allocat/logs/run_20261129_104331.log
- 日志 sha256：178ac98ba172ae98f998a5b1d2bac2a3f9ae95492e38a00e6a0e0dcb8f49c392
- 全样本 n_trades：960
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T09:40:43+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-adjusted open and close, explicit ex-date cash distributions for total returns
ROBUSTNESS (IS only)
  lookback_210 {"cagr": 0.0621372374788518, "ann_vol": 0.05498357735729286, "sharpe": 1.1240120674235647, "sharpe_excess": 1.0478880902711663, "max_drawdown": -0.09615504862890822, "total_return": 0.8255376099538632, "turnover": 1.2070644034495523, "n_trades": 600}
  lookback_294 {"cagr": 0.05972911578886331, "ann_vol": 0.05479063784534829, "sharpe": 1.086339357982896, "sharpe_excess": 1.0099828708235679, "max_drawdown": -0.1031885797412504, "total_return": 0.7846322949931488, "turnover": 1.0076798507440186, "n_trades": 600}
  confidence_925 {"cagr": 0.060478870862626266, "ann_vol": 0.05430248673133951, "sharpe": 1.108640786796565, "sharpe_excess": 1.031669682373916, "max_drawdown": -0.09494867509094418, "total_return": 0.797278611185928, "turnover": 0.9745170738086855, "n_trades": 600}
  confidence_975 {"cagr": 0.058146714256443355, "ann_vol": 0.055196776344389346, "sharpe": 1.0516690545292993, "sharpe_excess": 0.9758441089632217, "max_drawdown": -0.10536250673468217, "total_return": 0.7582039842232586, "turnover": 1.2667881134845997, "n_trades": 600}
  pooled_es {"cagr": 0.059663783273613546, "ann_vol": 0.05463858272493277, "sharpe": 1.088079719640099, "sharpe_excess": 1.0114954082366197, "max_drawdown": -0.1020203681284001, "total_return": 0.7835341161143949, "turnover": 0.8092726005128775, "n_trades": 600}
  double_friction {"cagr": 0.058662191387678364, "ann_vol": 0.0546619406540234, "sharpe": 1.0703359165407216, "sharpe_excess": 0.9939073629412599, "max_drawdown": -0.10458201080282326, "total_return": 0.7667742331299747, "turnover": 1.102525454849454, "n_trades": 600}
IS: {"cagr": 0.05982916326687948, "ann_vol": 0.05465460175707136, "sharpe": 1.0906342793152122, "sharpe_excess": 1.0141560320174354, "max_drawdown": -0.10305441849534291, "total_return": 0.7863151794892227, "turnover": 1.1027162954747225, "n_trades": 600}
OOS: {"cagr": 0.04930910684956413, "ann_vol": 0.08495125824707422, "sharpe": 0.6091078811750138, "sharpe_excess": 0.30125716003674957, "max_drawdown": -0.17790083855938832, "total_return": 0.3337942836560257, "turnover": 0.9446504544007767, "n_trades": 360}
FULL: {"cagr": 0.05587445627977927, "ann_vol": 0.06760790330781108, "sharpe": 0.8380861651488127, "sharpe_excess": 0.654576548179231, "max_drawdown": -0.17790083855938854, "total_return": 1.3825769752107244, "turnover": 1.0434808858476077, "n_trades": 960}
BENCHMARK: {"name": "Same ETFs, monthly equal weight", "is": {"cagr": 0.05221981847005286, "ann_vol": 0.06677333734101609, "sharpe": 0.7957852912930851, "sharpe_excess": 0.7329200003886147, "max_drawdown": -0.14671800691971315, "total_return": 0.6623171209935794, "turnover": 0.4106378390532026, "n_trades": 600}, "oos": {"cagr": 0.07930362637406296, "ann_vol": 0.0930699775546551, "sharpe": 0.8666522003925294, "sharpe_excess": 0.5855197645779784, "max_drawdown": -0.17959007188489617, "total_return": 0.5788313017336051, "turnover": 0.3283281810082385, "n_trades": 360}, "full": {"cagr": 0.06228896277092466, "ann_vol": 0.07767129595660187, "sharpe": 0.8169192025321325, "sharpe_excess": 0.6570179589509544, "max_drawdown": -0.1795900718848965, "total_return": 1.6245183040323266, "turnover": 0.37979217197273396, "n_trades": 960}}
MAX_ES_BUDGET_ERROR: 0.00000038
PARAM_COMBOS_TRIED: 7
RESULTS_JSON: {"strategy": "1041_ some_properties_of_euler_capital_allocat", "data_range": "2010-01-04 to 2025-12-31", "is": {"cagr": 0.05982916326687948, "ann_vol": 0.05465460175707136, "sharpe": 1.0906342793152122, "sharpe_excess": 1.0141560320174354, "max_drawdown": -0.10305441849534291, "total_return": 0.7863151794892227, "turnover": 1.1027162954747225, "n_trades": 600}, "oos": {"cagr": 0.04930910684956413, "ann_vol": 0.08495125824707422, "sharpe": 0.6091078811750138, "sharpe_excess": 0.30125716003674957, "max_drawdown": -0.17790083855938832, "total_return": 0.3337942836560257, "turnover": 0.9446504544007767, "n_trades": 360}, "full": {"cagr": 0.05587445627977927, "ann_vol": 0.06760790330781108, "sharpe": 0.8380861651488127, "sharpe_excess": 0.654576548179231, "max_drawdown": -0.17790083855938854, "total_return": 1.3825769752107244, "turnover": 1.0434808858476077, "n_trades": 960}, "benchmark": {"name": "Same ETFs, monthly equal weight", "is": {"cagr": 0.05221981847005286, "ann_vol": 0.06677333734101609, "sharpe": 0.7957852912930851, "sharpe_excess": 0.7329200003886147, "max_drawdown": -0.14671800691971315, "total_return": 0.6623171209935794, "turnover": 0.4106378390532026, "n_trades": 600}, "oos": {"cagr": 0.07930362637406296, "ann_vol": 0.0930699775546551, "sharpe": 0.8666522003925294, "sharpe_excess": 0.5855197645779784, "max_drawdown": -0.17959007188489617, "total_return": 0.5788313017336051, "turnover": 0.3283281810082385, "n_trades": 360}, "full": {"cagr": 0.06228896277092466, "ann_vol": 0.07767129595660187, "sharpe": 0.8169192025321325, "sharpe_excess": 0.6570179589509544, "max_drawdown": -0.1795900718848965, "total_return": 1.6245183040323266, "turnover": 0.37979217197273396, "n_trades": 960}}}
```
