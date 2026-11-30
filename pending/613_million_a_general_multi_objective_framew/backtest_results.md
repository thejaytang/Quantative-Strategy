# backtest_results — 613_million_a_general_multi_objective_framew

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C207；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/613_million_a_general_multi_objective_framew && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:28:19 CET；耗时：24s；退出码：0
- 日志路径：/workspace/investment-system/strategies/613_million_a_general_multi_objective_framew/logs/run_20261127_182819.log
- 日志 sha256：44790a2be324a6b7c419a1bbbd0b308b9cee9edf26b00c37461e1d71f91afb7e
- 全样本 n_trades：832
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:26:52+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False split-normalized OHLC with ex-date distributions reinvested at the open
ROBUSTNESS (IS only): default {"cagr": 0.09622416609292772, "ann_vol": 0.13280894693557313, "sharpe": 0.7584824368689392, "sharpe_excess": 0.7401203395549696, "max_drawdown": -0.18989349542803247, "total_return": 1.282764041292105, "turnover": 7.760593152649997, "n_trades": 512}
ROBUSTNESS (IS only): feature_50_sessions {"cagr": 0.09843311192296889, "ann_vol": 0.13249813006628336, "sharpe": 0.7751301363986577, "sharpe_excess": 0.756732522314886, "max_drawdown": -0.18424403768948627, "total_return": 1.3244239661811892, "turnover": 8.026819493715674, "n_trades": 514}
ROBUSTNESS (IS only): feature_70_sessions {"cagr": 0.09259459246752821, "ann_vol": 0.1307162776342833, "sharpe": 0.7431071578299684, "sharpe_excess": 0.724411136946678, "max_drawdown": -0.1809549005243214, "total_return": 1.2157510290658475, "turnover": 6.780972006608689, "n_trades": 512}
ROBUSTNESS (IS only): target_12_percent {"cagr": 0.09509044481605589, "ann_vol": 0.12712066148740436, "sharpe": 0.7783984107035885, "sharpe_excess": 0.7591700523156195, "max_drawdown": -0.15893777477042093, "total_return": 1.2616412449388275, "turnover": 6.5350011119134, "n_trades": 573}
ROBUSTNESS (IS only): target_16_percent {"cagr": 0.09237084529090533, "ann_vol": 0.13865298015286578, "sharpe": 0.7068913551306905, "sharpe_excess": 0.6893859740279689, "max_drawdown": -0.2159296501455592, "total_return": 1.2116777858748202, "turnover": 8.540982711915822, "n_trades": 510}
ROBUSTNESS (IS only): higher_execution_cost {"cagr": 0.08605873942945808, "ann_vol": 0.13290298194689945, "sharpe": 0.6879207798138086, "sharpe_excess": 0.6696468908506943, "max_drawdown": -0.19143445299004724, "total_return": 1.099475117793319, "turnover": 7.7559812368141445, "n_trades": 512}
PARAM_COMBOS_TRIED: 6
RISK_TARGET_BELOW_MINIMUM: 43/192 rebalances
IS: {"cagr": 0.09622416609292772, "ann_vol": 0.13280894693557313, "sharpe": 0.7584824368689392, "sharpe_excess": 0.7401203395549696, "max_drawdown": -0.18989349542803247, "total_return": 1.282764041292105, "turnover": 7.760593152649997, "n_trades": 512}
OOS: {"cagr": 0.10898137593895951, "ann_vol": 0.15819766126305623, "sharpe": 0.7333491477645678, "sharpe_excess": 0.5733910101033342, "max_drawdown": -0.287439508009561, "total_return": 1.0594757651908862, "turnover": 3.573131015172438, "n_trades": 320}
FULL: {"cagr": 0.10178570367310624, "ann_vol": 0.1444454323171386, "sharpe": 0.7436492265713692, "sharpe_excess": 0.6575762214483363, "max_drawdown": -0.2874395080095611, "total_return": 3.7012972206903196, "turnover": 5.929098778405339, "n_trades": 832}
BENCHMARK SPY IS: {"cagr": 0.11519545533518705, "ann_vol": 0.14912969109289204, "sharpe": 0.8059736255516451, "sharpe_excess": 0.7894857603534825, "max_drawdown": -0.19351847234803576, "total_return": 1.6632216655285865, "turnover": 0.11121844573810917, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.172239690913077, "ann_vol": 0.19775918282342783, "sharpe": 0.902957595356777, "sharpe_excess": 0.7749890788098706, "max_drawdown": -0.33722737548691095, "total_return": 2.0340271018741847, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.13979546591500536, "ann_vol": 0.17208489214701153, "sharpe": 0.8468249281064849, "sharpe_excess": 0.7745365814843979, "max_drawdown": -0.33722737548691073, "total_return": 7.080286711512196, "turnover": 0.06257419511706738, "n_trades": 1}
STATUS: 已回测
RESULTS_JSON: {"strategy": "613_million_a_general_multi_objective_framew", "data_range": {"start": "2010-01-04", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.09622416609292772, "ann_vol": 0.13280894693557313, "sharpe": 0.7584824368689392, "sharpe_excess": 0.7401203395549696, "max_drawdown": -0.18989349542803247, "total_return": 1.282764041292105, "turnover": 7.760593152649997, "n_trades": 512}, "oos": {"cagr": 0.10898137593895951, "ann_vol": 0.15819766126305623, "sharpe": 0.7333491477645678, "sharpe_excess": 0.5733910101033342, "max_drawdown": -0.287439508009561, "total_return": 1.0594757651908862, "turnover": 3.573131015172438, "n_trades": 320}, "full": {"cagr": 0.10178570367310624, "ann_vol": 0.1444454323171386, "sharpe": 0.7436492265713692, "sharpe_excess": 0.6575762214483363, "max_drawdown": -0.2874395080095611, "total_return": 3.7012972206903196, "turnover": 5.929098778405339, "n_trades": 832}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.11519545533518705, "ann_vol": 0.14912969109289204, "sharpe": 0.8059736255516451, "sharpe_excess": 0.7894857603534825, "max_drawdown": -0.19351847234803576, "total_return": 1.6632216655285865, "turnover": 0.11121844573810917, "n_trades": 1}, "oos": {"cagr": 0.172239690913077, "ann_vol": 0.19775918282342783, "sharpe": 0.902957595356777, "sharpe_excess": 0.7749890788098706, "max_drawdown": -0.33722737548691095, "total_return": 2.0340271018741847, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13979546591500536, "ann_vol": 0.17208489214701153, "sharpe": 0.8468249281064849, "sharpe_excess": 0.7745365814843979, "max_drawdown": -0.33722737548691073, "total_return": 7.080286711512196, "turnover": 0.06257419511706738, "n_trades": 1}}}
```
