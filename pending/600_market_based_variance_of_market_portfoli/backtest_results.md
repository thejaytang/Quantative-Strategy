# backtest_results — 600_market_based_variance_of_market_portfoli

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C197；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/600_market_based_variance_of_market_portfoli && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 18:29:17 CET；耗时：4s；退出码：0
- 日志路径：/workspace/investment-system/strategies/600_market_based_variance_of_market_portfoli/logs/run_20261127_182917.log
- 日志 sha256：5802ed64287b03a2dad538d298e9dea6fa01e9b76811835a61fc3d994d327031
- 全样本 n_trades：396
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T17:23:21.789226+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC, auto_adjust=False; distributions credited via ex-date open reinvestment for prior positions; volume normalized per ETF per window
ROBUSTNESS (IS only, fixed alternatives)
ROBUSTNESS lookback_30: {"cagr": 0.060030928794737815, "ann_vol": 0.114508851283883, "sharpe": 0.5665379656647099, "sharpe_excess": 0.5482460141803235, "max_drawdown": -0.23410018625354823, "total_return": 0.689531768772, "turnover": 3.7187351560348856, "n_trades": 204}
ROBUSTNESS lookback_60: {"cagr": 0.05903666701182275, "ann_vol": 0.10825378479410262, "sharpe": 0.58414690292896, "sharpe_excess": 0.5646009938791068, "max_drawdown": -0.19791034483866643, "total_return": 0.6753290504688412, "turnover": 2.3132744240006375, "n_trades": 212}
ROBUSTNESS target_10pct: {"cagr": 0.049400236038465106, "ann_vol": 0.09283166920757832, "sharpe": 0.5659541163619152, "sharpe_excess": 0.543515174201269, "max_drawdown": -0.18076128226366317, "total_return": 0.5430760053662622, "turnover": 2.6616510241578144, "n_trades": 216}
ROBUSTNESS target_14pct: {"cagr": 0.06347539499538013, "ann_vol": 0.12499073704740302, "sharpe": 0.5550606929000227, "sharpe_excess": 0.538006413841443, "max_drawdown": -0.2507293177442993, "total_return": 0.7395661802925331, "turnover": 2.425229517112651, "n_trades": 190}
ROBUSTNESS constant_volume: {"cagr": 0.06464810457603742, "ann_vol": 0.12784228179858934, "sharpe": 0.554096276506932, "sharpe_excess": 0.5376433261308972, "max_drawdown": -0.24992145871694338, "total_return": 0.7568990441056485, "turnover": 1.9962785688709526, "n_trades": 162}
ROBUSTNESS triple_friction: {"cagr": 0.05515556903196006, "ann_vol": 0.11028199589825646, "sharpe": 0.5421184632835007, "sharpe_excess": 0.5231515383235152, "max_drawdown": -0.21870285494529218, "total_return": 0.6208989215967977, "turnover": 2.7622546078919488, "n_trades": 206}
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.05807324899714916, "ann_vol": 0.11023473489132221, "sharpe": 0.5673575350064601, "sharpe_excess": 0.5481902846450869, "max_drawdown": -0.21636439237473004, "total_return": 0.6616682610568652, "turnover": 2.7647303835703214, "n_trades": 206}
BENCHMARK_IS: {"cagr": 0.07027440131386897, "ann_vol": 0.21320018987415681, "sharpe": 0.4250422723954809, "sharpe_excess": 0.4150362197289212, "max_drawdown": -0.52440178896465, "total_return": 0.8422102702939214, "turnover": 0.11110457122563552, "n_trades": 1}
OOS: {"cagr": 0.10091103211529395, "ann_vol": 0.11577990672631572, "sharpe": 0.8885098302132418, "sharpe_excess": 0.6855247640879801, "max_drawdown": -0.20929789245032981, "total_return": 1.5668692639068733, "turnover": 2.57391398849691, "n_trades": 190}
BENCHMARK_OOS: {"cagr": 0.14994938982386796, "ann_vol": 0.18078754624569526, "sharpe": 0.8636570554240113, "sharpe_excess": 0.7335147937005168, "max_drawdown": -0.33722737548691073, "total_return": 2.9353977224215346, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.08020217507144611, "ann_vol": 0.11315582935249811, "sharpe": 0.7385854894884256, "sharpe_excess": 0.6211613369076895, "max_drawdown": -0.21636439237473004, "total_return": 3.265285186116393, "turnover": 2.6652142771485403, "n_trades": 396}
BENCHMARK_FULL: {"cagr": 0.11111306727719028, "ann_vol": 0.19695242445643607, "sharpe": 0.6336010942715194, "sharpe_excess": 0.565604538805245, "max_drawdown": -0.52440178896465, "total_return": 6.249830101936335, "turnover": 0.0531604185243807, "n_trades": 1}
RESULTS_JSON: {"strategy": "600_ market_based_variance_of_market_portfoli", "data_range": {"start": "2008-01-02", "end": "2026-10-30"}, "is": {"cagr": 0.05807324899714916, "ann_vol": 0.11023473489132221, "sharpe": 0.5673575350064601, "sharpe_excess": 0.5481902846450869, "max_drawdown": -0.21636439237473004, "total_return": 0.6616682610568652, "turnover": 2.7647303835703214, "n_trades": 206}, "oos": {"cagr": 0.10091103211529395, "ann_vol": 0.11577990672631572, "sharpe": 0.8885098302132418, "sharpe_excess": 0.6855247640879801, "max_drawdown": -0.20929789245032981, "total_return": 1.5668692639068733, "turnover": 2.57391398849691, "n_trades": 190}, "full": {"cagr": 0.08020217507144611, "ann_vol": 0.11315582935249811, "sharpe": 0.7385854894884256, "sharpe_excess": 0.6211613369076895, "max_drawdown": -0.21636439237473004, "total_return": 3.265285186116393, "turnover": 2.6652142771485403, "n_trades": 396}, "benchmark": {"name": "SPY", "cagr": 0.11111306727719028, "ann_vol": 0.19695242445643607, "sharpe": 0.6336010942715194, "sharpe_excess": 0.565604538805245, "max_drawdown": -0.52440178896465, "total_return": 6.249830101936335, "turnover": 0.0531604185243807, "n_trades": 1}}
```
