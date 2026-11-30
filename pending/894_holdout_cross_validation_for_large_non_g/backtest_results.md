# backtest_results — 894_holdout_cross_validation_for_large_non_g

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C252；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/894_holdout_cross_validation_for_large_non_g && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:29:59 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/894_holdout_cross_validation_for_large_non_g/logs/run_20261128_052959.log
- 日志 sha256：e7edb8ef21c298967e0b59a9a3e8f6ba3c727b1c2be682bcc757c5bcc282c211
- 全样本 n_trades：1685
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:18:02+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, forward ex-date total-return adjustment
ROBUSTNESS (IS ONLY)
official_is: {"cagr": 0.029427307995910867, "ann_vol": 0.04541379646144419, "sharpe": 0.6613695179686157, "sharpe_excess": 0.5918532021244973, "max_drawdown": -0.08840443213619786, "total_return": 0.22453121899614192, "turnover": 1.8768302647780124, "n_trades": 830}
shorter_lookback: {"cagr": 0.02793518528671224, "ann_vol": 0.04537496347731164, "sharpe": 0.6299257669157546, "sharpe_excess": 0.5603261792300059, "max_drawdown": -0.08245306455537249, "total_return": 0.21218858632755233, "turnover": 2.0571918504921713, "n_trades": 831}
longer_lookback: {"cagr": 0.030100357192834215, "ann_vol": 0.045443754864203975, "sharpe": 0.6753488005524104, "sharpe_excess": 0.6058215545925373, "max_drawdown": -0.0909243893898325, "total_return": 0.23013373092642508, "turnover": 1.5896331701500233, "n_trades": 825}
shorter_holdout: {"cagr": 0.029402680539939663, "ann_vol": 0.045496150114450906, "sharpe": 0.6597285066537557, "sharpe_excess": 0.5902994533020635, "max_drawdown": -0.08861504286794852, "total_return": 0.22432663353446425, "turnover": 1.991655636670664, "n_trades": 839}
longer_holdout: {"cagr": 0.030014511463964055, "ann_vol": 0.04576590025646815, "sharpe": 0.6690950523922743, "sharpe_excess": 0.6000603566097225, "max_drawdown": -0.08905383644921128, "total_return": 0.22941792495200297, "turnover": 1.8136033519908252, "n_trades": 836}
linear_only: {"cagr": 0.029502203315272535, "ann_vol": 0.04541720011825222, "sharpe": 0.6629244691276476, "sharpe_excess": 0.5932665964145477, "max_drawdown": -0.08666021628035503, "total_return": 0.22515357018265836, "turnover": 1.7328625008703566, "n_trades": 830}
higher_cost: {"cagr": 0.028461709746511854, "ann_vol": 0.045418496007468535, "sharpe": 0.6406415319770375, "sharpe_excess": 0.5711529739339973, "max_drawdown": -0.08920152565309447, "total_return": 0.2165316958866439, "turnover": 1.8766294912531427, "n_trades": 830}
QUADRATIC_SELECTED: 108/178 rebalances
PARAM_COMBOS_TRIED: 237
IS: {"cagr": 0.029427307995910867, "ann_vol": 0.04541379646144419, "sharpe": 0.6613695179686157, "sharpe_excess": 0.5918532021244973, "max_drawdown": -0.08840443213619786, "total_return": 0.22453121899614192, "turnover": 1.8768302647780124, "n_trades": 830}
OOS: {"cagr": 0.05474156934587748, "ann_vol": 0.0739820766609112, "sharpe": 0.75748944727745, "sharpe_excess": 0.4001848219025106, "max_drawdown": -0.17604818488724427, "total_return": 0.5165319950534031, "turnover": 1.8029124755120345, "n_trades": 855}
FULL: {"cagr": 0.04271719002633123, "ann_vol": 0.062154250702571946, "sharpe": 0.7041631792574443, "sharpe_excess": 0.4556556748611063, "max_drawdown": -0.1760481848872434, "total_return": 0.8570407725494116, "turnover": 1.837799927672968, "n_trades": 1685}
BENCHMARK: {"ticker": "SPY", "is": {"cagr": 0.12321267519430923, "ann_vol": 0.12829829062152753, "sharpe": 0.9700798244921326, "sharpe_excess": 0.9448168601916481, "max_drawdown": -0.19348907078015054, "total_return": 1.2512980025295266, "turnover": 0.14311026305029304, "n_trades": 1}, "oos": {"cagr": 0.16905159286208216, "ann_vol": 0.19166511573312, "sharpe": 0.9112326477835027, "sharpe_excess": 0.7732516796173475, "max_drawdown": -0.33717263923504415, "total_return": 2.388581258083117, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14718815434867927, "ann_vol": 0.16480799157192735, "sharpe": 0.9159877750924369, "sharpe_excess": 0.8220713791273079, "max_drawdown": -0.33717263923504415, "total_return": 6.628706217731497, "turnover": 0.067544666926392, "n_trades": 1}}
RESULTS_JSON: {"strategy": "894_holdout_cross_validation_for_large_non_g", "data_range": {"start": "2012-01-03", "end": "2026-10-30"}, "is": {"cagr": 0.029427307995910867, "ann_vol": 0.04541379646144419, "sharpe": 0.6613695179686157, "sharpe_excess": 0.5918532021244973, "max_drawdown": -0.08840443213619786, "total_return": 0.22453121899614192, "turnover": 1.8768302647780124, "n_trades": 830}, "oos": {"cagr": 0.05474156934587748, "ann_vol": 0.0739820766609112, "sharpe": 0.75748944727745, "sharpe_excess": 0.4001848219025106, "max_drawdown": -0.17604818488724427, "total_return": 0.5165319950534031, "turnover": 1.8029124755120345, "n_trades": 855}, "full": {"cagr": 0.04271719002633123, "ann_vol": 0.062154250702571946, "sharpe": 0.7041631792574443, "sharpe_excess": 0.4556556748611063, "max_drawdown": -0.1760481848872434, "total_return": 0.8570407725494116, "turnover": 1.837799927672968, "n_trades": 1685}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.12321267519430923, "ann_vol": 0.12829829062152753, "sharpe": 0.9700798244921326, "sharpe_excess": 0.9448168601916481, "max_drawdown": -0.19348907078015054, "total_return": 1.2512980025295266, "turnover": 0.14311026305029304, "n_trades": 1}, "oos": {"cagr": 0.16905159286208216, "ann_vol": 0.19166511573312, "sharpe": 0.9112326477835027, "sharpe_excess": 0.7732516796173475, "max_drawdown": -0.33717263923504415, "total_return": 2.388581258083117, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14718815434867927, "ann_vol": 0.16480799157192735, "sharpe": 0.9159877750924369, "sharpe_excess": 0.8220713791273079, "max_drawdown": -0.33717263923504415, "total_return": 6.628706217731497, "turnover": 0.067544666926392, "n_trades": 1}}}
```
