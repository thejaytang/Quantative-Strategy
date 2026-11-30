# backtest_results — 754_regime_detection_in_latent_factor_models

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C304；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/754_regime_detection_in_latent_factor_models && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 19:51:31 CET；耗时：193s；退出码：0
- 日志路径：/workspace/investment-system/strategies/754_regime_detection_in_latent_factor_models/logs/run_20261127_195131.log
- 日志 sha256：23385fa07774989715b3fe3823113045786c245495ba9f08d2ebd3ae9340d67c
- 全样本 n_trades：223
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T18:38:19+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted bars; forward total-return adjustment at ex-date open
754_regime_detection_in_latent_factor_models
IS 2009-01-02 to 2017-12-29 | OOS 2018-01-02 to 2025-12-31
ROBUSTNESS | IS only | specifications fixed in config
Run / period                          CAGR      Ann. vol        Sharpe    Sharpe BIL  Max drawdown  Total return      Turnover    Trade legs
Default / IS                         2.47%        10.75%         0.281         0.275       -26.18%        24.51%        112.89           113
Lookback 210 / IS                    1.22%        10.87%         0.166         0.160       -32.22%        11.50%        130.87           131
Lookback 294 / IS                    3.85%        10.79%         0.404         0.398       -27.94%        40.39%        132.87           133
False-alarm 0.75 / IS                1.57%        10.49%         0.201         0.196       -26.18%        15.07%        120.88           121
False-alarm 1.25 / IS                3.41%        10.97%         0.360         0.355       -26.18%        35.13%        130.87           131
2x frictions / IS                    1.19%        10.77%         0.164         0.158       -26.76%        11.21%        112.77           113
OFFICIAL | default configuration | 已回测 | pending review / new
MODEL_FITS: IS 452/453, OOS 403/404
Run / period                          CAGR      Ann. vol        Sharpe    Sharpe BIL  Max drawdown  Total return      Turnover    Trade legs
Strategy / IS                        2.47%        10.75%         0.281         0.275       -26.18%        24.51%        112.89           113
Benchmark / IS                      15.13%        16.40%         0.941         0.936       -27.13%       254.66%          1.00             1
Strategy / OOS                      10.80%        10.54%         1.026         0.795       -14.55%       126.67%        109.89           110
Benchmark / OOS                     14.25%        19.46%         0.782         0.657       -33.72%       189.53%          0.00             0
Strategy / FULL                      6.31%        10.65%         0.628         0.517       -26.18%       182.24%        222.78           223
Benchmark / FULL                    14.71%        17.90%         0.857         0.791       -33.72%       926.85%          1.00             1
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "754_regime_detection_in_latent_factor_models", "data_range": "2009-01-02 / 2025-12-31", "is": {"cagr": 0.024692367546855554, "ann_vol": 0.10749772097681015, "sharpe": 0.28083325841116924, "sharpe_excess": 0.27518385282734836, "max_drawdown": -0.26175271039990433, "total_return": 0.24513201284559138, "turnover": 112.88711266555629, "n_trades": 113}, "oos": {"cagr": 0.10798760241496796, "ann_vol": 0.10535230612938733, "sharpe": 1.0263367587069276, "sharpe_excess": 0.795496116658317, "max_drawdown": -0.1454687011681024, "total_return": 1.2667080074215602, "turnover": 109.89010991755498, "n_trades": 110}, "full": {"cagr": 0.06305594210428733, "ann_vol": 0.10650989066194236, "sharpe": 0.62757673960901, "sharpe_excess": 0.5172196772728306, "max_drawdown": -0.26175271039990433, "total_return": 1.8223507038140063, "turnover": 222.77722258311127, "n_trades": 223}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.15125421988180165, "ann_vol": 0.16397444405426626, "sharpe": 0.9412723946722256, "sharpe_excess": 0.9363150042646997, "max_drawdown": -0.2713170030935492, "total_return": 2.5466055300003316, "turnover": 0.9990007495003123, "n_trades": 1}, "oos": {"cagr": 0.14249796920326374, "ann_vol": 0.1945623596930892, "sharpe": 0.7824068872843446, "sharpe_excess": 0.6574714726221759, "max_drawdown": -0.3372273754869102, "total_return": 1.8953133239047983, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1471278331428374, "ann_vol": 0.17899077406482417, "sharpe": 0.8567406416809291, "sharpe_excess": 0.7905893822624867, "max_drawdown": -0.3372273754869104, "total_return": 9.268534245644316, "turnover": 0.9990007495003123, "n_trades": 1}}}
```
