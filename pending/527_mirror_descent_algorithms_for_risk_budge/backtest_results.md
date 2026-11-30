# backtest_results — 527_mirror_descent_algorithms_for_risk_budge

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C152；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/527_mirror_descent_algorithms_for_risk_budge && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:16:12 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/527_mirror_descent_algorithms_for_risk_budge/logs/run_20261127_091612.log
- 日志 sha256：24537f3a510ac930247dc391c3f6d2605f2f61b0ef39c741a9cbd9005c0ff4cd
- 全样本 n_trades：768
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:15:08+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, dividend- and split-adjusted daily close
ROBUSTNESS (IS only)
{"case": {"lookback_sessions": 252, "trading_cost_bps": 2.0, "slippage_bps": 3.0}, "cagr": 0.10601334143167573, "ann_vol": 0.0730521134130365, "sharpe": 1.416124523135571, "sharpe_excess": 1.3587507218178312, "max_drawdown": -0.08091008829109092, "total_return": 1.7346959557108308, "turnover": 0.5234234126694121, "n_trades": 480}
{"case": {"lookback_sessions": 231, "trading_cost_bps": 2.0, "slippage_bps": 3.0}, "cagr": 0.10743521368663767, "ann_vol": 0.07288028382318916, "sharpe": 1.4369258183073617, "sharpe_excess": 1.3794537544335532, "max_drawdown": -0.08055921291444212, "total_return": 1.770000345702027, "turnover": 0.5512679570324592, "n_trades": 480}
{"case": {"lookback_sessions": 273, "trading_cost_bps": 2.0, "slippage_bps": 3.0}, "cagr": 0.10632769007505893, "ann_vol": 0.07318188567541377, "sharpe": 1.4176280898375662, "sharpe_excess": 1.3603360950998757, "max_drawdown": -0.08167852505623308, "total_return": 1.7424660253071544, "turnover": 0.5254030411060561, "n_trades": 480}
{"case": {"lookback_sessions": 252, "trading_cost_bps": 4.0, "slippage_bps": 6.0}, "cagr": 0.10572393888688225, "ann_vol": 0.0730525757324812, "sharpe": 1.4125323027601473, "sharpe_excess": 1.3551679121194276, "max_drawdown": -0.08094273723373235, "total_return": 1.7275600236352315, "turnover": 0.5233636075267674, "n_trades": 480}
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.10601334143167573, "ann_vol": 0.0730521134130365, "sharpe": 1.416124523135571, "sharpe_excess": 1.3587507218178312, "max_drawdown": -0.08091008829109092, "total_return": 1.7346959557108308, "turnover": 0.5234234126694121, "n_trades": 480}
OOS: {"cagr": 0.10228086892720345, "ann_vol": 0.11736258395422533, "sharpe": 0.8885595858598684, "sharpe_excess": 0.6657799600573648, "max_drawdown": -0.24830281001571342, "total_return": 0.790945266936987, "turnover": 0.42311420958188295, "n_trades": 288}
FULL: {"cagr": 0.10461311338854906, "ann_vol": 0.09217314752769762, "sharpe": 1.1257396541404168, "sharpe_excess": 0.9911798529079413, "max_drawdown": -0.24830281001571386, "total_return": 3.8976907783920156, "turnover": 0.48583238924595434, "n_trades": 768}
BENCHMARK monthly_equal_weight IS: {"cagr": 0.10922048365138415, "ann_vol": 0.08160683162384039, "sharpe": 1.3112767289966538, "sharpe_excess": 1.2592827647413782, "max_drawdown": -0.08948594212460437, "total_return": 1.8149082258101612, "turnover": 0.44020289307494204, "n_trades": 480}
BENCHMARK monthly_equal_weight OOS: {"cagr": 0.12715224566428995, "ann_vol": 0.1306164985966994, "sharpe": 0.9818649186137594, "sharpe_excess": 0.7815822232842666, "max_drawdown": -0.25513826577352483, "total_return": 1.0467762241247165, "turnover": 0.3310659147387335, "n_trades": 288}
BENCHMARK monthly_equal_weight FULL: {"cagr": 0.11590677045738795, "ann_vol": 0.10273563583523984, "sharpe": 1.1190697586322036, "sharpe_excess": 0.998078088567004, "max_drawdown": -0.25513826577352383, "total_return": 4.761487229681333, "turnover": 0.3993036477143549, "n_trades": 768}
RESULTS_JSON: {"strategy": "527_mirror_descent_algorithms_for_risk_budge", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.10601334143167573, "ann_vol": 0.0730521134130365, "sharpe": 1.416124523135571, "sharpe_excess": 1.3587507218178312, "max_drawdown": -0.08091008829109092, "total_return": 1.7346959557108308, "turnover": 0.5234234126694121, "n_trades": 480}, "oos": {"cagr": 0.10228086892720345, "ann_vol": 0.11736258395422533, "sharpe": 0.8885595858598684, "sharpe_excess": 0.6657799600573648, "max_drawdown": -0.24830281001571342, "total_return": 0.790945266936987, "turnover": 0.42311420958188295, "n_trades": 288}, "full": {"cagr": 0.10461311338854906, "ann_vol": 0.09217314752769762, "sharpe": 1.1257396541404168, "sharpe_excess": 0.9911798529079413, "max_drawdown": -0.24830281001571386, "total_return": 3.8976907783920156, "turnover": 0.48583238924595434, "n_trades": 768}, "benchmark": {"name": "monthly_equal_weight", "is": {"cagr": 0.10922048365138415, "ann_vol": 0.08160683162384039, "sharpe": 1.3112767289966538, "sharpe_excess": 1.2592827647413782, "max_drawdown": -0.08948594212460437, "total_return": 1.8149082258101612, "turnover": 0.44020289307494204, "n_trades": 480}, "oos": {"cagr": 0.12715224566428995, "ann_vol": 0.1306164985966994, "sharpe": 0.9818649186137594, "sharpe_excess": 0.7815822232842666, "max_drawdown": -0.25513826577352483, "total_return": 1.0467762241247165, "turnover": 0.3310659147387335, "n_trades": 288}, "full": {"cagr": 0.11590677045738795, "ann_vol": 0.10273563583523984, "sharpe": 1.1190697586322036, "sharpe_excess": 0.998078088567004, "max_drawdown": -0.25513826577352383, "total_return": 4.761487229681333, "turnover": 0.3993036477143549, "n_trades": 768}}}
```
