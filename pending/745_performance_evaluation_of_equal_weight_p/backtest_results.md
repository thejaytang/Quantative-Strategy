# backtest_results — 745_performance_evaluation_of_equal_weight_p

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C297；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/745_performance_evaluation_of_equal_weight_p && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:36:40 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/745_performance_evaluation_of_equal_weight_p/logs/run_20261127_193640.log
- 日志 sha256：9c00d73a4d1978786552660c57aae2215662ab2db3ef93e7e1234beced8b4cc5
- 全样本 n_trades：61
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:34:34.886596+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False), ex-date distributions reinvested at open
DATA_SNAPSHOT_SHA256: ab743efcb2509e5ffad7c89fb022930bfc8d5f85de22c1613376995af82f7361
EXECUTION max_sharpe: first_signal=2013-01-02 first_fill=2013-01-03 rebalances=13
MAX_SHARPE IS: {"cagr": 0.15598381822360197, "ann_vol": 0.15368324965579472, "sharpe": 1.0204597825225878, "sharpe_excess": 0.9807964889285228, "max_drawdown": -0.18204666238034461, "total_return": 1.7552605004188173, "turnover": 0.6622691339453063, "n_trades": 32}
MAX_SHARPE OOS: {"cagr": 0.20970932074271054, "ann_vol": 0.25205341612086074, "sharpe": 0.8815202180714485, "sharpe_excess": 0.7776380133618, "max_drawdown": -0.3108991935742419, "total_return": 2.1244513300714574, "turnover": 0.5210479771673011, "n_trades": 29}
MAX_SHARPE FULL: {"cagr": 0.1804569322345655, "ann_vol": 0.2049756793899857, "sharpe": 0.9121586119995565, "sharpe_excess": 0.8372376930360945, "max_drawdown": -0.310899193574242, "total_return": 7.6086773352269415, "turnover": 0.5971432916146543, "n_trades": 61}
EXECUTION min_variance: first_signal=2013-01-02 first_fill=2013-01-03 rebalances=13
MIN_VARIANCE IS: {"cagr": 0.12153286995291923, "ann_vol": 0.11941320264330155, "sharpe": 1.020489934543582, "sharpe_excess": 0.9692443917398013, "max_drawdown": -0.1629189688951872, "total_return": 1.2299170679431803, "turnover": 0.34294272759905364, "n_trades": 44}
MIN_VARIANCE OOS: {"cagr": 0.08542376885059988, "ann_vol": 0.17049541971425014, "sharpe": 0.5660470321882692, "sharpe_excess": 0.4126940325238743, "max_drawdown": -0.29989247275520403, "total_return": 0.6331681324016367, "turnover": 0.16180621358037134, "n_trades": 44}
MIN_VARIANCE FULL: {"cagr": 0.10473384121989038, "ann_vol": 0.1451990835252016, "sharpe": 0.7587430819465052, "sharpe_excess": 0.653040920337525, "max_drawdown": -0.2998924727552037, "total_return": 2.6418294932632818, "turnover": 0.2594094361188784, "n_trades": 88}
EXECUTION equal_weight: first_signal=2013-01-02 first_fill=2013-01-03 rebalances=13
EQUAL_WEIGHT IS: {"cagr": 0.1186040997819513, "ann_vol": 0.1297094669638803, "sharpe": 0.9292097922772932, "sharpe_excess": 0.8822401739927439, "max_drawdown": -0.21071696736200052, "total_return": 1.1895180327525101, "turnover": 0.2488548706449999, "n_trades": 70}
EQUAL_WEIGHT OOS: {"cagr": 0.187332057426002, "ann_vol": 0.1970921151169647, "sharpe": 0.9703140015228002, "sharpe_excess": 0.8376540696853259, "max_drawdown": -0.36594368452417936, "total_return": 1.7941484545074338, "turnover": 0.18510977319136485, "n_trades": 60}
EQUAL_WEIGHT FULL: {"cagr": 0.1497900914430803, "ann_vol": 0.164243232360121, "sharpe": 0.9323847844472112, "sharpe_excess": 0.839034339310316, "max_drawdown": -0.36594368452417936, "total_return": 5.1178384273315665, "turnover": 0.2194580489446691, "n_trades": 130}
ROBUSTNESS (IS only, maximum Sharpe):
lookback_1134: {"cagr": 0.15116228012098865, "ann_vol": 0.16191037889134888, "sharpe": 0.9509140258133236, "sharpe_excess": 0.9132905826112987, "max_drawdown": -0.22781785855292902, "total_return": 1.6759047125772852, "turnover": 0.8458183583911714, "n_trades": 39}
lookback_1386: {"cagr": 0.1718809167386961, "ann_vol": 0.16018095370216998, "sharpe": 1.070894069027881, "sharpe_excess": 1.0328739586149986, "max_drawdown": -0.22069912569062855, "total_return": 2.031361151744214, "turnover": 0.7353680923150746, "n_trades": 35}
friction_2x: {"cagr": 0.15521830069803833, "ann_vol": 0.1537279302126357, "sharpe": 1.0158968939309048, "sharpe_excess": 0.9762430260830117, "max_drawdown": -0.18204666238034373, "total_return": 1.7425281128186283, "turnover": 0.6620072029016819, "n_trades": 32}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "745_performance_evaluation_of_equal_weight_p", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.15598381822360197, "ann_vol": 0.15368324965579472, "sharpe": 1.0204597825225878, "sharpe_excess": 0.9807964889285228, "max_drawdown": -0.18204666238034461, "total_return": 1.7552605004188173, "turnover": 0.6622691339453063, "n_trades": 32}, "oos": {"cagr": 0.20970932074271054, "ann_vol": 0.25205341612086074, "sharpe": 0.8815202180714485, "sharpe_excess": 0.7776380133618, "max_drawdown": -0.3108991935742419, "total_return": 2.1244513300714574, "turnover": 0.5210479771673011, "n_trades": 29}, "full": {"cagr": 0.1804569322345655, "ann_vol": 0.2049756793899857, "sharpe": 0.9121586119995565, "sharpe_excess": 0.8372376930360945, "max_drawdown": -0.310899193574242, "total_return": 7.6086773352269415, "turnover": 0.5971432916146543, "n_trades": 61}, "benchmark": {"cagr": 0.1497900914430803, "ann_vol": 0.164243232360121, "sharpe": 0.9323847844472112, "sharpe_excess": 0.839034339310316, "max_drawdown": -0.36594368452417936, "total_return": 5.1178384273315665, "turnover": 0.2194580489446691, "n_trades": 130}}
```
