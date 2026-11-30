# backtest_results — 1074_macroeconomic_forecasting_and_sovereign

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C516；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/1074_macroeconomic_forecasting_and_sovereign && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-29 14:18:53 CET；耗时：6s；退出码：0
- 日志路径：/workspace/investment-system/strategies/1074_macroeconomic_forecasting_and_sovereign/logs/run_20261129_141853.log
- 日志 sha256：82252b73a1aa93035f69fb75b4a3589aa824a815920f39d2bd2185679be0fecb
- 全样本 n_trades：45
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-29T11:16:12.450623+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC with causal ex-date reinvestment from prior close
ROBUSTNESS (IS only)
IS PCA=1: {"cagr": 0.06921446193253833, "ann_vol": 0.10384280861860927, "sharpe": 0.6964872698359779, "sharpe_excess": 0.6626724027488112, "max_drawdown": -0.19348907078015165, "total_return": 1.0862533993086827, "turnover": 3.3655978078133204, "n_trades": 37}
IS PCA=3: {"cagr": 0.09438884095826827, "ann_vol": 0.13883858953434014, "sharpe": 0.7192787664637804, "sharpe_excess": 0.6935418409205643, "max_drawdown": -0.19348907078015087, "total_return": 1.6941507173859298, "turnover": 2.274052572846838, "n_trades": 25}
IS friction=15 bps: {"cagr": 0.08646526408894561, "ann_vol": 0.1413949371586896, "sharpe": 0.6574149305229577, "sharpe_excess": 0.6320625851999253, "max_drawdown": -0.19348907078015043, "total_return": 1.4873995083173628, "turnover": 1.908296818044872, "n_trades": 21}
IS: {"cagr": 0.08854356086850168, "ann_vol": 0.1414066698021205, "sharpe": 0.6708911139864357, "sharpe_excess": 0.6455465629362871, "max_drawdown": -0.1934890707801502, "total_return": 1.5401847467262355, "turnover": 1.9102041611913436, "n_trades": 21}
BENCHMARK IS: {"cagr": 0.0717410018457052, "ann_vol": 0.200638920668348, "sharpe": 0.44558329095416754, "sharpe_excess": 0.42544373945015823, "max_drawdown": -0.5242303714253972, "total_return": 1.1410661867499532, "turnover": 0.09096210291387352, "n_trades": 1}
OOS: {"cagr": 0.09419970561779167, "ann_vol": 0.1836468394090479, "sharpe": 0.5822674122669163, "sharpe_excess": 0.4444591813950759, "max_drawdown": -0.33717263923504404, "total_return": 0.875234456450857, "turnover": 3.434646313207033, "n_trades": 24}
BENCHMARK OOS: {"cagr": 0.17223660220535053, "ann_vol": 0.19775763939912472, "sharpe": 0.9029496676711226, "sharpe_excess": 0.7749497860863048, "max_drawdown": -0.33717263923504404, "total_return": 2.0339712691843235, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.09073809527232735, "ann_vol": 0.15913958285231658, "sharpe": 0.6255909145443517, "sharpe_excess": 0.5499747068460951, "max_drawdown": -0.3371726392350439, "total_return": 3.7634419628119558, "turnover": 2.502612681294593, "n_trades": 45}
BENCHMARK FULL: {"cagr": 0.10972796860155065, "ann_vol": 0.19952107535539487, "sharpe": 0.6217439568011901, "sharpe_excess": 0.559670958801532, "max_drawdown": -0.5242303714253972, "total_return": 5.495933296021438, "turnover": 0.05561361513987983, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
LOOK_AHEAD_CHECK: later-session open; prior-close ex-date adjustment; lagged macro snapshots and matured labels; fixed model through OOS
RESULTS_JSON: {"strategy": "1074_macroeconomic_forecasting_and_sovereign", "data_range": {"start": "2008-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08854356086850168, "ann_vol": 0.1414066698021205, "sharpe": 0.6708911139864357, "sharpe_excess": 0.6455465629362871, "max_drawdown": -0.1934890707801502, "total_return": 1.5401847467262355, "turnover": 1.9102041611913436, "n_trades": 21}, "oos": {"cagr": 0.09419970561779167, "ann_vol": 0.1836468394090479, "sharpe": 0.5822674122669163, "sharpe_excess": 0.4444591813950759, "max_drawdown": -0.33717263923504404, "total_return": 0.875234456450857, "turnover": 3.434646313207033, "n_trades": 24}, "full": {"cagr": 0.09073809527232735, "ann_vol": 0.15913958285231658, "sharpe": 0.6255909145443517, "sharpe_excess": 0.5499747068460951, "max_drawdown": -0.3371726392350439, "total_return": 3.7634419628119558, "turnover": 2.502612681294593, "n_trades": 45}, "benchmark": {"name": "SPY buy and hold", "is": {"cagr": 0.0717410018457052, "ann_vol": 0.200638920668348, "sharpe": 0.44558329095416754, "sharpe_excess": 0.42544373945015823, "max_drawdown": -0.5242303714253972, "total_return": 1.1410661867499532, "turnover": 0.09096210291387352, "n_trades": 1}, "oos": {"cagr": 0.17223660220535053, "ann_vol": 0.19775763939912472, "sharpe": 0.9029496676711226, "sharpe_excess": 0.7749497860863048, "max_drawdown": -0.33717263923504404, "total_return": 2.0339712691843235, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.10972796860155065, "ann_vol": 0.19952107535539487, "sharpe": 0.6217439568011901, "sharpe_excess": 0.559670958801532, "max_drawdown": -0.5242303714253972, "total_return": 5.495933296021438, "turnover": 0.05561361513987983, "n_trades": 1}}}
```
