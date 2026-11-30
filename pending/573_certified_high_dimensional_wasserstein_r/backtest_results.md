# backtest_results — 573_certified_high_dimensional_wasserstein_r

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C181；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/573_certified_high_dimensional_wasserstein_r && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 12:22:52 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/573_certified_high_dimensional_wasserstein_r/logs/run_20261127_122252.log
- 日志 sha256：b00cc3657a656b7007d5ec11a78a3faa6b3a62907461e6eb4156618182900024
- 全样本 n_trades：478
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T11:11:14+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, dividend- and split-adjusted closes (total return)
ROBUSTNESS (IS only)
ROBUSTNESS_IS radius_0.005: {"cagr": 0.21572663632316402, "ann_vol": 0.14787850332725713, "sharpe": 1.3952455857480828, "sharpe_excess": 1.078594241359119, "max_drawdown": -0.18562365723999052, "total_return": 0.7912705847576031, "turnover": 9.1903980518585, "n_trades": 320}
ROBUSTNESS_IS radius_0.02: {"cagr": 0.24312702556862087, "ann_vol": 0.13286243381258975, "sharpe": 1.704888910104458, "sharpe_excess": 1.3526791838127799, "max_drawdown": -0.1388777308134581, "total_return": 0.9144599179576021, "turnover": 2.720839383053302, "n_trades": 396}
ROBUSTNESS_IS lookback_189: {"cagr": 0.22616781423473808, "ann_vol": 0.13342035072547279, "sharpe": 1.5954506187172854, "sharpe_excess": 1.2447559956551342, "max_drawdown": -0.14315653264328332, "total_return": 0.8375712278405738, "turnover": 6.3749780449592315, "n_trades": 377}
ROBUSTNESS_IS lookback_315: {"cagr": 0.2324759530670839, "ann_vol": 0.13132869205626055, "sharpe": 1.657702914936177, "sharpe_excess": 1.3011941916856102, "max_drawdown": -0.14432817187223712, "total_return": 0.8659260831112594, "turnover": 4.424153622105571, "n_trades": 385}
ROBUSTNESS_IS higher_cost: {"cagr": 0.22272838355886315, "ann_vol": 0.13230600183497687, "sharpe": 1.5863756099304054, "sharpe_excess": 1.2326397808822815, "max_drawdown": -0.13895374375379, "total_return": 0.8222325112764814, "turnover": 5.273516938815584, "n_trades": 382}
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.22489185477235552, "ann_vol": 0.1323030722081021, "sharpe": 1.5997802488192492, "sharpe_excess": 1.2460337510981019, "max_drawdown": -0.13883464819133406, "total_return": 0.8318708974892235, "turnover": 5.274694056838202, "n_trades": 382}
BENCHMARK SPY IS: {"cagr": 0.23137505962117388, "ann_vol": 0.15340831908694078, "sharpe": 1.43344538132722, "sharpe_excess": 1.127752240602035, "max_drawdown": -0.1875524241069506, "total_return": 0.8609568009158981, "turnover": 0.9990009990009991, "n_trades": 1}
OOS: {"cagr": 0.16736580996105066, "ann_vol": 0.12145383706967255, "sharpe": 1.3348857411549833, "sharpe_excess": 1.0381751188186088, "max_drawdown": -0.07193724261099133, "total_return": 0.13694410328027562, "turnover": 1.5979197618166054, "n_trades": 96}
BENCHMARK SPY OOS: {"cagr": 0.14257141880749313, "ann_vol": 0.1297810413764547, "sharpe": 1.0917939365188396, "sharpe_excess": 0.814228416587568, "max_drawdown": -0.08884964925337813, "total_return": 0.11687979456589792, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.2121444660149081, "ann_vol": 0.12996549431285956, "sharpe": 1.5456734932832876, "sharpe_excess": 1.2035864524215965, "max_drawdown": -0.13883464819133406, "total_return": 1.0827348148711144, "turnover": 6.872613818654808, "n_trades": 478}
BENCHMARK SPY FULL: {"cagr": 0.2114923418864989, "ann_vol": 0.14853961546267705, "sharpe": 1.3659222585927984, "sharpe_excess": 1.0661450654754214, "max_drawdown": -0.1875524241069506, "total_return": 1.0784650495029533, "turnover": 0.9990009990009991, "n_trades": 1}
RESULTS_JSON: {"strategy": "573_certified_high_dimensional_wasserstein_r", "data_range": {"start": "2023-01-03", "end": "2026-10-30"}, "is": {"cagr": 0.22489185477235552, "ann_vol": 0.1323030722081021, "sharpe": 1.5997802488192492, "sharpe_excess": 1.2460337510981019, "max_drawdown": -0.13883464819133406, "total_return": 0.8318708974892235, "turnover": 5.274694056838202, "n_trades": 382}, "oos": {"cagr": 0.16736580996105066, "ann_vol": 0.12145383706967255, "sharpe": 1.3348857411549833, "sharpe_excess": 1.0381751188186088, "max_drawdown": -0.07193724261099133, "total_return": 0.13694410328027562, "turnover": 1.5979197618166054, "n_trades": 96}, "full": {"cagr": 0.2121444660149081, "ann_vol": 0.12996549431285956, "sharpe": 1.5456734932832876, "sharpe_excess": 1.2035864524215965, "max_drawdown": -0.13883464819133406, "total_return": 1.0827348148711144, "turnover": 6.872613818654808, "n_trades": 478}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.23137505962117388, "ann_vol": 0.15340831908694078, "sharpe": 1.43344538132722, "sharpe_excess": 1.127752240602035, "max_drawdown": -0.1875524241069506, "total_return": 0.8609568009158981, "turnover": 0.9990009990009991, "n_trades": 1}, "oos": {"cagr": 0.14257141880749313, "ann_vol": 0.1297810413764547, "sharpe": 1.0917939365188396, "sharpe_excess": 0.814228416587568, "max_drawdown": -0.08884964925337813, "total_return": 0.11687979456589792, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.2114923418864989, "ann_vol": 0.14853961546267705, "sharpe": 1.3659222585927984, "sharpe_excess": 1.0661450654754214, "max_drawdown": -0.1875524241069506, "total_return": 1.0784650495029533, "turnover": 0.9990009990009991, "n_trades": 1}}}
```
