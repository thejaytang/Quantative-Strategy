# backtest_results — 929_ledoit_wolf_linear_shrinkage_with_unknow

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C358；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/929_ledoit_wolf_linear_shrinkage_with_unknow && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 06:26:57 CET；耗时：15s；退出码：0
- 日志路径：/workspace/investment-system/strategies/929_ledoit_wolf_linear_shrinkage_with_unknow/logs/run_20261128_062657.log
- 日志 sha256：edb8831450c2591eba1929d8caf48b275e11681ee72045e999c935f7db82ec19
- 全样本 n_trades：1272
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T05:15:55.022571+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close with ex-date cash distributions (yfinance auto_adjust=False)
ROBUSTNESS (IS only):
  LW_u lookback=53 slippage_bps=5.0: {"cagr": 0.07689909489407287, "ann_vol": 0.16375231651014838, "sharpe": 0.5348115003939746, "sharpe_excess": 0.4302918301402996, "max_drawdown": -0.3017027347597603, "total_return": 0.4475037666318802, "turnover": 8.952235352284683, "n_trades": 870}
  LW_u lookback=73 slippage_bps=5.0: {"cagr": 0.07861168578055189, "ann_vol": 0.16382810982769846, "sharpe": 0.5443277149175331, "sharpe_excess": 0.4398182428806826, "max_drawdown": -0.2992412751089063, "total_return": 0.45903184691688215, "turnover": 7.240855538376834, "n_trades": 748}
  LW_u lookback=63 slippage_bps=15.0: {"cagr": 0.06904627374288386, "ann_vol": 0.16337169866490428, "sharpe": 0.4908564960664211, "sharpe_excess": 0.3860841981812069, "max_drawdown": -0.29949888226471644, "total_return": 0.3955724563523977, "turnover": 7.9938013859374, "n_trades": 806}
  LW_s lookback=63 slippage_bps=5.0: {"cagr": 0.0774389680440648, "ann_vol": 0.16336626210990138, "sharpe": 0.5387456647893627, "sharpe_excess": 0.43395277027774515, "max_drawdown": -0.29869188255250545, "total_return": 0.4511299611606394, "turnover": 8.050369265814535, "n_trades": 797}
IS: {"cagr": 0.0776156007710549, "ann_vol": 0.16338799517117314, "sharpe": 0.539699892852262, "sharpe_excess": 0.43492045469232754, "max_drawdown": -0.29883014251308326, "total_return": 0.45231793538100207, "turnover": 8.001844791203423, "n_trades": 806}
BENCHMARK equal_weight IS: {"cagr": 0.13297209689131817, "ann_vol": 0.20451528423056023, "sharpe": 0.7135401537134508, "sharpe_excess": 0.6298749870672431, "max_drawdown": -0.36621262815577804, "total_return": 0.864943844283367, "turnover": 0.5166834427278377, "n_trades": 3300}
OOS: {"cagr": 0.08943901685854838, "ann_vol": 0.10672389958728905, "sharpe": 0.8561381090062741, "sharpe_excess": 0.4271534916832424, "max_drawdown": -0.10990181390390763, "total_return": 0.1860707301486748, "turnover": 7.160009871195258, "n_trades": 466}
BENCHMARK equal_weight OOS: {"cagr": 0.1519914211830189, "ann_vol": 0.13194338061566835, "sharpe": 1.138414369765496, "sharpe_excess": 0.7908298236570104, "max_drawdown": -0.1529910691223766, "total_return": 0.3255948172929448, "turnover": 0.29251816072991504, "n_trades": 1320}
FULL: {"cagr": 0.0809748201715661, "ann_vol": 0.14940247772694887, "sharpe": 0.5963109537347921, "sharpe_excess": 0.42697368485928877, "max_drawdown": -0.29883014251308326, "total_return": 0.7225517940253672, "turnover": 7.761730512882912, "n_trades": 1272}
BENCHMARK equal_weight FULL: {"cagr": 0.13836468948929315, "ann_vol": 0.18667656071261943, "sharpe": 0.7882596777724185, "sharpe_excess": 0.6526913506074825, "max_drawdown": -0.36621262815577804, "total_return": 1.4721598945244052, "turnover": 0.45274539070343023, "n_trades": 4620}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "929_ledoit_wolf_linear_shrinkage_with_unknow", "data_range": {"start": "2019-01-02", "end": "2025-12-31", "is_end": "2023-12-29", "oos_start": "2024-01-02"}, "is": {"cagr": 0.0776156007710549, "ann_vol": 0.16338799517117314, "sharpe": 0.539699892852262, "sharpe_excess": 0.43492045469232754, "max_drawdown": -0.29883014251308326, "total_return": 0.45231793538100207, "turnover": 8.001844791203423, "n_trades": 806}, "oos": {"cagr": 0.08943901685854838, "ann_vol": 0.10672389958728905, "sharpe": 0.8561381090062741, "sharpe_excess": 0.4271534916832424, "max_drawdown": -0.10990181390390763, "total_return": 0.1860707301486748, "turnover": 7.160009871195258, "n_trades": 466}, "full": {"cagr": 0.0809748201715661, "ann_vol": 0.14940247772694887, "sharpe": 0.5963109537347921, "sharpe_excess": 0.42697368485928877, "max_drawdown": -0.29883014251308326, "total_return": 0.7225517940253672, "turnover": 7.761730512882912, "n_trades": 1272}, "benchmark": {"cagr": 0.13836468948929315, "ann_vol": 0.18667656071261943, "sharpe": 0.7882596777724185, "sharpe_excess": 0.6526913506074825, "max_drawdown": -0.36621262815577804, "total_return": 1.4721598945244052, "turnover": 0.45274539070343023, "n_trades": 4620}}
```
