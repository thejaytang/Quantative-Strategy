# backtest_results — 1033_on_cost_sensitive_distributionally_robus

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C460；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1033_on_cost_sensitive_distributionally_robus && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 08:40:00 CET；耗时：5s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1033_on_cost_sensitive_distributionally_robus/logs/run_20261129_084000.log
- 日志 sha256：fd95bf6b496b839b9cdf6b8de0954ec7bf131a1d798d547dba3821ef36ebd4e4
- 全样本 n_trades：592
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T04:44:58+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close with explicit cash distributions
ROBUSTNESS (IS only)
  lower_radius: {'cagr': 0.08530317034914381, 'ann_vol': 0.15979851036514858, 'sharpe': 0.5925394140923624, 'sharpe_excess': 0.5560694300699714, 'max_drawdown': -0.3135830867586694, 'total_return': 0.924276595082177, 'turnover': 3.3761161458710536, 'n_trades': 371}
  higher_radius: {'cagr': 0.06488345570685894, 'ann_vol': 0.14486286353433692, 'sharpe': 0.5067120868941515, 'sharpe_excess': 0.4664579659359861, 'max_drawdown': -0.3054799741554368, 'total_return': 0.6531349080527054, 'turnover': 2.993257554293213, 'n_trades': 343}
  shorter_lookback: {'cagr': 0.10269356992283574, 'ann_vol': 0.1513069979138877, 'sharpe': 0.7221589966272184, 'sharpe_excess': 0.6835598844781816, 'max_drawdown': -0.316035011129593, 'total_return': 1.1850947080323904, 'turnover': 3.6574731929589617, 'n_trades': 352}
  longer_lookback: {'cagr': 0.0918868034741036, 'ann_vol': 0.1550546489899104, 'sharpe': 0.6448281481172915, 'sharpe_excess': 0.6072514816786934, 'max_drawdown': -0.30551432170925696, 'total_return': 1.0196189578183312, 'turnover': 2.6271849175558737, 'n_trades': 361}
  higher_cost: {'cagr': 0.07290315963316907, 'ann_vol': 0.1521085286013052, 'sharpe': 0.5389973443419956, 'sharpe_excess': 0.500664206604273, 'max_drawdown': -0.3054921121826214, 'total_return': 0.755346760802224, 'turnover': 2.275635580705479, 'n_trades': 337}
PARAM_COMBOS_TRIED: 6
IS (2013-01-02 to 2020-12-31): {'cagr': 0.0679512964043334, 'ann_vol': 0.15202465540701202, 'sharpe': 0.5087722750253955, 'sharpe_excess': 0.4704149755194183, 'max_drawdown': -0.3055162667229705, 'total_return': 0.6916023461363066, 'turnover': 3.0983806499839366, 'n_trades': 351}
OOS (2021-01-04 to 2025-12-31): {'cagr': 0.09276239118020402, 'ann_vol': 0.1443133243768469, 'sharpe': 0.6870045379545436, 'sharpe_excess': 0.4745534747557869, 'max_drawdown': -0.15365764409442728, 'total_return': 0.5554795270173876, 'turnover': 3.8627233932594236, 'n_trades': 241}
FULL: {'cagr': 0.07740627701991176, 'ann_vol': 0.1490915035280462, 'sharpe': 0.5748940668255133, 'sharpe_excess': 0.471875861172929, 'max_drawdown': -0.3055162667229705, 'total_return': 1.6312528172696248, 'turnover': 3.3917293175101557, 'n_trades': 592}
BENCHMARK (SPY buy and hold): {'cagr': 0.14644877805224454, 'ann_vol': 0.1692218848127365, 'sharpe': 0.892669424861662, 'sharpe_excess': 0.8019024305772383, 'max_drawdown': -0.3369981365621447, 'total_return': 4.891112530699907, 'turnover': 0.07706422018348623, 'n_trades': 1}
确有交易 | 已回测 | pending review
RESULTS_JSON: {"strategy": "1033_ on_cost_sensitive_distributionally_robus", "data_range": ["2013-01-02", "2025-12-31"], "is": {"cagr": 0.0679512964043334, "ann_vol": 0.15202465540701202, "sharpe": 0.5087722750253955, "sharpe_excess": 0.4704149755194183, "max_drawdown": -0.3055162667229705, "total_return": 0.6916023461363066, "turnover": 3.0983806499839366, "n_trades": 351}, "oos": {"cagr": 0.09276239118020402, "ann_vol": 0.1443133243768469, "sharpe": 0.6870045379545436, "sharpe_excess": 0.4745534747557869, "max_drawdown": -0.15365764409442728, "total_return": 0.5554795270173876, "turnover": 3.8627233932594236, "n_trades": 241}, "full": {"cagr": 0.07740627701991176, "ann_vol": 0.1490915035280462, "sharpe": 0.5748940668255133, "sharpe_excess": 0.471875861172929, "max_drawdown": -0.3055162667229705, "total_return": 1.6312528172696248, "turnover": 3.3917293175101557, "n_trades": 592}, "benchmark": {"cagr": 0.14644877805224454, "ann_vol": 0.1692218848127365, "sharpe": 0.892669424861662, "sharpe_excess": 0.8019024305772383, "max_drawdown": -0.3369981365621447, "total_return": 4.891112530699907, "turnover": 0.07706422018348623, "n_trades": 1}}
```
