# backtest_results — 994_dynamically_optimal_portfolios_for_monot

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C409；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/994_dynamically_optimal_portfolios_for_monot && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 20:06:06 CET；耗时：84s；退出码：0
- 日志路径：/workspace/investment-system/strategies/994_dynamically_optimal_portfolios_for_monot/logs/run_20261128_200606.log
- 日志 sha256：cc7e9ffa0cde98b0b75c367ad49a071fadbf79b0acb0a9410932bb150082a77b
- 全样本 n_trades：2136
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T18:11:22+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close (auto_adjust=False); forward total returns with distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
lookback_sessions=189: {"cagr": 0.05684633234435488, "ann_vol": 0.0684966004717535, "sharpe": 0.8415269601836785, "sharpe_excess": 0.80924446239608, "max_drawdown": -0.09841162262552816, "total_return": 0.7363689866173093, "turnover": 9.940375040466593, "n_trades": 1369}
lookback_sessions=315: {"cagr": 0.04972927490942647, "ann_vol": 0.07094562614146455, "sharpe": 0.719649616676314, "sharpe_excess": 0.6881830946219165, "max_drawdown": -0.15268202298512434, "total_return": 0.6231359223779134, "turnover": 8.531682134855945, "n_trades": 1424}
quarter_target_gain=0.04: {"cagr": 0.048168314835268955, "ann_vol": 0.05430017089133964, "sharpe": 0.8936289905637866, "sharpe_excess": 0.8524313326903143, "max_drawdown": -0.10757479166905415, "total_return": 0.5992077835978078, "turnover": 7.140480846208311, "n_trades": 1379}
quarter_target_gain=0.06: {"cagr": 0.07051460059689774, "ann_vol": 0.0752737723320832, "sharpe": 0.9430305460433018, "sharpe_excess": 0.9135690424611043, "max_drawdown": -0.1243395234709449, "total_return": 0.9739620312765278, "turnover": 8.874327394732036, "n_trades": 1378}
higher_friction: {"cagr": 0.053362610049516146, "ann_vol": 0.06656352433812547, "sharpe": 0.8144215519826362, "sharpe_excess": 0.7811110551818078, "max_drawdown": -0.12552193747055074, "total_return": 0.6800840640428736, "turnover": 8.48499146762055, "n_trades": 1379}
untruncated_utility: {"cagr": 0.06070781394215996, "ann_vol": 0.06533884901746378, "sharpe": 0.934822898749442, "sharpe_excess": 0.9006866638983139, "max_drawdown": -0.11758689323842852, "total_return": 0.8007350976400496, "turnover": 8.416209629575517, "n_trades": 1379}
constant_gap: {"cagr": 0.07263213073502972, "ann_vol": 0.08924033180363503, "sharpe": 0.8305060589658436, "sharpe_excess": 0.8056608487786702, "max_drawdown": -0.10751516218480561, "total_return": 1.0132784212954187, "turnover": 6.849055363923816, "n_trades": 1379}
LOOK_AHEAD_CHECK: IS prefix matches; windows end at lagged closes; ex-date actions; open-only sizing
TRUNCATION_ACTIVE_SIGNALS: IS 23/522, FULL 134/887
QUARTERS_WITH_TARGET_HIT: 2
IS: {"cagr": 0.060726532753545115, "ann_vol": 0.06536428688772904, "sharpe": 0.9347545539082392, "sharpe_excess": 0.900639013512413, "max_drawdown": -0.11758689323842664, "total_return": 0.801052276468883, "turnover": 8.42088732661292, "n_trades": 1379}
BENCHMARK SPY IS: {"cagr": 0.1272312046865527, "ann_vol": 0.1644480460480335, "sharpe": 0.8107619941732276, "sharpe_excess": 0.7965288799529084, "max_drawdown": -0.27131700309354945, "total_return": 2.3044411566850287, "turnover": 0.10009870844860906, "n_trades": 1}
OOS: {"cagr": 0.073218496538062, "ann_vol": 0.06728748788656061, "sharpe": 1.0839085386960128, "sharpe_excess": 0.7089247523175681, "max_drawdown": -0.16832420942551962, "total_return": 0.6380604676728241, "turnover": 7.306613124268553, "n_trades": 757}
BENCHMARK SPY OOS: {"cagr": 0.17223969091307656, "ann_vol": 0.19775918282342786, "sharpe": 0.902957595356775, "sharpe_excess": 0.7749890788098686, "max_drawdown": -0.3372273754869104, "total_return": 2.0340271018741776, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.06585171750520669, "ann_vol": 0.06615602836829698, "sharpe": 0.9972113197953455, "sharpe_excess": 0.8204708553276107, "max_drawdown": -0.1683242094255184, "total_return": 1.95023253429585, "turnover": 7.962145198864127, "n_trades": 2136}
BENCHMARK SPY FULL: {"cagr": 0.1455478665566059, "ann_vol": 0.17889793295464296, "sharpe": 0.8493855541400965, "sharpe_excess": 0.7835151198395772, "max_drawdown": -0.3372273754869104, "total_return": 9.025764025930895, "turnover": 0.05888847994111152, "n_trades": 1}
PARAM_COMBOS_TRIED: 8
RESULTS_JSON: {"strategy": "994_ dynamically_optimal_portfolios_for_monot", "data_range": {"start": "2009-01-05", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.060726532753545115, "ann_vol": 0.06536428688772904, "sharpe": 0.9347545539082392, "sharpe_excess": 0.900639013512413, "max_drawdown": -0.11758689323842664, "total_return": 0.801052276468883, "turnover": 8.42088732661292, "n_trades": 1379}, "oos": {"cagr": 0.073218496538062, "ann_vol": 0.06728748788656061, "sharpe": 1.0839085386960128, "sharpe_excess": 0.7089247523175681, "max_drawdown": -0.16832420942551962, "total_return": 0.6380604676728241, "turnover": 7.306613124268553, "n_trades": 757}, "full": {"cagr": 0.06585171750520669, "ann_vol": 0.06615602836829698, "sharpe": 0.9972113197953455, "sharpe_excess": 0.8204708553276107, "max_drawdown": -0.1683242094255184, "total_return": 1.95023253429585, "turnover": 7.962145198864127, "n_trades": 2136}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.1272312046865527, "ann_vol": 0.1644480460480335, "sharpe": 0.8107619941732276, "sharpe_excess": 0.7965288799529084, "max_drawdown": -0.27131700309354945, "total_return": 2.3044411566850287, "turnover": 0.10009870844860906, "n_trades": 1}, "oos": {"cagr": 0.17223969091307656, "ann_vol": 0.19775918282342786, "sharpe": 0.902957595356775, "sharpe_excess": 0.7749890788098686, "max_drawdown": -0.3372273754869104, "total_return": 2.0340271018741776, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1455478665566059, "ann_vol": 0.17889793295464296, "sharpe": 0.8493855541400965, "sharpe_excess": 0.7835151198395772, "max_drawdown": -0.3372273754869104, "total_return": 9.025764025930895, "turnover": 0.05888847994111152, "n_trades": 1}}}
```
