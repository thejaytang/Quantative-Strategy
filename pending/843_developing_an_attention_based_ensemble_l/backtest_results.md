# backtest_results — 843_developing_an_attention_based_ensemble_l

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C475；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/843_developing_an_attention_based_ensemble_l && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 04:14:35 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/843_developing_an_attention_based_ensemble_l/logs/run_20261128_041435.log
- 日志 sha256：77ef4c2fc749f27f94f4f5f7d6e32bb3c2a833c24691dd8c397e1caedf636ead
- 全样本 n_trades：579
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T03:12:27+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus ex-date opening reinvestment of cash distributions
ROBUSTNESS (IS only)
DC thresholds x0.8: {"cagr": 0.09809253105424065, "ann_vol": 0.17308528666702955, "sharpe": 0.6275203131548668, "sharpe_excess": 0.5978225449377107, "max_drawdown": -0.35496335090589426, "total_return": 1.318817885287435, "turnover": 16.959114255574814, "n_trades": 367}
DC thresholds x1.2: {"cagr": 0.06745813207878615, "ann_vol": 0.1669325395053392, "sharpe": 0.4749805267182069, "sharpe_excess": 0.44422300311860347, "max_drawdown": -0.314736348481507, "total_return": 0.7981260829252839, "turnover": 16.847609244520545, "n_trades": 366}
Costs and slippage x2: {"cagr": 0.10263420880064067, "ann_vol": 0.1764229657508405, "sharpe": 0.642162155602547, "sharpe_excess": 0.6130670801740168, "max_drawdown": -0.3450752354098443, "total_return": 1.406456541377644, "turnover": 18.161153371297264, "n_trades": 378}
IS: {"cagr": 0.11879330327276483, "ann_vol": 0.17637967789215211, "sharpe": 0.7247863959359596, "sharpe_excess": 0.6956712498309653, "max_drawdown": -0.3429761162290317, "total_return": 1.7426372361025444, "turnover": 18.175667660556105, "n_trades": 378}
BENCHMARK SPY IS: {"cagr": 0.1493391650433793, "ann_vol": 0.16417033169784656, "sharpe": 0.9305459907028196, "sharpe_excess": 0.8990592677507387, "max_drawdown": -0.3372273754869106, "total_return": 2.4939302659617204, "turnover": 0.11116934267155812, "n_trades": 1}
OOS: {"cagr": 0.1710255826031124, "ann_vol": 0.17150461784253765, "sharpe": 1.0064562167719726, "sharpe_excess": 0.8276776521743469, "max_drawdown": -0.19324980440785122, "total_return": 1.1951867388799013, "turnover": 16.291995770449912, "n_trades": 201}
BENCHMARK SPY OOS: {"cagr": 0.1440071482391183, "ann_vol": 0.17115851724596545, "sharpe": 0.871582701066636, "sharpe_excess": 0.6925012240201242, "max_drawdown": -0.2449234010504281, "total_return": 0.9542692126189212, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.1371431113264503, "ann_vol": 0.17463796707883852, "sharpe": 0.8234243504728255, "sharpe_excess": 0.7419307659924974, "max_drawdown": -0.3429761162290317, "total_return": 5.020600890250557, "turnover": 17.50407441564608, "n_trades": 579}
BENCHMARK SPY FULL: {"cagr": 0.14743527457492545, "ann_vol": 0.16667124154761792, "sharpe": 0.908905193873118, "sharpe_excess": 0.8233717545802309, "max_drawdown": -0.3372273754869106, "total_return": 5.828080349806405, "turnover": 0.07153368214519293, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
已回测
RESULTS_JSON: {"strategy": "843_developing_an_attention_based_ensemble_l", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.11879330327276483, "ann_vol": 0.17637967789215211, "sharpe": 0.7247863959359596, "sharpe_excess": 0.6956712498309653, "max_drawdown": -0.3429761162290317, "total_return": 1.7426372361025444, "turnover": 18.175667660556105, "n_trades": 378}, "oos": {"cagr": 0.1710255826031124, "ann_vol": 0.17150461784253765, "sharpe": 1.0064562167719726, "sharpe_excess": 0.8276776521743469, "max_drawdown": -0.19324980440785122, "total_return": 1.1951867388799013, "turnover": 16.291995770449912, "n_trades": 201}, "full": {"cagr": 0.1371431113264503, "ann_vol": 0.17463796707883852, "sharpe": 0.8234243504728255, "sharpe_excess": 0.7419307659924974, "max_drawdown": -0.3429761162290317, "total_return": 5.020600890250557, "turnover": 17.50407441564608, "n_trades": 579}, "benchmark": {"cagr": 0.14743527457492545, "ann_vol": 0.16667124154761792, "sharpe": 0.908905193873118, "sharpe_excess": 0.8233717545802309, "max_drawdown": -0.3372273754869106, "total_return": 5.828080349806405, "turnover": 0.07153368214519293, "n_trades": 1}}
```
