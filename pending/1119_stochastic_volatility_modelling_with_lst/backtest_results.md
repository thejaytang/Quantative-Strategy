# backtest_results — 1119_stochastic_volatility_modelling_with_lst

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C579；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1119_stochastic_volatility_modelling_with_lst && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 15:30:44 CET；耗时：10s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1119_stochastic_volatility_modelling_with_lst/logs/run_20261129_153044.log
- 日志 sha256：3d46593920e3420b0af70a1e8607162f8c9f7adbe72ae51bf84c73b8349b148e
- 全样本 n_trades：318
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T14:29:04+00:00
DATA_SNAPSHOT SPY: 2026-11-29T14:29:03+00:00
DATA_SNAPSHOT ^IRX: 2026-11-29T14:29:04+00:00
PRICE_ADJUSTMENT: Yahoo split-basis OHLC, causal ex-date total-return ratios
ROBUSTNESS: IS only, default specification retained
ROBUSTNESS default: {"cagr": 0.06555662870810464, "ann_vol": 0.10911440015706243, "sharpe": 0.636743093137375, "sharpe_excess": 0.5781646776215735, "max_drawdown": -0.13728258798372417, "total_return": 0.37297874568733835, "turnover": 2.0044490643935378, "n_trades": 107, "forecast_mae_annual_vol": 0.004745529434604969}
ROBUSTNESS sequence_17: {"cagr": 0.06506689395116738, "ann_vol": 0.10929033440298426, "sharpe": 0.631687500590946, "sharpe_excess": 0.5732019171988347, "max_drawdown": -0.13824972715922268, "total_return": 0.3698315054772272, "turnover": 2.0118334651845995, "n_trades": 107, "forecast_mae_annual_vol": 0.00482590873624558}
ROBUSTNESS sequence_25: {"cagr": 0.06485560066339335, "ann_vol": 0.10933045393017318, "sharpe": 0.6296804678099195, "sharpe_excess": 0.5712162056787377, "max_drawdown": -0.13877180367998065, "total_return": 0.36847542927954247, "turnover": 2.017682078129381, "n_trades": 108, "forecast_mae_annual_vol": 0.004999384445513567}
ROBUSTNESS rolling_vol_persistence: {"cagr": 0.06543918469266075, "ann_vol": 0.10970055793861419, "sharpe": 0.6329221709134181, "sharpe_excess": 0.5746564507507584, "max_drawdown": -0.13851920462955614, "total_return": 0.37222347483201235, "turnover": 2.0058258970942306, "n_trades": 108, "forecast_mae_annual_vol": 0.004563883212819593}
ROBUSTNESS cost_2x: {"cagr": 0.06448917153188316, "ann_vol": 0.1091370873264412, "sharpe": 0.6274482351873186, "sharpe_excess": 0.5688828448490357, "max_drawdown": -0.13761303293623706, "total_return": 0.36612623962425017, "turnover": 2.0043170603973945, "n_trades": 107, "forecast_mae_annual_vol": 0.004745529434604969}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.06555662870810464, "ann_vol": 0.10911440015706243, "sharpe": 0.636743093137375, "sharpe_excess": 0.5781646776215735, "max_drawdown": -0.13728258798372417, "total_return": 0.37297874568733835, "turnover": 2.0044490643935378, "n_trades": 107}
BENCHMARK IS: {"cagr": 0.08449081926544322, "ann_vol": 0.13183353447712826, "sharpe": 0.6813650869099076, "sharpe_excess": 0.6328625549457959, "max_drawdown": -0.1934890707801511, "total_return": 0.49916636117255364, "turnover": 0.20021785609579948, "n_trades": 1}
OOS: {"cagr": 0.11601943408166071, "ann_vol": 0.12122312220104639, "sharpe": 0.9664945993715507, "sharpe_excess": 0.7690059977573572, "max_drawdown": -0.1833778173848435, "total_return": 0.9304217268088035, "turnover": 2.422566336987802, "n_trades": 211}
BENCHMARK OOS: {"cagr": 0.1711653445186132, "ann_vol": 0.19829581550517153, "sharpe": 0.8966379497405589, "sharpe_excess": 0.7758419933645563, "max_drawdown": -0.3371726392350439, "total_return": 1.5772983056149985, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.09279546838554364, "ann_vol": 0.11586602543470434, "sharpe": 0.8241435512437153, "sharpe_excess": 0.6863847018874156, "max_drawdown": -0.18337781738484338, "total_return": 1.6504280011215546, "turnover": 2.2325404956136743, "n_trades": 318}
BENCHMARK FULL: {"cagr": 0.13094653175209525, "ann_vol": 0.17131010975506697, "sharpe": 0.8044925212700621, "sharpe_excess": 0.7112877860943844, "max_drawdown": -0.3371726392350438, "total_return": 2.863798922485054, "turnover": 0.09099496494527302, "n_trades": 1}
RESULTS_JSON: {"strategy": "1119_ stochastic_volatility_modelling_with_lst", "data_range": {"start": "2014-01-02", "end": "2024-12-31"}, "is": {"cagr": 0.06555662870810464, "ann_vol": 0.10911440015706243, "sharpe": 0.636743093137375, "sharpe_excess": 0.5781646776215735, "max_drawdown": -0.13728258798372417, "total_return": 0.37297874568733835, "turnover": 2.0044490643935378, "n_trades": 107}, "oos": {"cagr": 0.11601943408166071, "ann_vol": 0.12122312220104639, "sharpe": 0.9664945993715507, "sharpe_excess": 0.7690059977573572, "max_drawdown": -0.1833778173848435, "total_return": 0.9304217268088035, "turnover": 2.422566336987802, "n_trades": 211}, "full": {"cagr": 0.09279546838554364, "ann_vol": 0.11586602543470434, "sharpe": 0.8241435512437153, "sharpe_excess": 0.6863847018874156, "max_drawdown": -0.18337781738484338, "total_return": 1.6504280011215546, "turnover": 2.2325404956136743, "n_trades": 318}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.08449081926544322, "ann_vol": 0.13183353447712826, "sharpe": 0.6813650869099076, "sharpe_excess": 0.6328625549457959, "max_drawdown": -0.1934890707801511, "total_return": 0.49916636117255364, "turnover": 0.20021785609579948, "n_trades": 1}, "oos": {"cagr": 0.1711653445186132, "ann_vol": 0.19829581550517153, "sharpe": 0.8966379497405589, "sharpe_excess": 0.7758419933645563, "max_drawdown": -0.3371726392350439, "total_return": 1.5772983056149985, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.13094653175209525, "ann_vol": 0.17131010975506697, "sharpe": 0.8044925212700621, "sharpe_excess": 0.7112877860943844, "max_drawdown": -0.3371726392350438, "total_return": 2.863798922485054, "turnover": 0.09099496494527302, "n_trades": 1}}}
```
