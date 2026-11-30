# backtest_results — 902_two_stochastic_control_methods_for_mean

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C299；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/902_two_stochastic_control_methods_for_mean && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-28 05:41:54 CET；耗时：1s；退出码：0
- 日志路径：/workspace/investment-system/strategies/902_two_stochastic_control_methods_for_mean/logs/run_20261128_054154.log
- 日志 sha256：6465f61ea925fbca6064798408b8131ffea3e462ba625fb05ff20dd99549d7a3
- 全样本 n_trades：341
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-28T04:40:26.554503+00:00
DATA_FETCH_TIMES: {"SPY": "2026-11-28T03:20:09+00:00", "BIL": "2026-11-28T03:20:10+00:00", "DGS3MO": "2026-11-28T04:40:26.554503+00:00"}
PRICE_ADJUSTMENT: yfinance auto_adjust=False, Yahoo split-normalized OHLC; forward total-return units with cash distributions reinvested at the ex-date open
ROBUSTNESS (IS only)
lookback_sessions=231: {"cagr": 0.03402795999796915, "ann_vol": 0.07720864677069275, "sharpe": 0.4722117612815947, "sharpe_excess": 0.4647272215003424, "max_drawdown": -0.17233642424335482, "total_return": 0.3508823777444572, "turnover": 3.936432392759613, "n_trades": 183}
lookback_sessions=273: {"cagr": 0.03323708319251217, "ann_vol": 0.08092069605691903, "sharpe": 0.4446922128148136, "sharpe_excess": 0.4373502480906621, "max_drawdown": -0.15255311696181784, "total_return": 0.3416239894283817, "turnover": 3.3766944175069145, "n_trades": 181}
jump_threshold=2.5: {"cagr": 0.029652922898665723, "ann_vol": 0.07843474206478601, "sharpe": 0.41197946963796894, "sharpe_excess": 0.4044680806101132, "max_drawdown": -0.17028820952007884, "total_return": 0.3003690623040072, "turnover": 3.4172176997373884, "n_trades": 185}
jump_threshold=3.5: {"cagr": 0.029893928223670985, "ann_vol": 0.07886234479166769, "sharpe": 0.4131415503982554, "sharpe_excess": 0.4056652986498392, "max_drawdown": -0.1706560163265436, "total_return": 0.3031073313314121, "turnover": 3.4440450850686757, "n_trades": 183}
terminal_premium=0.08: {"cagr": 0.025821756881909907, "ann_vol": 0.06361941570211951, "sharpe": 0.4326717013947436, "sharpe_excess": 0.42355521217641273, "max_drawdown": -0.141253167925261, "total_return": 0.25752128428303656, "turnover": 3.0245306106919454, "n_trades": 193}
terminal_premium=0.12: {"cagr": 0.03679179368209495, "ann_vol": 0.08627729048873671, "sharpe": 0.462124043671491, "sharpe_excess": 0.4551914852793721, "max_drawdown": -0.17065601632654337, "total_return": 0.38368475261068946, "turnover": 3.6691360365112504, "n_trades": 177}
diffusion_only: {"cagr": 0.029940769632981423, "ann_vol": 0.0789610011512721, "sharpe": 0.413300552180189, "sharpe_excess": 0.40583125276631565, "max_drawdown": -0.1706560163265436, "total_return": 0.30364013131486467, "turnover": 3.449749595513357, "n_trades": 183}
slippage_bps=13.0: {"cagr": 0.027080127758091432, "ann_vol": 0.07974609043599237, "sharpe": 0.3751336623681255, "sharpe_excess": 0.36774274394856155, "max_drawdown": -0.17065601632654348, "total_return": 0.27145440646630425, "turnover": 3.4644799691738584, "n_trades": 183}
IS: {"cagr": 0.029795358814286743, "ann_vol": 0.07867920816144636, "sharpe": 0.41270230600955415, "sharpe_excess": 0.4052102998385825, "max_drawdown": -0.1704255449923241, "total_return": 0.30198678065881257, "turnover": 3.4350719331740844, "n_trades": 185}
OOS: {"cagr": 0.025961051788341516, "ann_vol": 0.11159102836219892, "sharpe": 0.28588126998595076, "sharpe_excess": 0.06826615181399208, "max_drawdown": -0.2909495382168239, "total_return": 0.2269479582172227, "turnover": 3.9038373190975433, "n_trades": 156}
FULL: {"cagr": 0.027990305076548427, "ann_vol": 0.09556816624824661, "sharpe": 0.33696729562361905, "sharpe_excess": 0.21420450888736242, "max_drawdown": -0.2909495382168239, "total_return": 0.5974700221551701, "turnover": 3.6555319872180694, "n_trades": 341}
BENCHMARK SPY: {"cagr": 0.14716162736944827, "ann_vol": 0.1789952521864834, "sharpe": 0.85688824890566, "sharpe_excess": 0.7907376988561062, "max_drawdown": -0.3372273754869106, "total_return": 9.27366851276731, "turnover": 0.05890413072229087, "n_trades": 1}
PARAM_COMBOS_TRIED: 9
STATUS: 已回测 · 待审查
RESULTS_JSON: {"strategy": "902_two_stochastic_control_methods_for_mean", "data_range": ["2009-01-02", "2025-12-31"], "is": {"cagr": 0.029795358814286743, "ann_vol": 0.07867920816144636, "sharpe": 0.41270230600955415, "sharpe_excess": 0.4052102998385825, "max_drawdown": -0.1704255449923241, "total_return": 0.30198678065881257, "turnover": 3.4350719331740844, "n_trades": 185}, "oos": {"cagr": 0.025961051788341516, "ann_vol": 0.11159102836219892, "sharpe": 0.28588126998595076, "sharpe_excess": 0.06826615181399208, "max_drawdown": -0.2909495382168239, "total_return": 0.2269479582172227, "turnover": 3.9038373190975433, "n_trades": 156}, "full": {"cagr": 0.027990305076548427, "ann_vol": 0.09556816624824661, "sharpe": 0.33696729562361905, "sharpe_excess": 0.21420450888736242, "max_drawdown": -0.2909495382168239, "total_return": 0.5974700221551701, "turnover": 3.6555319872180694, "n_trades": 341}, "benchmark": {"cagr": 0.14716162736944827, "ann_vol": 0.1789952521864834, "sharpe": 0.85688824890566, "sharpe_excess": 0.7907376988561062, "max_drawdown": -0.3372273754869106, "total_return": 9.27366851276731, "turnover": 0.05890413072229087, "n_trades": 1}}
```
