# backtest_results — 568_entropy_guided_multiplicative_updates_kl

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C174；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/568_entropy_guided_multiplicative_updates_kl && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 11:17:57 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/568_entropy_guided_multiplicative_updates_kl/logs/run_20261127_111757.log
- 日志 sha256：1adecf829010310967240b51d0ba6b21de87c74d3932a2c71498697aab1810ee
- 全样本 n_trades：1080
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T10:17:09+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split- and dividend-adjusted Close (total-return proxy)
Date Range: 2016-01-04 to 2025-12-31
IS_END: 2020-12-31 | SIGNAL_LAG_SESSIONS: 1 | EXCESS_PROXY: BIL
ROBUSTNESS (IS ONLY)
shorter_lookback: {"overrides": {"lookback_sessions": 210}, "is": {"cagr": 0.13459777294024436, "ann_vol": 0.19416416566229006, "sharpe": 0.7479858020099228, "sharpe_excess": 0.697236032686678, "max_drawdown": -0.35715818168769486, "total_return": 0.8792822297737685, "turnover": 1.6604724575824041, "n_trades": 540}}
longer_lookback: {"overrides": {"lookback_sessions": 294}, "is": {"cagr": 0.1378882040709452, "ann_vol": 0.19257136234686084, "sharpe": 0.7676085827285043, "sharpe_excess": 0.7164489745348146, "max_drawdown": -0.34637988987544355, "total_return": 0.9066692355166529, "turnover": 1.5878490925075197, "n_trades": 540}}
weaker_penalty: {"overrides": {"elastic_penalty": 50}, "is": {"cagr": 0.13841838949868485, "ann_vol": 0.19196348403609395, "sharpe": 0.7718517427671466, "sharpe_excess": 0.7205298392821285, "max_drawdown": -0.34412215574797334, "total_return": 0.9111117929100849, "turnover": 1.4369241302177425, "n_trades": 540}}
stronger_penalty: {"overrides": {"elastic_penalty": 150}, "is": {"cagr": 0.1389217179745343, "ann_vol": 0.19206685524370795, "sharpe": 0.7738337902362721, "sharpe_excess": 0.7225423023739397, "max_drawdown": -0.34341997469731533, "total_return": 0.9153369662264599, "turnover": 1.524125280611377, "n_trades": 540}}
smaller_tilt: {"overrides": {"size_target_z": 0.15, "momentum_target_z": 0.25}, "is": {"cagr": 0.13607397643872907, "ann_vol": 0.19140074813399954, "sharpe": 0.7628429860315471, "sharpe_excess": 0.7113551866047723, "max_drawdown": -0.3502713274712995, "total_return": 0.89152981534673, "turnover": 1.1412107179041153, "n_trades": 540}}
larger_tilt: {"overrides": {"size_target_z": 0.25, "momentum_target_z": 0.45}, "is": {"cagr": 0.1423797575454156, "ann_vol": 0.19297457267057716, "sharpe": 0.786753484006112, "sharpe_excess": 0.7357242283822433, "max_drawdown": -0.33669132467532925, "total_return": 0.944567792082099, "turnover": 1.9276008112923024, "n_trades": 540}}
higher_friction: {"overrides": {"cost_bps": 10, "slippage_bps": 15}, "is": {"cagr": 0.13587281908003118, "ann_vol": 0.1920806696862775, "sharpe": 0.7598346337644813, "sharpe_excess": 0.7085442584224322, "max_drawdown": -0.3437531968511759, "total_return": 0.889857130777908, "turnover": 1.4982069422208888, "n_trades": 540}}
PARAM_COMBOS_TRIED: 8
OFFICIAL_TARGET_DIAGNOSTICS: {"scheduled_rebalances": 120, "max_abs_size_gap_z": 0.03676098626941127, "max_abs_momentum_gap_z": 0.03589816758109088}
IS: {"cagr": 0.13877038139674353, "ann_vol": 0.19204003066643896, "sharpe": 0.7732249314182631, "sharpe_excess": 0.7219256041110848, "max_drawdown": -0.34360089743610733, "total_return": 0.9140657918989022, "turnover": 1.4988981652261668, "n_trades": 540}
BENCHMARK SPY IS: {"cagr": 0.15416347775071948, "ann_vol": 0.18853807341694453, "sharpe": 0.8555323232933101, "sharpe_excess": 0.8031503646055821, "max_drawdown": -0.3371724071570215, "total_return": 1.04686662400332, "turnover": 0.19999885714938773, "n_trades": 1}
OOS: {"cagr": 0.1277574841841501, "ann_vol": 0.1617293529643823, "sharpe": 0.8244384701537569, "sharpe_excess": 0.634734016650547, "max_drawdown": -0.18464038615736053, "total_return": 0.8198792085990131, "turnover": 1.1104206024438528, "n_trades": 540}
BENCHMARK SPY OOS: {"cagr": 0.1439613981257366, "ann_vol": 0.1711605758809026, "sharpe": 0.8713405149654103, "sharpe_excess": 0.6922144702225244, "max_drawdown": -0.24496393992794385, "total_return": 0.953880027300772, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.1332593162451387, "ann_vol": 0.17752210705806984, "sharpe": 0.7938452182274479, "sharpe_excess": 0.6797705678034459, "max_drawdown": -0.34360089743610733, "total_return": 2.4833685385674196, "turnover": 1.3049684351976052, "n_trades": 1080}
BENCHMARK SPY FULL: {"cagr": 0.1490592315589503, "ann_vol": 0.1800374792982927, "sharpe": 0.8622063339143873, "sharpe_excess": 0.7497105746623796, "max_drawdown": -0.3371724071570215, "total_return": 2.9993318151886528, "turnover": 0.10015853665516274, "n_trades": 1}
RESULTS_JSON: {"strategy": "568_entropy_guided_multiplicative_updates_kl", "data_range": {"start": "2016-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.13877038139674353, "ann_vol": 0.19204003066643896, "sharpe": 0.7732249314182631, "sharpe_excess": 0.7219256041110848, "max_drawdown": -0.34360089743610733, "total_return": 0.9140657918989022, "turnover": 1.4988981652261668, "n_trades": 540}, "oos": {"cagr": 0.1277574841841501, "ann_vol": 0.1617293529643823, "sharpe": 0.8244384701537569, "sharpe_excess": 0.634734016650547, "max_drawdown": -0.18464038615736053, "total_return": 0.8198792085990131, "turnover": 1.1104206024438528, "n_trades": 540}, "full": {"cagr": 0.1332593162451387, "ann_vol": 0.17752210705806984, "sharpe": 0.7938452182274479, "sharpe_excess": 0.6797705678034459, "max_drawdown": -0.34360089743610733, "total_return": 2.4833685385674196, "turnover": 1.3049684351976052, "n_trades": 1080}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.15416347775071948, "ann_vol": 0.18853807341694453, "sharpe": 0.8555323232933101, "sharpe_excess": 0.8031503646055821, "max_drawdown": -0.3371724071570215, "total_return": 1.04686662400332, "turnover": 0.19999885714938773, "n_trades": 1}, "oos": {"cagr": 0.1439613981257366, "ann_vol": 0.1711605758809026, "sharpe": 0.8713405149654103, "sharpe_excess": 0.6922144702225244, "max_drawdown": -0.24496393992794385, "total_return": 0.953880027300772, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1490592315589503, "ann_vol": 0.1800374792982927, "sharpe": 0.8622063339143873, "sharpe_excess": 0.7497105746623796, "max_drawdown": -0.3371724071570215, "total_return": 2.9993318151886528, "turnover": 0.10015853665516274, "n_trades": 1}}}
```
