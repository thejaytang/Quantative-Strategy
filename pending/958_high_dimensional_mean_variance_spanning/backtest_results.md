# backtest_results — 958_high_dimensional_mean_variance_spanning

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C374；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/958_high_dimensional_mean_variance_spanning && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 14:45:50 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/958_high_dimensional_mean_variance_spanning/logs/run_20261128_144550.log
- 日志 sha256：1450b2048f6226f6adb6741cf152db3c0fe52e6c069fc581dae12d114d28cb03
- 全样本 n_trades：441
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T12:46:50+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close (auto_adjust=False), ex-date distributions in signal/BIL returns and delayed strategy cash
ROBUSTNESS (IS only, one change at a time)
  lookback_228: {"cagr": 0.09556322431206299, "ann_vol": 0.14263414785620274, "sharpe": 0.7114726777598155, "sharpe_excess": 0.6820489509263957, "max_drawdown": -0.23668636712355462, "total_return": 1.4873980481296307, "turnover": 5.453231676113613, "n_trades": 201}
  lookback_276: {"cagr": 0.1134616224158771, "ann_vol": 0.14211008384843282, "sharpe": 0.8276557172008562, "sharpe_excess": 0.7980656352935868, "max_drawdown": -0.22852632084662483, "total_return": 1.9242308287308685, "turnover": 4.5837660533000335, "n_trades": 199}
  significance_0.025: {"cagr": 0.1167125254333965, "ann_vol": 0.14273992359245233, "sharpe": 0.8450474558149275, "sharpe_excess": 0.8155100417406369, "max_drawdown": -0.18579071098348365, "total_return": 2.0105989041999974, "turnover": 4.614867711119577, "n_trades": 155}
  unweighted_BCS: {"cagr": 0.09465991200274448, "ann_vol": 0.1387805152400442, "sharpe": 0.7213634542787366, "sharpe_excess": 0.6911658591815643, "max_drawdown": -0.23299221654453695, "total_return": 1.4669972159204514, "turnover": 3.8100704294302896, "n_trades": 271}
  doubled_friction: {"cagr": 0.10502395750593374, "ann_vol": 0.13997074336948462, "sharpe": 0.783753070347268, "sharpe_excess": 0.7536895587404273, "max_drawdown": -0.1923566851072115, "total_return": 1.7103694841949326, "turnover": 6.115310160899816, "n_trades": 216}
IS spanning tests: 120, rejections: 42, international asset fills: 138
OOS spanning tests: 72, rejections: 44, international asset fills: 173
PARAM_COMBOS_TRIED: 6
IS: {"cagr": 0.11180267037547731, "ann_vol": 0.13990506404820388, "sharpe": 0.8277830884645797, "sharpe_excess": 0.7976657625502886, "max_drawdown": -0.19116013475782667, "total_return": 1.881021700484311, "turnover": 6.122372332780767, "n_trades": 216}
OOS: {"cagr": 0.11499768600385596, "ann_vol": 0.1943494214499496, "sharpe": 0.6577379430319161, "sharpe_excess": 0.5231967827461105, "max_drawdown": -0.3230164463528402, "total_return": 0.918197921430933, "turnover": 8.931128655568294, "n_trades": 225}
FULL: {"cagr": 0.11299893323467902, "ann_vol": 0.16243674663923816, "sharpe": 0.7406916226916465, "sharpe_excess": 0.6642379263013477, "max_drawdown": -0.3230164463528401, "total_return": 4.526369837466369, "turnover": 7.1749579527518375, "n_trades": 441}
BENCHMARK SPY: {"is": {"cagr": 0.13299865752382956, "ann_vol": 0.14655021593895284, "sharpe": 0.9256800135951476, "sharpe_excess": 0.8968660188526411, "max_drawdown": -0.19310981913249858, "total_return": 2.478829696307845, "turnover": 0.11909290115015717, "n_trades": 40}, "oos": {"cagr": 0.14971320447237857, "ann_vol": 0.20702531526816417, "sharpe": 0.7778398227244322, "sharpe_excess": 0.6513831028525496, "max_drawdown": -0.33689188574624174, "total_return": 1.3044929147372324, "turnover": 0.014346981009127187, "n_trades": 24}, "full": {"cagr": 0.1392337990271546, "ann_vol": 0.17170332647472708, "sharpe": 0.845455510133527, "sharpe_excess": 0.7730063078954271, "max_drawdown": -0.33689188574624185, "total_return": 7.016938386718849, "turnover": 0.07983921139551671, "n_trades": 64}}
RESULTS_JSON: {"strategy": "958_high_dimensional_mean_variance_spanning", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.11180267037547731, "ann_vol": 0.13990506404820388, "sharpe": 0.8277830884645797, "sharpe_excess": 0.7976657625502886, "max_drawdown": -0.19116013475782667, "total_return": 1.881021700484311, "turnover": 6.122372332780767, "n_trades": 216}, "oos": {"cagr": 0.11499768600385596, "ann_vol": 0.1943494214499496, "sharpe": 0.6577379430319161, "sharpe_excess": 0.5231967827461105, "max_drawdown": -0.3230164463528402, "total_return": 0.918197921430933, "turnover": 8.931128655568294, "n_trades": 225}, "full": {"cagr": 0.11299893323467902, "ann_vol": 0.16243674663923816, "sharpe": 0.7406916226916465, "sharpe_excess": 0.6642379263013477, "max_drawdown": -0.3230164463528401, "total_return": 4.526369837466369, "turnover": 7.1749579527518375, "n_trades": 441}, "benchmark": {"symbol": "SPY", "cagr": 0.1392337990271546, "ann_vol": 0.17170332647472708, "sharpe": 0.845455510133527, "sharpe_excess": 0.7730063078954271, "max_drawdown": -0.33689188574624185, "total_return": 7.016938386718849, "turnover": 0.07983921139551671, "n_trades": 64}}
```
